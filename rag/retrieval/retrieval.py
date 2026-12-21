from rag.indexing.indexing import build_vector_store

def build_retriever():
    vector_store=build_vector_store()
    return vector_store