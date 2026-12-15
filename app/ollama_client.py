"""Client for communicating with AKIRA's local Ollama model."""

import json
import urllib.error
import urllib.request


OLLAMA_URL = "http://localhost:11434/api/chat"
DEFAULT_MODEL = "qwen2.5-coder:3b-instruct"


def chat(prompt: str, model: str = DEFAULT_MODEL) -> str:
    """Send a prompt to Ollama and return the model's response."""

    payload = {
        "model": model,
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "stream": False,
    }

    data = json.dumps(payload).encode("utf-8")

    request = urllib.request.Request(
        OLLAMA_URL,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            result = json.loads(response.read().decode("utf-8"))

        return result["message"]["content"]

    except urllib.error.HTTPError as error:
        details = error.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Ollama API error ({error.code}): {details}") from error

    except urllib.error.URLError as error:
        raise RuntimeError(
            "Could not connect to Ollama. Check whether Ollama is running."
        ) from error

    except (KeyError, json.JSONDecodeError) as error:
        raise RuntimeError("Received an invalid response from Ollama.") from error