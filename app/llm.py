from openai import OpenAI
from .config import settings

def generate(instructions: str, task: str, context: str = "") -> str | None:
    """Call the configured model; return None when no provider key is configured."""
    api_key = settings.openai_api_key.get_secret_value()
    if not api_key:
        return None
    client = OpenAI(api_key=api_key, timeout=45.0, max_retries=1)
    response = client.responses.create(
        model=settings.openai_model,
        instructions=instructions,\n        max_output_tokens=1200,
        input=f"Task:\n{task}\n\nContext from prior agents:\n{context or 'None'}",
    )
    return response.output_text
