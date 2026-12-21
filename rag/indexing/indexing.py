from langchain_community.document_loaders import TextLoader
from pathlib import Path
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_openai import OpenAIEmbeddings
BASE_DIR = Path(__file__).resolve().parent.parent
knowledge_dir = BASE_DIR / "rag" / "knowledge"
def load_documents():
    docs=[]

    for path in knowledge_dir.glob("*.txt"):
        loader = TextLoader(str(path),encoding="utf-8")
        docs.extend(loader.load())

    return docs

def split_documents(documents):
    splitter=RecursiveCharacterTextSplitter(chunk_size=500,chunk_overlap=50)
    return splitter.split_documents(documents)

def build_vector_store():
    documents=load_documents()

    if not documents:
        raise ValueError("No Documents Found")

    chunks=split_documents(documents)
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    vector_store = InMemoryVectorStore(embedding=embeddings)

    vector_store.add_documents(chunks)

    return vector_store