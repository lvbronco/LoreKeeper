"""Writer: call Ollama or OpenAI to generate scene text from a prompt."""
import httpx

from app.config import settings


def _generate_ollama(prompt: str, model: str | None = None, base_url: str | None = None) -> str:
    url = (base_url or settings.ollama_base_url).rstrip("/") + "/api/generate"
    payload = {
        "model": model or settings.ollama_chat_model,
        "prompt": prompt,
        "stream": False,
    }
    with httpx.Client(timeout=120.0) as client:
        r = client.post(url, json=payload)
        r.raise_for_status()
        data = r.json()
    return data.get("response", "").strip()


def _generate_openai(prompt: str, model: str | None = None) -> str:
    from openai import OpenAI

    if not settings.openai_api_key:
        raise ValueError("OPENAI_API_KEY is required when ai_provider=openai")
    client = OpenAI(api_key=settings.openai_api_key)
    resp = client.chat.completions.create(
        model=model or settings.openai_chat_model,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=2048,
    )
    if not resp.choices:
        return ""
    return (resp.choices[0].message.content or "").strip()


def generate(
    prompt: str,
    model: str | None = None,
    base_url: str | None = None,
    provider: str | None = None,
) -> str:
    """Generate scene text using configured provider (Ollama or OpenAI)."""
    use = (provider or settings.ai_provider).lower()
    if use == "openai":
        return _generate_openai(prompt, model=model)
    return _generate_ollama(prompt, model=model, base_url=base_url)


def generate_multiple(
    prompt: str,
    count: int = 3,
    model: str | None = None,
    base_url: str | None = None,
    provider: str | None = None,
) -> list[str]:
    """Generate `count` variations (same prompt, may vary)."""
    results: list[str] = []
    for _ in range(count):
        text = generate(prompt, model=model, base_url=base_url, provider=provider)
        if text:
            results.append(text)
    return results
