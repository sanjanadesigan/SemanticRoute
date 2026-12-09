import time

from embeddings import generate_embeddings
from cache import search_cache, add_to_cache
from router import select_model, calculate_complexity
from llm import generate_answer
from metrics import calculate_cost
from database import initialize_database, log_request

def process_query(query, threshold=0.85):

    query = query.strip()

    if not query:
        raise ValueError("Question cannot be empty")

    if len(query) > 1000:
        raise ValueError("Maximum question length is 1000 characters")

    if not 0 <= threshold <= 1:
        raise ValueError("Invalid similarity threshold")

    start = time.perf_counter()

    embedding = generate_embeddings(query)
    cached = search_cache(embedding, threshold)

    if cached["answer"] is not None:

        answer = cached["answer"]
        model = "cache"
        cache_hit = True
        input_tokens = 0
        output_tokens = 0

    else:

        model = select_model(query)
        result = generate_answer(query, model)

        answer = result["answer"]
        input_tokens = result["input_tokens"]
        output_tokens = result["output_tokens"]
        cache_hit = False

        if not answer.strip():
            raise RuntimeError("The model returned an empty answer")

        add_to_cache(query, answer, embedding)

    cost = calculate_cost(
        model, input_tokens, output_tokens
    )

    latency = time.perf_counter() - start

    data = {
        "query": query,
        "answer": answer,
        "cache_hit": cache_hit,
        "model": model,
        "similarity": cached["similarity"],
        "matched_query": cached["matched_query"],
        "complexity": calculate_complexity(query),
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "cost": cost,
        "latency": latency
    }

    log_request(data)

    return data

if __name__ == "__main__":

    initialize_database()

    while True:

        query = input("\nEnter your question: ")

        if query.lower() == "exit":
            break

        try:
            result = process_query(query)

            for key, value in result.items():
                print(key, ":", value)

        except Exception as error:
            print("Error:", error)