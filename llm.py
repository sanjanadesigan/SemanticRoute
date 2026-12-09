import os
import requests
from dotenv import load_dotenv

load_dotenv()

SMALL_MODEL = "gemini-3.5-flash-lite"
LARGE_MODEL = "gemini-3.5-flash"

def generate_answer(query, model):
    url = (
        "https://generativelanguage.googleapis.com/"
        f"v1beta/models/{model}:generateContent"
    )

    response = requests.post(
        url,
        headers={
            "x-goog-api-key": os.environ["GEMINI_API_KEY"],
            "Content-Type": "application/json"
        },
        json={
            "systemInstruction": {
                "parts": [{"text": "Provide concise and accurate answers."}]
            },
            "contents": [
                {
                    "parts": [{"text": query}]
                }
            ],
            "generationConfig": {
                "temperature": 0,
                "maxOutputTokens": 1024
            }
        },
        timeout=120
    )

    if not response.ok:
        print(response.text)

    response.raise_for_status()
    result = response.json()

    parts = result["candidates"][0]["content"]["parts"]

    answer = "".join(
        part.get("text", "")
        for part in parts
        if not part.get("thought", False)
    )

    usage = result.get("usageMetadata", {})

    return {
        "answer": answer,
        "input_tokens": usage.get("promptTokenCount", 0),
        "output_tokens": (
            usage.get("candidatesTokenCount", 0)
            + usage.get("thoughtsTokenCount", 0)
        )
    }

if __name__ == "__main__":
    query = input("Enter your question: ")

    for model in [SMALL_MODEL, LARGE_MODEL]:
        print("\nTesting:", model)

        try:
            result = generate_answer(query, model)
            print(result["answer"])
            print("Input tokens:", result["input_tokens"])
            print("Output tokens:", result["output_tokens"])

        except requests.RequestException as error:
            print("Error:", error)