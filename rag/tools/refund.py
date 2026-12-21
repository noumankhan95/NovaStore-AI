from langchain.tools import tool,ToolRuntime
from context import SupportContext
from rag.data import ORDERS
from langgraph.types import Command
from langchain.messages import ToolMessage
import json
@tool
def process_refund(order_id:str,runtime:ToolRuntime[SupportContext]):
    """
    Process simulated refund for an eligible order.
    Use only when customer explicitly requests.Do Not use when customer is only asking about refund policies
    """

    order = ORDERS.get(order_id)
        
    customer_id= runtime.context.customer_id
    if not order or order["customer_id"]!=customer_id:
        return Command(update={"messages":[ToolMessage(content="Order Not Authenticated",tool_call_id=runtime.tool_call_id)]}) 
    if order.get("delivered_days_ago",35)>30:
        return Command(update={"messages":[ToolMessage(content="Order Not Eligible For Refund",tool_call_id=runtime.tool_call_id)]}) 
    if order["status"]!="delivered":
        return Command(update={"messages":[ToolMessage(content="Order Not Eligible For Refund",tool_call_id=runtime.tool_call_id)]}) 

    if order.get("refunded",False):
        return Command(update={"messages":[ToolMessage(content="Order Already Refunded",tool_call_id=runtime.tool_call_id)]}) 

    order["refunded"] = True

    return Command(update={"messages":[ToolMessage(content=json.dumps(order),tool_call_id=runtime.tool_call_id)]})