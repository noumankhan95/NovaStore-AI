from dotenv import load_dotenv
load_dotenv()
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from rag import process_refund,get_order,search_knowledge,get_product,SUPPORT_SYSTEM_PROMPT
from schemas.structured_output import SupportResponse
from context import SupportContext
from langchain.agents.middleware import SummarizationMiddleware,HumanInTheLoopMiddleware,ModelCallLimitMiddleware,ToolCallLimitMiddleware
llm=ChatOpenAI(model="gpt-4.1-mini",timeout=30)

async def build_agent(checkpointer):
    return create_agent(model=llm,tools=[process_refund,get_order,search_knowledge,get_product],context_schema=SupportContext,
    system_prompt=SUPPORT_SYSTEM_PROMPT,response_format=SupportResponse,checkpointer=checkpointer,middleware=[SummarizationMiddleware(model=llm,trigger=("tokens",4000),keep=("messages",10)),HumanInTheLoopMiddleware(interrupt_on={"process_refund":{"allowed_decisions":["approve","reject"]}}),ModelCallLimitMiddleware(run_limit=10,exit_behavior="end"),ToolCallLimitMiddleware(run_limit=10),ToolCallLimitMiddleware(tool_name="process_refund",run_limit=1)]) # type: ignore