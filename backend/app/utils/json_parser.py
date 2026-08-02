import json
import re
from typing import Dict, Any, Optional
from app.utils.logger import logger

def parse_json_from_llm(raw_output: str) -> Optional[Dict[str, Any]]:
    """
    Parses LLM responses that may be wrapped in ```json ... ``` codeblocks or contain leading/trailing text.
    """
    if not raw_output or not isinstance(raw_output, str):
        return None

    cleaned = raw_output.strip()

    # Match ```json ... ``` code block
    json_block_match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", cleaned, re.IGNORECASE)
    if json_block_match:
        cleaned = json_block_match.group(1).strip()

    # Try direct parse
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass

    # Try finding outer braces `{ ... }`
    brace_match = re.search(r"(\{[\s\S]*\})", cleaned)
    if brace_match:
        try:
            return json.loads(brace_match.group(1))
        except json.JSONDecodeError:
            pass

    # Try trailing comma fix or basic repair
    try:
        repaired = re.sub(r",\s*([\]}])", r"\1", cleaned)
        return json.loads(repaired)
    except Exception as e:
        logger.error(f"Failed to parse LLM JSON output: {e}\nRaw content: {raw_output[:200]}")
        return None
