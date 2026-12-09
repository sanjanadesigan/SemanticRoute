import requests

def generate_answer(query, model):
    data = {
        "model": model,
        "prompt": query,
        "stream": False,
        "options": {
            "temperature": 0,
            "num_predict": 256
        }
    }

    response = requests.post(
        "http://localhost:11434/api/generate",
        json=data,
        timeout=180
    )

    response.raise_for_status()
    result = response.json()

    return {
        "answer": result["response"],
        "input_tokens": result.get("prompt_eval_count", 0),
        "output_tokens": result.get("eval_count", 0)
    }

if __name__ == "__main__":
    query = input("Enter your question: ")

    print("Small model:")
    print(generate_answer(query, "qwen2.5:0.5b"))

    print("Large model:")
    print(generate_answer(query, "qwen2.5:3b"))