from langchain.tools import tool,ToolRuntime
from rag.data import ORDERS,PRODUCTS
from langchain.messages import ToolMessage
from context import SupportContext
from langgraph.types import Command
import json
@tool
def get_order(order_id:str,runtime:ToolRuntime[SupportContext]):
    """
    Retrieve order belonging to user
    """

    customer_id= runtime.context.customer_id

    order=ORDERS.get(order_id)

    if not order or order["customer_id"]!=customer_id:
        return Command(update={"messages":[ToolMessage(content="Order Not Found",tool_call_id=runtime.tool_call_id)]})

    return Command(update={"messages":[ToolMessage(content=json.dumps(order),tool_call_id=runtime.tool_call_id)]})