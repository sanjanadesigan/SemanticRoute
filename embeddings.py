import os
import requests
import numpy as np
from dotenv import load_dotenv

load_dotenv()

def generate_embeddings(sentence):
    model = os.getenv("GEMINI_EMBEDDING_MODEL", "gemini-embedding-001")

    url = (
        "https://generativelanguage.googleapis.com/"
        f"v1beta/models/{model}:embedContent"
    )

    response = requests.post(
        url,
        headers={
            "x-goog-api-key": os.environ["GEMINI_API_KEY"],
            "Content-Type": "application/json"
        },
        json={
            "model": f"models/{model}",
            "content": {
                "parts": [{"text": sentence}]
            },
            "outputDimensionality": 768
        },
        timeout=60
    )

    if not response.ok:
        print(response.text)

    response.raise_for_status()
    result = response.json()

    return np.array(
        result["embedding"]["values"],
        dtype=np.float64
    )

if __name__ == "__main__":
    sentence = input("Enter your question: ")
    embedding = generate_embeddings(sentence)
    print("Dimensions:", embedding.shape)