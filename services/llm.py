import os
import json
from openai import OpenAI
from typing import Dict, Any, List
from core.config import (
    NEBIUS_BASE_URL, 
    DEFAULT_MODEL, 
    LLM_TIMEOUT, 
    SYSTEM_PROMPT,
    DEFAULT_TEMPERATURE,
    DEFAULT_MAX_TOKENS
)

def _clean_llm_response(data: Dict[str, Any]) -> Dict[str, Any]:
    """Ensures LLM response types match the schema."""
    summary = data.get("summary")
    data["summary"] = str(summary) if summary is not None else ""
    techs = data.get("technologies")
    data["technologies"] = [str(t) for t in techs] if isinstance(techs, list) else []
    struct = data.get("structure")
    if not isinstance(struct, str):
        data["structure"] = json.dumps(struct) if struct is not None else ""
    return data

async def summarize_repo(repo_context: Dict[str, Any]) -> Dict[str, Any]:
    """Generates summary via Nebius AI."""
    api_key = os.getenv("NEBIUS_API_KEY")
    if not api_key:
        return {"error": "Nebius API Key missing."}

    tree = repo_context.get("tree", "")
    files = repo_context.get("file_contents", {})
    context_str = f"Repository Tree:\n{tree}\n\nTop-level File Contents:\n"
    for name, content in files.items():
        context_str += f"--- {name} ---\n{content}\n\n"

    try:
        client = OpenAI(base_url=NEBIUS_BASE_URL, api_key=api_key)
        response = client.chat.completions.create(
            model=DEFAULT_MODEL,
            messages=[{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": context_str}],
            response_format={"type": "json_object"},
            temperature=DEFAULT_TEMPERATURE,
            max_tokens=DEFAULT_MAX_TOKENS,
            timeout=LLM_TIMEOUT
        )
        data = json.loads(response.choices[0].message.content)
        return _clean_llm_response(data)
    except Exception as e:
        return {"error": f"LLM Failure: {str(e)}"}
