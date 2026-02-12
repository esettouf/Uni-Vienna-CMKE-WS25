import chromadb
from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings
from langchain.tools import tool
from langchain.agents import create_agent

# Initializing vector store
embeddings = OllamaEmbeddings(model="nomic-embed-text", base_url="http://ollama:11434")
chroma_client = chromadb.HttpClient(host='chroma', port=8000)
vector_store = Chroma(
    client=chroma_client,
    collection_name="viennaBikes",
    embedding_function=embeddings,
)

# Chunks abrufen
def retrieve_context(query: str, search_filter: dict = None):
    """Retrieve information to help answer a query."""
    retrieved_docs = vector_store.similarity_search(query, k=5 , filter=search_filter)
    serialized = "\n\n".join(
        (f"Source: {doc.metadata}\nContent: {doc.page_content}")
        for doc in retrieved_docs
    )
    return serialized, retrieved_docs
  
