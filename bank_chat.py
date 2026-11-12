import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

env_file = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(env_file, override=True)

required_settings = ("BASE_URL", "API_KEY", "MODEL")
missing_settings = [
    name for name in required_settings
    if not os.getenv(name) or os.getenv(name, "").lower().startswith("paste_your_")
]
if missing_settings:
    raise RuntimeError(
        f"Configure {', '.join(missing_settings)} in {env_file} before running bank_chat.py."
    )

client = OpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"))
MODEL = os.getenv("MODEL")

PRICE_IN, PRICE_OUT,INR = 0.075, 0.30, 95.0 # $/1M  tokens
history = [{"role": "system", "content": "You are a concise banking assistant."}]

def ask(question):
    history.append({"role": "user", "content": question})
    response = client.chat.completions.create(
        model=MODEL,
        messages=history
    )
    answer = response.choices[0].message.content
    history.append({"role": "assistant", "content": answer})
    u = response.usage
    if u is None:
        raise RuntimeError("The API response did not include token usage; unable to calculate cost.")
    cost=(u.prompt_tokens * PRICE_IN + u.completion_tokens * PRICE_OUT) / 1_000_000 * INR
    # print(f"Token usage: {u.prompt_tokens} (input) + {u.completion_tokens} (output)")
    # print(f"Cost: ₹{cost:.2f}")
    return answer, u, cost


def main():
    total = 0.0
    print(f"Bank assistant on {MODEL}. Type 'quit' to exit.")
    while True:
        question = input("\nYou: ").strip()
        if question.lower() in {"quit", "exit"}:
            break
        if not question:
            continue
        answer, u, cost = ask(question)
        total += cost
        print(f"Bot: {answer}")
        print(f"[in {u.prompt_tokens} · out {u.completion_tokens} · ₹{cost:.4f} this turn · ₹{total:.4f} total]")
if __name__ == "__main__":
    main()