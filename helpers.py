import asyncio
from contextlib import aclosing
import json
import logging

logger=logging.getLogger(__name__)
def build_config(
    thread_id: str,
    run_name: str = "SupportAI-Chat"
):

    return {
        "configurable": {
            "thread_id": thread_id
        },

        "recursion_limit": 50,

        "run_name": run_name,

        "tags": ["support-ai", "development"],

        "metadata": {
            "thread_id": thread_id,
            "app_version": "1.0"
        } 
    }

def sse_event(event:str,data:dict)->str:
     return str(f'event:{event}\n'
                f'data:{json.dumps(data)}\n\n'
                )

async def stream_chat(lock,agent,config,inputs,context,resuming=False):
    interrupted=None
    response=None
    async with lock:
            try:
                async with asyncio.timeout(60):
                    snapshot=await agent.aget_state(config)
                    paused= any(task.interrupts for task in snapshot.tasks)
                    if paused and not resuming:
                         yield sse_event("error",{"message":"Pending approval exists"})
                         return
                    elif resuming and not paused:
                         yield sse_event("error",{"message":"No Pending approval"})
                         return
                   
                    async with aclosing(agent.astream(inputs,config=config,context=context,stream_mode=["updates","custom"])) as stream:
                         async for mode,data in stream:
                            if mode=="custom":
                                   yield sse_event("progress",{"message":"Working on request"})
                            elif mode=="updates":
                                if "__interrupt__" in data:
                                      interrupted=data["__interrupt__"][0]
                                      continue
                                for node_name,update in data.items():
                                     if not isinstance(update,dict):
                                          continue
                                     if "structured_response" in update:
                                          response= update["structured_response"]
                    if interrupted:
                        yield sse_event("approval_required",build_interrupt_response(interrupted,config["configurable"]["thread_id"]))
                        return
                    if response is None:
                        yield sse_event("error",{"message":"No Response Received"})
                        return
                    yield sse_event("final",build_completed_response(response,config["configurable"]["thread_id"]))
            except TimeoutError:
                 yield sse_event("error",{"message":"Request Timed Out"})
            except Exception:
                 logger.exception("stream failed")
                 yield sse_event("error",{"message":"Something went wrong"})

def build_interrupt_response(interrupt,thread_id:str):
     return {
          "status":"approval_required",
          "interrupt_id":interrupt.id,
          "thread_id":thread_id,
          "tool":interrupt.value["action_requests"][0]["name"],
          "args":interrupt.value["action_requests"][0]["args"]
     }


def build_completed_response(response,thread_id):
     return {
          "status":"completed",
          "thread_id":thread_id,
          "response":response.model_dump()
     }