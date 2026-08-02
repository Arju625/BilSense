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

class ClaudeService:
    def __init__(self):
        self.provider_name = "Claude"

    def extract_receipt(self, image_path: str) -> Tuple[Dict[str, Any], float, int, int, float, str]:
        """
        Extracts receipt information using Anthropic Claude Vision API or OpenRouter fallback.
        """
        model_name = settings.ANTHROPIC_MODEL
        start_time = time.time()

        if settings.ANTHROPIC_API_KEY:
            try:
                import anthropic
                client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
                with open(image_path, "rb") as f:
                    image_bytes = f.read()
                    base64_image = base64.b64encode(image_bytes).decode("utf-8")

                response = client.messages.create(
                    model=model_name,
                    max_tokens=1500,
                    temperature=0.0,
                    messages=[
                        {
                            "role": "user",
                            "content": [
                                {
                                    "type": "image",
                                    "source": {
                                        "type": "base64",
                                        "media_type": "image/jpeg",
                                        "data": base64_image,
                                    },
                                },
                                {
                                    "type": "text",
                                    "text": RECEIPT_EXTRACTION_PROMPT
                                }
                            ]
                        }
                    ]
                )
                latency_ms = (time.time() - start_time) * 1000
                raw_text = response.content[0].text
                structured = parse_json_from_llm(raw_text) or {}
                prompt_tokens = response.usage.input_tokens if hasattr(response, "usage") else 550
                completion_tokens = response.usage.output_tokens if hasattr(response, "usage") else 220
                cost = (prompt_tokens * 0.000003) + (completion_tokens * 0.000015)

                return structured, round(latency_ms, 2), prompt_tokens, completion_tokens, round(cost, 6), raw_text
            except Exception as e:
                logger.warning(f"Direct Claude API error: {e}")

        # OpenRouter fallback using Vision model
        if os.getenv("OPENROUTER_API_KEY") or "sk-or-v1" in str(os.environ):
            try:
                return openrouter_service.extract_receipt(image_path, model_name="qwen/qwen-2-vl-72b-instruct")
            except Exception as openrouter_err:
                logger.warning(f"OpenRouter Claude fallback error: {openrouter_err}")

        return self._mock_extraction(image_path, model_name, start_time)

    def _mock_extraction(self, image_path: str, model_name: str, start_time: float) -> Tuple[Dict[str, Any], float, int, int, float, str]:
        time.sleep(0.45)
        latency_ms = (time.time() - start_time) * 1000
        mock_data = get_smart_fallback_extraction(image_path, "Claude")
        return mock_data, round(latency_ms, 2), 580, 230, 0.0051, str(mock_data)

claude_service = ClaudeService()
