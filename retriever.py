
import re
from pathlib import Path

KNOWLEDGE_DIR = Path ("knowledge" )
STOP_WORDS = {
"a", "an", "the", "is", "are", "do", "does",
"how", "what", "when", "where", "who",
"to", "of", "in", "on", "for", "and", "get"
}

def load_documents():
    documents = {}
    for file in KNOWLEDGE_DIR.glob("*.txt"):
        documents[file.name] = file.read_text(encoding="utf-8")
    return documents


def get_keywords(text):
    words = re.findall(r"\b[a-zA-Z]+\b", text.lower())
    return {
        word for word in words
        if word not in STOP_WORDS
    }



def retrieve(question):
    documents = load_documents()
    question_words = get_keywords(question)

    best_score = 0
    best_filename = None
    best_content = None

    for filename, content in documents.items():
        content_words = get_keywords(content)
    
    # Count matching keywords
        score = len(question_words & content_words)
        if score >  best_score:
            best_score = score
            best_filename = filename
            best_content = content
    return best_filename, best_content
