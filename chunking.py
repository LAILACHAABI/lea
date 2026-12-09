

from pathlib import Path 


def chunk_text(text, chunk_size=100, overlap=20):
    if chunk_size<=0 or not 0<=overlap < chunk_size:
        raise ValueError("Invalid chunk size or overlap")

    words= text.split()
    chunks = []
    step = chunk_size - overlap    

    for i in range(0, len(words), step):
        chunk = " ".join(words[i:i + chunk_size])

        if chunk:
            chunks.append(chunk)
    return chunks        



# file_path = Path("knowledge/company_policy.txt")

# content = file_path.read_text(encoding="utf-8")
# chunk_list = chunk_text(content)

# print(f"Total words: {len(content.split())}")
# print(f"Total chunks: {len(chunk_list)}")


# for i, chunk in enumerate(chunk_list, start=1):
#     print(f"\n{'=' * 40} chunk {i} {'=' * 40}")
#     print(chunk)
#     print(f"Words: {len(chunk.split())}")

