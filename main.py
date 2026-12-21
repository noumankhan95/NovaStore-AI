from fastapi import FastAPI,Request,Depends
from schemas.schema import ChatRequest,ChatResponse,ConversationCreate,ResumeRequest
from uuid import uuid4,UUID
from contextlib import asynccontextmanager
import asyncio
from agent import build_agent
from context import SupportContext
from fastapi.exceptions import HTTPException
import asyncio
from helpers import build_config,stream_chat,build_interrupt_response,build_completed_response
from fastapi.responses import StreamingResponse
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
from langgraph.types import Command
from dependencies import require_employee
@asynccontextmanager
async def lifespan(app:FastAPI):
    async with AsyncSqliteSaver.from_conn_string("checkpoints.sqlite") as checkpointer:
        app.state.conversations={}
        app.state.locks={}
        app.state.agent = await build_agent(checkpointer)
        yield
app =FastAPI(title="Novastore AI",version="1.0.0",lifespan=lifespan)


async def get_pending_interrupts(agent,config):
    snapshot = await agent.aget_state(config)
    interrupts=[]
    for task in snapshot.tasks:
        for interrupt in task.interrupts:
            interrupts.append(interrupt)
    if not interrupts:
            raise HTTPException(status_code=409,detail="No Pending interrupts")
    if len(interrupts)!=1:
        raise HTTPException(status_code=409,detail="Multiple interrupts Not Supported")

    return interrupts[0]

@app.post("/chat/{thread_key}")
async def chat(body:ChatRequest,thread_key:UUID,request:Request):
    thread_id=str(thread_key)
    owner = request.app.state.conversations.get(thread_id)
    if not owner:
        raise HTTPException(status_code=404,detail="Owner Not Found")
    if body.user_id != owner:
        raise HTTPException(status_code=404,detail="Conversation Not Found")
    agent=request.app.state.agent
    context=SupportContext(customer_id=body.user_id)
    config=build_config(thread_id)
    lock = request.app.state.locks[thread_id]
    async with lock:
            try:
                async with asyncio.timeout(60):
                    snapshot= await agent.aget_state(config=config)
                    if any (task.interrupts for task in snapshot.tasks):
                        raise HTTPException(status_code=409,detail="Conversation Pending Approval")
                    result = await agent.ainvoke({
                        "messages":[{"role":"user","content":body.message}]
                    },context=context,config=config)
            except TimeoutError:
                raise HTTPException(status_code=504,detail="Agent Execution Timed out")

            if result.get("__interrupt__"):
                return build_interrupt_response(result["__interrupt__"][0],thread_id)
            response = result.get("structured_response")

            if response is None:
                raise HTTPException(status_code=502,detail="Agent Did not Respond")
            return build_completed_response(response,thread_id)
         
            
@app.post("/chat-stream/{thread_key}")
async def chat_stream(body:ChatRequest,thread_key:UUID,request:Request):
    thread_id=str(thread_key)
    owner = request.app.state.conversations.get(thread_id)
    if not owner:
        raise HTTPException(status_code=404,detail="Owner Not Found")
    if owner!=body.user_id:
        raise HTTPException(status_code=404,detail="Conversation Not Found")
    agent =request.app.state.agent
    config=build_config(thread_id)
    context= SupportContext(body.user_id)
    inputs = {
        "messages": [
            {
                "role": "user",
                "content": body.message
            }
        ]
    }
    lock = request.app.state.locks[thread_id]
    return StreamingResponse(
        stream_chat(lock=lock,context=context,config=config,agent=agent,inputs=inputs),
        media_type="text/event-stream",
        headers={"Cache-Control":"no-cache","X-Accel-Buffering":"no"})



@app.post("/create-conversation",response_model=ChatResponse)
async def new_chat(request:Request,body:ConversationCreate):
    thread_id=str(uuid4())
    request.app.state.conversations[thread_id]=body.user_id
    request.app.state.locks[thread_id]= asyncio.Lock()
    return {"thread_id":thread_id}

@app.get("/approvals/{thread_key}")
async def get_pending_approvals(thread_key:UUID,request:Request,employee_id:str=Depends(require_employee)):
    thread_id=str(thread_key)
    if thread_id not in request.app.state.conversations:
        raise HTTPException(status_code=404,detail="Conversation Not found")

    config=build_config(thread_id)
    agent= request.app.state.agent
    lock = request.app.state.locks[thread_id]
    async with lock:
        pending = await get_pending_interrupts(agent,config)
        return {
             "thread_id":thread_id,
            "interrupt_id":pending.id,
            "action_requests":pending.value["action_requests"],
            "review_configs":pending.value["review_configs"]   
        }

@app.post("/chat/resume/{thread_key}")
async def resume_chat(body:ResumeRequest,request:Request,thread_key:UUID,employee_id:str=Depends(require_employee)):
    thread_id=str(thread_key)
    owner = request.app.state.conversations.get(thread_id)
    if not owner:
        raise HTTPException(status_code=409,detail="No conversation Found")
    config = build_config(thread_id)
    
    agent= request.app.state.agent
    lock = request.app.state.locks.get(thread_id)
    decisions=[]
    context= SupportContext(owner)
    async with lock:
            interrupt=await get_pending_interrupts(agent,config)
            if interrupt.id!=body.interrupt_id:
                raise HTTPException(status_code=404,detail="Interrupt Not Found")

            actions=interrupt.value["action_requests"]
            if len(actions)!=1:
                raise HTTPException(status_code=409,detail="Multiple actions not supported")
            if body.decision=="approve":
                decisions.append({"type":"approve"})
            elif body.decision=="reject":
                decisions.append({"type":"reject","message":"Rejected By Employee"})
            try:
                async with asyncio.timeout(60):
                    result= await agent.ainvoke(Command(resume={"decisions":decisions}),config=config,context=context)
            except TimeoutError:
                raise HTTPException(status_code=504,detail="Timed out")
            if result.get("__interrupt__"):
                return build_interrupt_response(result["__interrupt__"][0],thread_id)

            response= result.get("structured_response")

            if response is None:
                raise HTTPException(status_code=502,detail="No response Generated")

            return build_completed_response(response,thread_id)


@app.post("/chat-stream/resume/{thread_key}")
async def resume_chat_stream(body:ResumeRequest,request:Request,thread_key:UUID,employee_id:str=Depends(require_employee)):
    thread_id=str(thread_key)
    owner= request.app.state.conversations.get(thread_id)
    if not owner:
        raise HTTPException(status_code=404,detail="No conversation History Found")
    agent = request.app.state.agent
    lock=request.app.state.locks.get(thread_id)
    config=build_config(thread_id,"SupportAI-Resume")
    context=SupportContext(owner)
    decisions=[]
    async with lock:
        pending= await get_pending_interrupts(agent,config)
    if pending.id != body.interrupt_id:
        raise HTTPException(status_code=404,detail="Interrupt Not found")
    if body.decision=="approve":
        decisions.append({"type":"approve"})
    elif body.decision=="reject":
        decisions.append({"type":"reject","message":"Rejected By Employee"})
    inputs=Command(resume={"decisions":decisions})

    return StreamingResponse(stream_chat(lock,agent,config,inputs,context,True),
                              media_type="text/event-stream",
                                     headers={"Cache-Control":"no-cache","X-Accel-Buffering":"no"}
                             )
