from pydantic import BaseModel,Field
from typing import Literal

class SupportResponse(BaseModel):
    message:str=Field(description="The customer facing support response")
    category:Literal["order","product","refund","complaint","general","policy"]=Field(description="Category of the customer request") 
    order_id:str|None=Field(description="Relevant Order ID, or null if unavailable")

    requires_human:bool=Field(description="Whether human support is recommended")

    sources:list[str]=Field(description="Policy sources used to answer this question" "Return an empty list if no policies used")