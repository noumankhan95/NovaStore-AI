from langchain.messages import ToolMessage
from langgraph.types import Command
from langchain.tools import tool,ToolRuntime
from rag.retrieval.retrieval import build_retriever
from langgraph.config import get_stream_writer
from context import SupportContext
MIN_SCORE=0.35
retriever=build_retriever()
@tool
def search_knowledge(query:str,runtime:ToolRuntime[SupportContext]):
    """
    Search Novastore's official company policies.
    Use this tool for questions about refunds, returns, shipping,warranties and payment policies
    """

    writer=get_stream_writer()

    writer({"tool":"search_knowledge","message":"Searching for knowledge"})
    result=retriever.similarity_search_with_score(query,k=3)

    documents= [doc for doc,score in result if score>=MIN_SCORE]

    if not documents:
        return Command(update={"messages":[ToolMessage(content="No related documents Found",tool_call_id=runtime.tool_call_id)]})
    content= "\n\n".join(
        f"Source: {doc.metadata["source"]}\n"
        f"Content: {doc.page_content}"
        for doc in documents)
    return Command(update={"messages":[ToolMessage(content=content,tool_call_id=runtime.tool_call_id)]})