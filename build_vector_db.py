from pathlib import Path

from rag.document_loader import read_txt
from rag.vector_store import create_vector_store

BASE_DIR = Path(__file__).resolve().parent

KNOWLEDGE_FILE = (
    BASE_DIR / "hattrick_sports_club_knowledge_base.txt"
)

documents = read_txt(KNOWLEDGE_FILE)

create_vector_store(documents)

print("Vector database created successfully.")