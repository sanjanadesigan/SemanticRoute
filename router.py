import re

SMALL_MODEL = "qwen2.5:0.5b"
LARGE_MODEL = "qwen2.5:3b"

def calculate_complexity(query):
    weights = {
        "derive": 3,
        "debug": 3,
        "prove": 3,
        "implement": 2,
        "design": 2,
        "analyze": 2,
        "analyse": 2,
        "compare": 1,
        "explain": 1
    }

    words = re.findall(r"\b\w+\b", query.lower())
    score = 0

    for keyword, weight in weights.items():
        if keyword in words:
            score += weight

    if len(words) > 30:
        score += 2

    return score

def select_model(query):
    score = calculate_complexity(query)

    if score >= 3:
        return LARGE_MODEL

    return SMALL_MODEL

if __name__ == "__main__":
    query = input("Enter your question: ")
    print("Complexity score:", calculate_complexity(query))
    print("Selected model:", select_model(query))