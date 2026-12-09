from similarity import cosine_similarity
from database import save_cache, load_cache

def add_to_cache(query, answer, embedding):
    save_cache(query, answer, embedding)

def search_cache(query_embedding, threshold=0.85):

    cache = load_cache()

    highest = -1.0
    best_entry = None

    for entry in cache:

        if entry["embedding"].shape != query_embedding.shape:
            continue

        similarity = cosine_similarity(
            query_embedding,
            entry["embedding"]
        )

        if similarity > highest:
            highest = similarity
            best_entry = entry

    if best_entry is not None and highest >= threshold:
        return {
            "answer": best_entry["answer"],
            "similarity": highest,
            "matched_query": best_entry["query"]
        }

    return {
        "answer": None,
        "similarity": highest if best_entry is not None else None,
        "matched_query": None
    }