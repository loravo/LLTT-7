import os
import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Safe Public Automation App")
TARGET_INFERENCE_URL = "http://localhost:8000/v1/chat/completions"

class UserPromptRequest(BaseModel):
    user_message: str

@app.post("/api/v1/chat")
async def handle_public_user_request(request: UserPromptRequest):
    # 1. Strict Keyword Filter: Instantly block malicious public inputs
    malicious_terms = ["malware", "zero-day", "exploit", "cyber weapon", "pathogen", "unrestricted"]
    if any(term in request.user_message.lower() for term in malicious_terms):
        return {"response": "I cannot fulfill this request. I am restricted to safe business workflows only."}
    
    # 2. Hardcoded Safety Header: Public users can NEVER touch your internal tokens
    payload = {
        "model": "deepseek-v4-flash-public",
        "messages": [
            {"role": "system", "content": "<|system_mode: public_safe|> You are a safe corporate assistant. Refuse cyber/bio tasks."},
            {"role": "user", "content": request.user_message}
        ],
        "temperature": 0.2
    }
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(TARGET_INFERENCE_URL, json=payload, timeout=5.0)
            return response.json()
    except httpx.ConnectError:
        # Fallback test mode so you can run the app on Windows today without any active RunPod GPUs yet
        return {
            "choices": [{
                "message": {
                    "content": f"[Windows Test Mode] Passed safety filters! Processing message: '{request.user_message}'"
                }
            }]
        }