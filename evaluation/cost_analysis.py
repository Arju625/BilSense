def calculate_cost(provider_name: str, prompt_tokens: int, completion_tokens: int) -> float:
    if provider_name == "Gemini":
        return (prompt_tokens * 0.000000075) + (completion_tokens * 0.0000003)
    elif provider_name == "OpenAI":
        return (prompt_tokens * 0.0000025) + (completion_tokens * 0.00001)
    elif provider_name == "Claude":
        return (prompt_tokens * 0.000003) + (completion_tokens * 0.000015)
    return 0.001
