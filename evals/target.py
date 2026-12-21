from agent import build_agent
from langgraph.checkpoint.memory import InMemorySaver
from helpers import build_config
from uuid import uuid4
from context import SupportContext
async def target_function(agent_input:dict):
    checkpointer = InMemorySaver()
    agent= await build_agent(checkpointer)
    config=build_config(str(uuid4()))
    input={
        "messages":[
            {
                "role":"user",
                "content": agent_input["question"]
            }
        ]
    }
    context = SupportContext(agent_input["customer_id"])
    tools_called=[]
    response = await agent.ainvoke(input,config=config,context=context)
    for message in response["messages"]:
        for call in getattr(message,"tool_calls",[]):
            tools_called.append(call["name"])
    paused = "__interrupt__" in response
    structured_response = response.get("structured_response")
    category = structured_response.category if structured_response else None
    sources = structured_response.sources if structured_response else None
    answer = structured_response.message if structured_response else None
    return {"tools_called":tools_called,"paused":paused,"answer":answer,"category":category,"sources":sources}
        
