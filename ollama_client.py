import requests
import os
from dotenv import load_dotenv

load_dotenv()
OLLAMA_URL = os.getenv("OLLAMA_URL", "").strip()
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "").strip()

def summarize_market(raw_data):
    if not OLLAMA_URL or not OLLAMA_MODEL:
        return "⚠️ Ollama configuration missing."

    payload = {
        "model": OLLAMA_MODEL,
        "prompt": f"Summarize today's US market condition based on:\n{raw_data}",
        "stream": False
    }

    try:
        response = requests.post(OLLAMA_URL, json=payload, timeout=30)
        response.raise_for_status()
        result = response.json()
        print("🔍 Ollama raw response:", result)

        # Handle multiple response formats
        summary = result.get("response") or result.get("message", {}).get("content", "")
        summary = summary.strip()

        if not summary or "unable to accurately summarize" in summary.lower():
            return "⚠️ Summary incomplete due to missing data."

        return summary

    except Exception as e:
        print(f"❌ Ollama error: {e}")
        try:
            print("📦 Response text:", response.text)
        except:
            pass
        return "⚠️ Failed to generate summary from local model."