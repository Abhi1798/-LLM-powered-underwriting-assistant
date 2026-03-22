import os
from pathlib import Path
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings       
from langchain_community.vectorstores import Chroma
from dotenv import load_dotenv

load_dotenv()

RULES_DIR = Path(__file__).parent
CHROMA_DIR = Path(__file__).parent.parent / "data" / "chroma_db"


def build_vector_store() -> Chroma:
    """
    Load all guideline text files, split into chunks,
    embed with OpenAI, and store in ChromaDB.
    Call this once at startup (or when guidelines change).
    """
    documents = []

    # Load travel guidelines
    travel_path = RULES_DIR / "travel" / "travel_guidelines.txt"
    if travel_path.exists():
        loader = TextLoader(str(travel_path))
        docs = loader.load()
        for doc in docs:
            doc.metadata["insurance_type"] = "travel"
        documents.extend(docs)

    # Load motor guidelines
    motor_path = RULES_DIR / "motor" / "motor_guidelines.txt"
    if motor_path.exists():
        loader = TextLoader(str(motor_path))
        docs = loader.load()
        for doc in docs:
            doc.metadata["insurance_type"] = "motor"
        documents.extend(docs)

    if not documents:
        raise FileNotFoundError("No guideline files found in rules directory.")

    # Split into chunks — each chunk is one retrievable rule section
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
        separators=["\n\n", "\n", "- "]
    )
    chunks = splitter.split_documents(documents)

    # Embed and store
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    CHROMA_DIR.mkdir(parents=True, exist_ok=True)

    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=str(CHROMA_DIR),
        collection_name="underwriting_rules"
    )

    print(f"Vector store built: {len(chunks)} rule chunks indexed.")
    return vector_store


def load_vector_store() -> Chroma:
    """
    Load an existing ChromaDB vector store from disk.
    If it doesn't exist, build it first.
    """
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

    if CHROMA_DIR.exists() and any(CHROMA_DIR.iterdir()):
        return Chroma(
            persist_directory=str(CHROMA_DIR),
            embedding_function=embeddings,
            collection_name="underwriting_rules"
        )
    else:
        return build_vector_store()


def retrieve_relevant_rules(query: str, insurance_type: str, k: int = 6) -> str:
    """
    Retrieve the most relevant underwriting rules for a given
    application summary and insurance type.

    Returns a formatted string of relevant rules ready to
    inject into the LLM prompt.
    """
    vector_store = load_vector_store()

    # Filter by insurance type if known
    if insurance_type in ("travel", "motor"):
        filter_dict = {"insurance_type": insurance_type}
        results = vector_store.similarity_search(
            query, k=k, filter=filter_dict
        )
    else:
        results = vector_store.similarity_search(query, k=k)

    if not results:
        return "No specific guidelines found. Apply general underwriting principles."

    rules_text = "\n\n---\n\n".join([doc.page_content for doc in results])
    return rules_text
