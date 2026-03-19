import os
import pickle
from dotenv import load_dotenv
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser, StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from langchain_pinecone import PineconeVectorStore
from langchain_classic.retrievers import EnsembleRetriever
from langchain_community.retrievers import BM25Retriever
# Import our modular schemas
from app.models.schemas import TestCaseList

# Load environment variables
load_dotenv()
INDEX_NAME = os.environ.get("PINECONE_INDEX_NAME", "erp-copilot")

# --- 1. Test Case Generation Logic ---
def generate_test_cases(query: str):
    # Setup Semantic Search (Pinecone Cloud)
    embeddings = HuggingFaceEmbeddings(model_name='sentence-transformers/all-MiniLM-L6-v2')
    vectorstore = PineconeVectorStore(index_name=INDEX_NAME, embedding=embeddings)
    pinecone_retriever = vectorstore.as_retriever(search_kwargs={"k": 3})

    # Setup Keyword Search (BM25)
    chunks_path = os.path.join("data", "chunks.pkl")
    if os.path.exists(chunks_path):
        with open(chunks_path, "rb") as f:
            chunks = pickle.load(f)
        bm25_retriever = BM25Retriever.from_documents(chunks)
        bm25_retriever.k = 3
        
        # HYBRID SEARCH: Combine them 50/50
        retriever = EnsembleRetriever(
            retrievers=[bm25_retriever, pinecone_retriever], 
            weights=[0.5, 0.5]
        )
    else:
        # Fallback just in case the chunks file isn't there
        retriever = pinecone_retriever

    # Initialize Gemini
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",   
        temperature=0,
        google_api_key=os.environ.get("GEMINI_API_KEY")
    )
    
    parser = PydanticOutputParser(pydantic_object=TestCaseList)

    prompt = ChatPromptTemplate.from_template("""
    You are an expert QA Engineer for enterprise systems. 
    Based ONLY on the following context retrieved from the documentation, generate structured test cases for the user's query.
    If the context does not contain enough information, do your best to infer logical test steps.
    
    Context: {context}
    
    User Query: {query}
    
    {format_instructions}
    """)
    
    prompt = prompt.partial(format_instructions=parser.get_format_instructions())

    def format_docs(docs):
        return "\n\n".join(doc.page_content for doc in docs)

    rag_chain = (
        {"context": retriever | format_docs, "query": RunnablePassthrough()}
        | prompt
        | llm
        | parser
    )

    result = rag_chain.invoke(query)
    return result.model_dump()


# --- 2. Chat with Docs Logic ---
def chat_with_docs(query: str):
    """
    A standard conversational RAG pipeline that returns a plain text answer 
    based on the ERP documentation.
    """
    # Setup Semantic Search (Pinecone Cloud)
    embeddings = HuggingFaceEmbeddings(model_name='sentence-transformers/all-MiniLM-L6-v2')
    vectorstore = PineconeVectorStore(index_name=INDEX_NAME, embedding=embeddings)
    pinecone_retriever = vectorstore.as_retriever(search_kwargs={"k": 3})

    # Setup Keyword Search (BM25)
    chunks_path = os.path.join("data", "chunks.pkl")
    if os.path.exists(chunks_path):
        with open(chunks_path, "rb") as f:
            chunks = pickle.load(f)
        bm25_retriever = BM25Retriever.from_documents(chunks)
        bm25_retriever.k = 3
        
        # HYBRID SEARCH: Combine them 50/50
        retriever = EnsembleRetriever(
            retrievers=[bm25_retriever, pinecone_retriever], 
            weights=[0.5, 0.5]
        )
    else:
        # Fallback just in case the chunks file isn't there
        retriever = pinecone_retriever

    # Initialize Gemini
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash", 
        temperature=0.3, 
        google_api_key=os.environ.get("GEMINI_API_KEY")
    )
    
    prompt = ChatPromptTemplate.from_template("""
    You are an AI assistant for an enterprise system.
    Answer the user's question clearly and concisely based ONLY on the provided context.
    If the answer is not in the context, say "I cannot find the answer to this in the uploaded documentation."
    Do not make up information.

    Context: {context}
    
    Question: {query}
    
    Answer:
    """)

    def format_docs(docs):
        return "\n\n".join(doc.page_content for doc in docs)

    chat_chain = (
        {"context": retriever | format_docs, "query": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )

    response = chat_chain.invoke(query)
    return response