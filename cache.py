from similarity import cosine_similarity
from database import save_cache, load_cache, DB_PATH

def add_to_cache(query, answer, embedding, db_path=DB_PATH):
    save_cache(query, answer, embedding, db_path)

def search_cache(query_embedding, threshold=0.85,
                 db_path=DB_PATH):

    cache = load_cache(db_path)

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