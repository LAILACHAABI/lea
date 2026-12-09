from openai import OpenAI
from dotenv import load_dotenv
import os
load_dotenv()

client= OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

def get_embedding(text):
    return client.embeddings.create(
        model=os.getenv("EMBEDDING_MODEL"),
        input=text
    ).data[0].embedding


if __name__ == "__main__":
    print(get_embedding("Python is a programming language"))