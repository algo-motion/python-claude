"""Search the Hanoi real estate document with a RAG pipeline."""

# Project imports
from python_claude.config import DATA_DIR
from python_claude.rag.chunking import load_text
from python_claude.rag.embeddings import generate_embeddings
from python_claude.rag.pipeline import build_index, search

# Constants
DOC_PATH = DATA_DIR / "hanoi_real_estate.md"
TOP_K = 2

# Main
if __name__ == "__main__":
    index = build_index(load_text(DOC_PATH), generate_embeddings)
    question = input("\nUser question: ")
    for document, distance in search(index, question, generate_embeddings, TOP_K):
        print(distance, "\n", document["content"], "\n")
