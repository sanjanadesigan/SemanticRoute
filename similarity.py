import numpy as np
from embeddings import generate_embeddings

def cosine_similarity(embedding1, embedding2):
    dot_product = np.dot(embedding1, embedding2)
    norm1 = np.linalg.norm(embedding1)
    norm2 = np.linalg.norm(embedding2)

    if norm1 == 0 or norm2 == 0:
        return 0.0

    return float(dot_product / (norm1 * norm2))

if __name__ == "__main__":
    sentence1 = input("Enter first question: ")
    sentence2 = input("Enter second question: ")

    embedding1 = generate_embeddings(sentence1)
    embedding2 = generate_embeddings(sentence2)

    print("Cosine similarity:",
          cosine_similarity(embedding1, embedding2))