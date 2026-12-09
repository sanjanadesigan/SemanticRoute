import time

from embeddings import generate_embeddings
from cache import search_cache, add_to_cache
from router import select_model, calculate_complexity, LARGE_MODEL
from llm import generate_answer
from metrics import calculate_cost
from database import initialize_database, log_request, DB_PATH

def process_query(query, threshold=0.85, use_cache=True,
                  use_routing=True, db_path=DB_PATH):

    query = query.strip()

    if not query:
        raise ValueError("Question cannot be empty")

    if not 0 <= threshold <= 1:
        raise ValueError("Threshold must be between 0 and 1")

    start = time.perf_counter()

    initialize_database(db_path)

    cached = {
        "answer": None,
        "similarity": None,
        "matched_query": None
    }

    embedding = None

    if use_cache:
        embedding = generate_embeddings(query)
        cached = search_cache(
            embedding, threshold, db_path
        )

    if cached["answer"] is not None:
        answer = cached["answer"]
        model = "cache"
        cache_hit = True
        input_tokens = 0
        output_tokens = 0

    else:
        cache_hit = False

        if use_routing:
            model = select_model(query)
        else:
            model = LARGE_MODEL

        result = generate_answer(query, model)

        answer = result["answer"]
        input_tokens = result["input_tokens"]
        output_tokens = result["output_tokens"]

        if use_cache:
            add_to_cache(
                query, answer, embedding, db_path
            )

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

    log_request(data, db_path)

    return data

if __name__ == "__main__":
    while True:
        query = input("\nEnter your question: ")

        if query.strip().lower() == "exit":
            break

        if not query.strip():
            continue

        try:
            result = process_query(query)

            print("Cache:", "Hit" if result["cache_hit"] else "Miss")
            print("Model:", result["model"])
            print("Similarity:", result["similarity"])
            print("Answer:", result["answer"])
            print("Input tokens:", result["input_tokens"])
            print("Output tokens:", result["output_tokens"])
            print("Latency:", round(result["latency"], 4), "seconds")
            print("Estimated cost: $", format(result["cost"], ".8f"))

        except Exception as error:
            print("Error:", error)