import os
import pickle
from dotenv import load_dotenv
from datasets import Dataset
from ragas import evaluate
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_huggingface import HuggingFaceEmbeddings
from ragas.metrics import Faithfulness, AnswerRelevancy
from langchain_pinecone import PineconeVectorStore
from langchain_classic.retrievers import EnsembleRetriever
from langchain_community.retrievers import BM25Retriever
from app.services.generation_service import chat_with_docs
from ragas.run_config import RunConfig

# Load environment keys
load_dotenv()
INDEX_NAME = os.environ.get("PINECONE_INDEX_NAME", "erp-copilot")

def get_hybrid_retriever():
    """Rebuilds our Hybrid Retriever so we can see the exact context chunks."""
    embeddings = HuggingFaceEmbeddings(model_name='sentence-transformers/all-MiniLM-L6-v2')
    vectorstore = PineconeVectorStore(index_name=INDEX_NAME, embedding=embeddings)
    pinecone_retriever = vectorstore.as_retriever(search_kwargs={"k": 3})

    chunks_path = os.path.join("data", "chunks.pkl")
    with open(chunks_path, "rb") as f:
        chunks = pickle.load(f)
    bm25_retriever = BM25Retriever.from_documents(chunks)
    bm25_retriever.k = 3
    
    return EnsembleRetriever(retrievers=[bm25_retriever, pinecone_retriever], weights=[0.5, 0.5])

def run_eval():
    print(" Starting RAGAS Evaluation Pipeline...")
    
    # 1. Define our test questions (You can change these to match your PDF)
    questions = [
        "What is the main topic of this document?",
        "List one specific detail or step mentioned in the text."
    ]

    answers = []
    contexts = []

    # 2. Generate Answers and Retrieve Contexts
    retriever = get_hybrid_retriever()
    
    for q in questions:
        print(f"Testing Question: '{q}'")
        
        # Get the AI's answer using our actual API function
        answer = chat_with_docs(q)
        answers.append(answer)
        
        # Get the exact text chunks the AI read to get that answer
        docs = retriever.invoke(q)
        contexts.append([doc.page_content for doc in docs])

    # 3. Format data for RAGAS
    data = {
        "question": questions,
        "answer": answers,
        "contexts": contexts,
    }
    dataset = Dataset.from_dict(data)

    # 4. Initialize Gemini to act as the "Grader"
    # 4. Initialize Gemini to act as the "Grader"
    eval_llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        max_retries=5,
        timeout=120
    )
    eval_embeddings = HuggingFaceEmbeddings(model_name='sentence-transformers/all-MiniLM-L6-v2')

    print("\nGrading the AI's performance (This takes a few seconds)...")
    
    # 5. Run the Evaluation!
    # 5. Configure RAGAS to run slowly to avoid free-tier API bans
    config = RunConfig(max_workers=1, timeout=120, max_retries=5)

    print("\n Grading the AI's performance (Please wait, running sequentially to respect rate limits)...")
    result = evaluate(
        dataset=dataset,
        metrics=[Faithfulness(), AnswerRelevancy()],
        llm=eval_llm,
        embeddings=eval_embeddings,
        run_config=config
    )

    # 6. Print the Report Card
    print("\n=== RAGAS EVALUATION REPORT CARD ===")
    print(result)
    print("=======================================")

if __name__ == "__main__":
    run_eval()