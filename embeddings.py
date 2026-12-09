import requests
import numpy as np

def generate_embeddings(sentence):
    data = {
        "model": "all-minilm",
        "input": sentence
    }

    response = requests.post(
        "http://localhost:11434/api/embed",
        json=data,
        timeout=120
    )

    response.raise_for_status()
    result = response.json()

    return np.array(result["embeddings"][0], dtype=np.float64)

if __name__ == "__main__":
    sentence = input("Enter your question: ")
    embedding = generate_embeddings(sentence)
    print("Embedding:", embedding)
    print("Dimensions:", embedding.shape)