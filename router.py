import re

SMALL_MODEL = "openai/gpt-4.1-nano"
LARGE_MODEL = "openai/gpt-4.1-mini"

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
    if calculate_complexity(query) >= 3:
        return LARGE_MODEL

    return SMALL_MODEL

if __name__ == "__main__":
    query = input("Enter your question: ")
    print("Complexity:", calculate_complexity(query))
    print("Model:", select_model(query))