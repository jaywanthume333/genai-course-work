"""Session 8: our branch become a service that other system can cal."""

import os
from pathlib import Path
from typing import Literal

import httpx
from dotenv import load_dotenv                    ### d,f,o,p
from fastapi import FastAPI, HTTPException
from openai import AsyncOpenAI
from pydantic import BaseModel, Field,ValidationError

HEAD_OFFICE = "http://127.0.0.1:8006"
KEY ="demo-key"

RATES ={"USD": 84.5, "EUR": 91.2, "GBP": 107.3}

app = FastAPI(title="Setu Bank Branch API")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/rates/{currency}")
def get_rate(currency: str):
    if currency not in RATES:
        raise HTTPException(status_code=404, detail="Currency not found")
    return {"currency": currency, "rate": RATES[currency]}


class Application(BaseModel):
    name: str = Field(min_length=1)
    amount: int = Field(gt=0)


application = []


@app.post("/applications", status_code=201)
def create_application(app: Application):
    application.append(app)
    return {"id": f"BR--{len(application)}", "name": app.name, "amount": app.amount}



@app.get("/quote")
async def quote(amount: int, currency: str ="USD"):
    headers={"Authorization": f"Bearer {KEY}"}
    try:
        async with httpx.AsyncClient(base_url=HEAD_OFFICE, headers=headers) as client:
            response = await client.get("/rates",params={"from": currency, "to": "INR"})
    except httpx.ConnectError:
        raise HTTPException(status_code=502, detail="the head office is not answering")
    if response.status_code==404:
        raise HTTPException(status_code=404, detail=f"the head office has no rate for {currency}")
    response.raise_for_status()
    rate = response.json()["rate"]
    return {"amount": amount, "currency": currency, "rate": rate,"rupees": round(amount*rate)}


load_dotenv(override=True)
client=AsyncOpenAI(base_url=os.getenv("BASE_URL"),api_key=os.getenv("API_KEY"))
MODEL= os.getenv("MODEL")

PROMPT_FILE = Path(__file__).parent / "prompts" / "classify_v4.txt"
SYSTEM = PROMPT_FILE.read_text(encoding="utf-8")


class complaint(BaseModel):
    text: str = Field(min_length=10)

class Classification(BaseModel):
    category: Literal["Card", "Loan", "Account", "Digital"]
    urgency: Literal["Low", "Medium", "High"]

@app.post("/classify")
async def classify(complaint: complaint):
    messages=[
        {"role":"system","content": SYSTEM},
        {"role":"user","content": f"<complaint>\n{complaint.text}\n</complaint>"},
    ]
    for attempt in range(2):
        reply = await client.chat.completions.create(model=MODEL, messages=messages,
                                                     response_format={"type": "json_object"})
        raw = reply.choices[0].message.content
        try:
            return Classification.model_validate_json(raw)
        except ValidationError as error:
            messages.append({"role": "assistant", "content": raw})
            messages.append({"role": "user", "content": f"that answer was not valid: {error}. Answer again in JSON"})
    raise HTTPException(status_code=502, detail="the LLM did not give valid answer")