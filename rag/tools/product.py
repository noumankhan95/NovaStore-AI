from langchain.tools import tool,ToolRuntime
from rag.data import ORDERS,PRODUCTS
from langgraph.types import Command
from langchain.messages import ToolMessage
import json
from context import SupportContext
@tool
async def get_product(product_id:str,runtime:ToolRuntime[SupportContext]):
    """
    Retrieve a product by Id
    """

    product= PRODUCTS.get(product_id)

    if not product:
        return Command(update={"messages":[ToolMessage(content="No Product Found",tool_call_id=runtime.tool_call_id)]})

    return Command(update={"messages":[ToolMessage(content=json.dumps(product),tool_call_id=runtime.tool_call_id)]})