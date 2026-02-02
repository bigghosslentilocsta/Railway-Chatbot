import requests
from django.conf import settings


class GroqLLM:
    def __init__(self):
        self.primary_key = settings.GROQ_API_KEY_1
        self.fallback_key = settings.GROQ_API_KEY_2
        self.primary_model = settings.GROQ_MODEL_PRIMARY
        self.fallback_model = settings.GROQ_MODEL_FALLBACK
        self.url = "https://api.groq.com/openai/v1/chat/completions"

    def _call(self, api_key: str, model: str, messages):
        resp = requests.post(
            self.url,
            headers={"Authorization": f"Bearer {api_key}"},
            json={
                "model": model,
                "messages": messages,
                "temperature": 0.2,
            },
            timeout=60,
        )
        if resp.status_code != 200:
            raise RuntimeError(f"Groq API error: {resp.status_code} {resp.text}")
        data = resp.json()
        return data["choices"][0]["message"]["content"]

    def generate(self, messages):
        try:
            if not self.primary_key:
                raise RuntimeError("Primary Groq API key missing")
            return self._call(self.primary_key, self.primary_model, messages)
        except Exception:
            if not self.fallback_key:
                raise
            return self._call(self.fallback_key, self.fallback_model, messages)


LLM = GroqLLM()
