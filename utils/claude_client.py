import os
import anthropic
from dotenv import load_dotenv

load_dotenv()

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
MODEL = "claude-sonnet-4-6"


def call_claude(system: str, user_content: str, use_cache: bool = True) -> str:
    system_block = {"type": "text", "text": system}
    if use_cache:
        system_block["cache_control"] = {"type": "ephemeral"}

    response = client.messages.create(
        model=MODEL,
        max_tokens=4096,
        system=[system_block],
        messages=[{"role": "user", "content": user_content}],
    )
    return response.content[0].text


def strip_fences(text: str) -> str:
    """Remove markdown code fences from a string before JSON parsing."""
    text = text.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        # drop opening fence line
        lines = lines[1:]
        # drop closing fence line
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        text = "\n".join(lines).strip()
    return text
