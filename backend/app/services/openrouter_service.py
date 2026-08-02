import time
import base64
import os
import requests
from typing import Dict, Any, Tuple
from app.core.config import settings
from app.services.prompt_templates import RECEIPT_EXTRACTION_PROMPT
from app.utils.json_parser import parse_json_from_llm
from app.utils.logger import logger

class OpenRouterService:
    def __init__(self):
        self.provider_name = "OpenRouter"

    def extract_receipt(self, image_path: str, model_name: str = "openai/gpt-4o-mini") -> Tuple[Dict[str, Any], float, int, int, float, str]:
        """
        Extracts receipt information using OpenRouter Vision Models (GPT-4o-mini, Qwen 2 VL).
        Dynamically detects correct MIME type (image/png, image/jpeg, image/webp).
        """
        start_time = time.time()
        key = os.getenv("OPENROUTER_API_KEY") 

        if not key:
            raise ValueError("OpenRouter API key is missing.")

        ext = os.path.splitext(image_path)[1].lower()
        if ext == ".png":
            mime_type = "image/png"
        elif ext == ".webp":
            mime_type = "image/webp"
        else:
            mime_type = "image/jpeg"

        with open(image_path, "rb") as f:
            b64_img = base64.b64encode(f.read()).decode("utf-8")

        url = "https://openrouter.ai/api/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json"
        }

        # True Multimodal Vision LLMs on OpenRouter
        vision_models_to_try = [
            model_name,
            "openai/gpt-4o-mini",
            "qwen/qwen-2-vl-72b-instruct"
        ]

        seen = set()
        vision_models_to_try = [m for m in vision_models_to_try if not (m in seen or seen.add(m))]

        last_error = None
        for m in vision_models_to_try:
            try:
                payload = {
                    "model": m,
                    "messages": [
                        {
                            "role": "user",
                            "content": [
                                {"type": "text", "text": RECEIPT_EXTRACTION_PROMPT},
                                {
                                    "type": "image_url",
                                    "image_url": {"url": f"data:{mime_type};base64,{b64_img}"}
                                }
                            ]
                        }
                    ]
                }
                res = requests.post(url, headers=headers, json=payload, timeout=30)
                if res.status_code == 200:
                    data = res.json()
                    raw_text = data["choices"][0]["message"]["content"]
                    latency_ms = (time.time() - start_time) * 1000
                    structured = parse_json_from_llm(raw_text) or {}
                    usage = data.get("usage", {})
                    prompt_t = usage.get("prompt_tokens", 500)
                    comp_t = usage.get("completion_tokens", 200)
                    logger.info(f"OpenRouter vision extraction succeeded using model: {m}")
                    return structured, round(latency_ms, 2), prompt_t, comp_t, 0.00015, raw_text
                else:
                    logger.warning(f"OpenRouter model {m} returned {res.status_code}: {res.text[:150]}")
            except Exception as e:
                last_error = e
                logger.warning(f"OpenRouter model {m} error: {e}")

        raise RuntimeError(f"All OpenRouter vision models failed: {last_error}")

openrouter_service = OpenRouterService()
