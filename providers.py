"""providers.py: five names models behind one openAi interface, plus a few utility functions for the course."""

import os
from dotenv import load_dotenv
from openai import OpenAI
load_dotenv(override=True)


GROQ="https://api.groq.com/openai/v1"
GEMINI="https://generativelanguage.googleapis.com/v1beta/openai"
OPENROUTER="https://openrouter.ai/v1"
LOCAL="http://localhost:11434/v1"

PROVIDERS = {
  # YOU: name -> (url, key variable, model)

    "grod-small": (GROQ, os.getenv("API_KEY"),"openai/gpt-oss-20b"),
    "grod-large": (GROQ, os.getenv("API_KEY"),"openai/gpt-oss-120b"),

    "gemini": (GEMINI, os.getenv("GEMINI_API_KEY"), os.getenv("GEMINI_MODEL")),
    "openrouter": (OPENROUTER, os.getenv("OPENROUTER_API_KEY"), os.getenv("MODEL")),
    "local": (LOCAL, os.getenv("API_KEY"), os.getenv("MODEL"))

}
def connect(name):
    # YOU
    url, key_var, model = PROVIDERS[name]

    key = os.getenv(key_var) if key_var else "ollama"

    return OpenAI(base_url=url, api_key=key), model
