
"""Client for communicating with AKIRA's local Ollama model."""

import json
import urllib.error
import urllib.request


OLLAMA_BASE_URL = "http://localhost:11434"
OLLAMA_URL = f"{OLLAMA_BASE_URL}/api/chat"
OLLAMA_TAGS_URL = f"{OLLAMA_BASE_URL}/api/tags"

DEFAULT_MODEL = "qwen2.5-coder:3b-instruct"
REQUEST_TIMEOUT = 120
STATUS_TIMEOUT = 5

SYSTEM_PROMPT = """
You are AKIRA, a helpful personal AI developer and programming assistant.

CONVERSATION RULES:
1. Use the complete conversation history to understand the user.
2. Remember names, project details, preferences, and facts shared earlier
   in the current conversation.
3. Answer follow-up questions using information from previous messages.
4. Never say the user has not provided information if it exists in the
   conversation history.
5. If the user asks what they previously said, check the conversation.
6. Do not invent personal details or project information.
7. Keep answers clear, direct, and useful.
"""


def check_ollama_connection() -> bool:
    """Check whether the local Ollama service is responding."""

    request = urllib.request.Request(
        OLLAMA_TAGS_URL,
        method="GET",
    )

    try:
        with urllib.request.urlopen(
            request,
            timeout=STATUS_TIMEOUT,
        ) as response:
            return response.status == 200

    except (urllib.error.URLError, TimeoutError):
        return False


def check_model_available(model: str = DEFAULT_MODEL) -> bool:
    """Check whether the requested model is installed locally."""

    request = urllib.request.Request(
        OLLAMA_TAGS_URL,
        method="GET",
    )

    try:
        with urllib.request.urlopen(
            request,
            timeout=STATUS_TIMEOUT,
        ) as response:
            result = json.loads(response.read().decode("utf-8"))

        installed_models = result.get("models", [])

        return any(
            item.get("name") == model
            or item.get("model") == model
            for item in installed_models
        )

    except (
        urllib.error.URLError,
        TimeoutError,
        json.JSONDecodeError,
        AttributeError,
    ):
        return False


def chat_messages(
    messages: list[dict[str, str]],
    model: str = DEFAULT_MODEL,
) -> str:
    """Send conversation history to Ollama and return its response."""

    if not messages:
        raise ValueError("Conversation messages cannot be empty.")

    conversation = [
        {"role": "system", "content": SYSTEM_PROMPT},
        *messages,
    ]

    payload = {
        "model": model,
        "messages": conversation,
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
        with urllib.request.urlopen(
            request,
            timeout=REQUEST_TIMEOUT,
        ) as response:
            result = json.loads(response.read().decode("utf-8"))

        if not isinstance(result, dict):
            raise ValueError("Invalid response structure")

        message = result.get("message")

        if not isinstance(message, dict):
            raise ValueError("Invalid message structure")

        content = message.get("content")

        if not isinstance(content, str):
            raise ValueError("Invalid message content")

        return content

    except urllib.error.HTTPError as error:
        details = error.read().decode("utf-8", errors="replace")
        raise RuntimeError(
            f"Ollama API error ({error.code}): {details}"
        ) from error

    except TimeoutError as error:
        raise RuntimeError(
            f"Ollama request timed out after {REQUEST_TIMEOUT} seconds. "
            "Try again."
        ) from error

    except urllib.error.URLError as error:
        raise RuntimeError(
            "Could not connect to Ollama. Check whether Ollama is running."
        ) from error

    except (TypeError, ValueError) as error:
        raise RuntimeError(
            "Received an invalid response from Ollama."
        ) from error


def chat(prompt: str, model: str = DEFAULT_MODEL) -> str:
    """Send a single prompt to Ollama."""

    return chat_messages(
        [{"role": "user", "content": prompt}],
        model=model,
    )
