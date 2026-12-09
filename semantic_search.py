

from pathlib import Path 
from embedding import get_embedding
from chunking import chunk_text
from similarity import cosine_similarity_np,cosine_similarity
from functools import lru_cache

KNOWLEDGE_DIR = Path("knowledge")

@lru_cache(maxsize=1)
def load_knowledge_base():
    documents=[]

    for file_path in KNOWLEDGE_DIR.glob("*.txt"):
        content = file_path.read_text(encoding="utf-8")
        if not content.strip():
            continue

        chunks = chunk_text(content, chunk_size=100, overlap=20)

        print(f"{file_path.name} : {len(chunks)} chunks")

        for i, chunk in enumerate(chunks):
            print(f"Generating embedding for {file_path.name} - chunk {i+1}...")

            embedding = get_embedding(chunk)
            documents.append({
                "filename": file_path.name,
                "chunk_id": i+1,
                "content": chunk,
                "embedding": embedding
            })
    return documents 

def retrieve(question):
    documents = load_knowledge_base()

    if not documents:
        return None, None

    # convert user's question to a vector
    question_embedding = get_embedding(question)

    best_document = None
    best_score = float("-inf")  # initial value: minus infinity

    # compare question against each document
    for document in documents:
        score = cosine_similarity_np(
            question_embedding,
            document["embedding"]
        )

        print(f"{document['filename']} chunk {document['chunk_id']}: {score:.4f}")

        if score > best_score:
            best_score = score
            best_document = document

    print(f"Best match score: {best_score:.4f}")

    return best_document["filename"], best_document["content"]



def retrieve_top_k(question, top_k=3, min_score=.6):
    documents = load_knowledge_base()

    if not documents:
        return None, None

    if top_k < 1:
        raise ValueError("top_k must be at least 1")

    if not -1 <= min_score <= 1:
        raise ValueError("min_score must be between -1 and 1")   

    question_embedding = get_embedding(question)

    results = []

    for document in documents:
        score = cosine_similarity_np(question_embedding, document["embedding"])


        if score >= min_score:
            results.append({
                "filename": document["filename"],
                "chunk_id": document["chunk_id"],
                "content": document["content"],
                "score": score
            })

    results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    top_results = results[:top_k]

    if not top_results:
        print("No chunks passed the thrreshold test ")

    context = "\n\n".join(
        f"Source: {item['filename']}, "
        f"Chunk {item['chunk_id']}\n"
        f"{item['content']}"
        for item in top_results
    )

    # collect unique filenames
    filenames = ", ".join(
        dict.fromkeys(
            item["filename"] for item in top_results
        )
    )

    # print matching results
    for item in top_results:
        print(
            f"{item['filename']} "
            f"- chunk {item['chunk_id']}: "
            f"{item['score']:.4f}"
        )

    return filenames, context
