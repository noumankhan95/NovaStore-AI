from pydantic import BaseModel,Field
from uuid import UUID
from typing import Literal
class ConversationCreate(BaseModel):
    user_id:str

class ChatRequest(BaseModel):
    message:str= Field(min_length=5,max_length=4000)
    user_id:str


class ChatResponse(BaseModel):
    thread_id:str

class ResumeRequest(BaseModel):
    interrupt_id:str
    decision:Literal["approve","reject"]

class LLMJudgeResponse(BaseModel):
    reasoning:str
    correct:bool