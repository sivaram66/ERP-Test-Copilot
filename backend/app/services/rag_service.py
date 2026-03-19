import os
import pickle # <--- NEW IMPORT
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_pinecone import PineconeVectorStore
from pinecone import Pinecone

load_dotenv()

UPLOAD_DIR = "data"
INDEX_NAME = os.environ.get("PINECONE_INDEX_NAME", "erp-copilot")
CHUNKS_FILE = os.path.join(UPLOAD_DIR, "chunks.pkl") # <--- NEW PATH

def process_and_embed_pdf(filename: str):
    file_path = os.path.join(UPLOAD_DIR, filename)
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File {filename} not found.")

    print(f"Loading {filename}...")
    loader = PyPDFLoader(file_path)
    documents = loader.load()

    print("Chunking document...")
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    chunks = text_splitter.split_documents(documents)

    # --- NEW: Save chunks locally for the BM25 Keyword Search ---
    print("Saving chunks locally for BM25 Hybrid Search...")
    with open(CHUNKS_FILE, "wb") as f:
        pickle.dump(chunks, f)
    # ------------------------------------------------------------

    print("Initializing embedding model...")
    embeddings = HuggingFaceEmbeddings(model_name='sentence-transformers/all-MiniLM-L6-v2')

    print("Uploading to Pinecone Cloud Vector Database...")
    pc = Pinecone(api_key=os.environ.get("PINECONE_API_KEY"))
    PineconeVectorStore.from_documents(chunks, embeddings, index_name=INDEX_NAME)
    
    return {"status": "success", "chunks_created": len(chunks), "message": "Hybrid database updated!"}