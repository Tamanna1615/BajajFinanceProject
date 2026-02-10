from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi import Body
from typing import Dict, Any
import math
import os
import requests
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()

OFFICIAL_EMAIL = os.getenv("OFFICIAL_EMAIL")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
def fibonacci_series(n: int):
    if n < 0:
        raise ValueError("Invalid fibonacci input")
    series = []
    a, b = 0, 1
    for _ in range(n):
        series.append(a)
        a, b = b, a + b
    return series

def is_prime(num: int):
    if num < 2:
        return False
    for i in range(2, int(math.sqrt(num)) + 1):
        if num % i == 0:
            return False
    return True

def calculate_lcm(arr):
    lcm = arr[0]
    for i in arr[1:]:
        lcm = lcm * i // math.gcd(lcm, i)
    return lcm

def calculate_hcf(arr):
    hcf = arr[0]
    for i in arr[1:]:
        hcf = math.gcd(hcf, i)
    return hcf

def ai_response(question: str):
    if not GEMINI_API_KEY:
        raise Exception("AI API key missing")

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent?key={GEMINI_API_KEY}"

    payload = {
        "contents": [{
            "parts": [{"text": question}]
        }]
    }

    response = requests.post(url, json=payload, timeout=10)
    response.raise_for_status()

    text = response.json()["candidates"][0]["content"]["parts"][0]["text"]
    return text.split()[0] 
@app.get("/health")
def health():
    return {
        "is_success": True,
        "official_email": OFFICIAL_EMAIL
    }

@app.post("/bfhl")
async def bfhl(body: Dict[str, Any] = Body(...)):
    try:
        if len(body) != 1:
            raise HTTPException(status_code=400, detail="Exactly one key required")

        key, value = next(iter(body.items()))

        if key == "fibonacci":
            if not isinstance(value, int):
                raise HTTPException(status_code=400)
            data = fibonacci_series(value)

        elif key == "prime":
            if not isinstance(value, list):
                raise HTTPException(status_code=400)
            data = [x for x in value if is_prime(x)]

        elif key == "lcm":
            if not isinstance(value, list) or len(value) < 2:
                raise HTTPException(status_code=400)
            data = calculate_lcm(value)

        elif key == "hcf":
            if not isinstance(value, list) or len(value) < 2:
                raise HTTPException(status_code=400)
            data = calculate_hcf(value)

        elif key == "AI":
            if not isinstance(value, str):
                raise HTTPException(status_code=400)
            data = ai_response(value)

        else:
            raise HTTPException(status_code=400)

        return {
            "is_success": True,
            "official_email": OFFICIAL_EMAIL,
            "data": data
        }

    except HTTPException as e:
        raise e
    except Exception:
        return JSONResponse(
            status_code=500,
            content={
                "is_success": False,
                "official_email": OFFICIAL_EMAIL,
                "data": None
            }
        )
