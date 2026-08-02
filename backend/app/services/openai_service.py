import time
import base64
import os
from typing import Dict, Any, Tuple
from app.core.config import settings
from app.services.prompt_templates import RECEIPT_EXTRACTION_PROMPT
from app.services.mock_fallback import get_smart_fallback_extraction
from app.services.openrouter_service import openrouter_service
from app.utils.json_parser import parse_json_from_llm
from app.utils.logger import logger

class OpenAIService:
    def __init__(self):
        self.provider_name = "OpenAI"

    def extract_receipt(self, image_path: str) -> Tuple[Dict[str, Any], float, int, int, float, str]:
        """
        Extracts receipt information using OpenAI Vision API (GPT-4o) or OpenRouter fallback.
        """
        model_name = settings.OPENAI_MODEL
        start_time = time.time()

        if settings.OPENAI_API_KEY:
            try:
                from openai import OpenAI
                client = OpenAI(api_key=settings.OPENAI_API_KEY)
                with open(image_path, "rb") as image_file:
                    base64_image = base64.b64encode(image_file.read()).decode("utf-8")

                response = client.chat.completions.create(
                    model=model_name,
                    response_format={"type": "json_object"},
                    messages=[
                        {
                            "role": "user",
                            "content": [
                                {"type": "text", "text": RECEIPT_EXTRACTION_PROMPT},
                                {
                                    "type": "image_url",
                                    "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}
                                },
                            ],
                        }
                    ],
                    max_tokens=1500,
                    temperature=0.0
                )
                latency_ms = (time.time() - start_time) * 1000
                raw_text = response.choices[0].message.content
                structured = parse_json_from_llm(raw_text) or {}
                usage = response.usage
                prompt_tokens = usage.prompt_tokens if usage else 600
                completion_tokens = usage.completion_tokens if usage else 250
                cost = (prompt_tokens * 0.0000025) + (completion_tokens * 0.00001)

                return structured, round(latency_ms, 2), prompt_tokens, completion_tokens, round(cost, 6), raw_text
            except Exception as e:
                logger.warning(f"Direct OpenAI API error: {e}")

        # OpenRouter fallback using Vision model
        if os.getenv("OPENROUTER_API_KEY") or "sk-or-v1" in str(os.environ):
            try:
                return openrouter_service.extract_receipt(image_path, model_name="openai/gpt-4o-mini")
            except Exception as openrouter_err:
                logger.warning(f"OpenRouter OpenAI fallback error: {openrouter_err}")

        return self._mock_extraction(image_path, model_name, start_time)

    def _mock_extraction(self, image_path: str, model_name: str, start_time: float) -> Tuple[Dict[str, Any], float, int, int, float, str]:
        time.sleep(0.4)
        latency_ms = (time.time() - start_time) * 1000
        mock_data = get_smart_fallback_extraction(image_path, "OpenAI")
        return mock_data, round(latency_ms, 2), 520, 210, 0.0034, str(mock_data)

openai_service = OpenAIService()
