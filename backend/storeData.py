import os
import re
import chromadb
from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma
from langchain_unstructured import UnstructuredLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores.utils import filter_complex_metadata
from langchain_community.document_loaders import JSONLoader

def add_metadata(docs):
  for doc in docs:
    content = doc.page_content

    if "source" in doc.metadata:
      doc.metadata["source"] = os.path.basename(doc.metadata["source"])

    plz_match = re.search(r"(?:PLZ|postal_code|postleitzahl)?[:\s]*\b(10[1-9]0|1[1-2][0-9]0)\b", content, re.IGNORECASE)
    if plz_match:
      doc.metadata["PLZ"] = plz_match.group(1)
    else:
      doc.metadata["PLZ"] = "Unbekannt"

  return docs

#embedding model
embeddings = OllamaEmbeddings(model="nomic-embed-text", base_url="http://ollama:11434")

chroma_client = chromadb.HttpClient(host='chroma', port=8000)

# datastore reset
try:
    chroma_client.delete_collection("viennaBikes")
    print("Old Datastore deleted")
except Exception:
    print("No old Datastore found")

# initialisiere vector stores
vector_store = Chroma(
    client=chroma_client,
    collection_name="viennaBikes",
    embedding_function=embeddings,
)

# daten laden
data_dir = "./data"
file_paths = [
  os.path.join(data_dir, f)
  for f in os.listdir(data_dir)
  if os.path.isfile(os.path.join(data_dir, f))
]
for file in file_paths:
  print(f"--- Verarbeite: {file} ---")

  try:
    fileSize = os.path.getsize(file) / 1024  # KB
    ext = os.path.splitext(file)[1].lower()
    filename = os.path.basename(file)

    # batch-Größe festlegen anhand file größe
    if fileSize < 10:
      current_batch_size = 20
    elif fileSize < 30:
      current_batch_size = 10
    else:
      current_batch_size = 5

    # loader wählen
    if ext == ".json":
      loader = JSONLoader(file_path=file, jq_schema=".[]", text_content=False)
      docs = loader.load()
    else:
      loader = UnstructuredLoader(
        file,
        chunking_strategy="basic",
        max_characters=1000000,
        include_orig_elements=False,
      )
      docs = loader.load()

    # splitten
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=600,
        chunk_overlap=120,
        add_start_index=True,
      )

    all_splits = text_splitter.split_documents(docs)
    all_splits = add_metadata(all_splits)
    all_splits = filter_complex_metadata(all_splits)

    # speichern
    if all_splits:
      vector_store.add_documents(documents=all_splits, batch_size=current_batch_size)
      print(f"{len(all_splits)} Chunks gespeichert.")
    else:
      print(f"Keine Chunks zum Speichern.")

  except Exception as e:
    print(f"Fehler bei Datei {file}: {e}")
