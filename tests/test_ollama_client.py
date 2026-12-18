
"""Tests for AKIRA's Ollama client."""

import json
import unittest
from unittest.mock import MagicMock, patch
from urllib.error import HTTPError, URLError

from app.ollama_client import (
    check_model_available,
    check_ollama_connection,
    chat,
    chat_messages,
)


class TestOllamaClient(unittest.TestCase):

    @patch("app.ollama_client.urllib.request.urlopen")
    def test_successful_response(self, mock_urlopen):
        response = MagicMock()
        response.read.return_value = json.dumps({
            "message": {"content": "Python is a programming language."}
        }).encode("utf-8")

        mock_urlopen.return_value.__enter__.return_value = response

        result = chat("Explain Python")

        self.assertEqual(
            result,
            "Python is a programming language."
        )

    @patch("app.ollama_client.urllib.request.urlopen")
    def test_connection_error(self, mock_urlopen):
        mock_urlopen.side_effect = URLError("Connection refused")

        with self.assertRaisesRegex(RuntimeError, "Could not connect"):
            chat("Hello")

    @patch("app.ollama_client.urllib.request.urlopen")
    def test_request_timeout(self, mock_urlopen):
        mock_urlopen.side_effect = TimeoutError("Request timed out")

        with self.assertRaisesRegex(
            RuntimeError,
            "Ollama request timed out",
        ):
            chat("Hello")

    @patch("app.ollama_client.urllib.request.urlopen")
    def test_http_error(self, mock_urlopen):
        error = HTTPError(
            url="http://localhost:11434/api/chat",
            code=500,
            msg="Server Error",
            hdrs=None,
            fp=None,
        )
        mock_urlopen.side_effect = error

        with self.assertRaisesRegex(RuntimeError, "Ollama API error"):
            chat("Hello")

    @patch("app.ollama_client.urllib.request.urlopen")
    def test_invalid_json_response(self, mock_urlopen):
        response = MagicMock()
        response.read.return_value = b"invalid json"

        mock_urlopen.return_value.__enter__.return_value = response

        with self.assertRaisesRegex(RuntimeError, "invalid response"):
            chat("Hello")

    @patch("app.ollama_client.urllib.request.urlopen")
    def test_non_dictionary_response(self, mock_urlopen):
        response = MagicMock()
        response.read.return_value = json.dumps(
            ["unexpected"]
        ).encode("utf-8")

        mock_urlopen.return_value.__enter__.return_value = response

        with self.assertRaisesRegex(RuntimeError, "invalid response"):
            chat("Hello")

    @patch("app.ollama_client.urllib.request.urlopen")
    def test_missing_message_field(self, mock_urlopen):
        response = MagicMock()
        response.read.return_value = json.dumps({
            "model": "qwen2.5-coder:3b-instruct"
        }).encode("utf-8")

        mock_urlopen.return_value.__enter__.return_value = response

        with self.assertRaisesRegex(RuntimeError, "invalid response"):
            chat("Hello")

    @patch("app.ollama_client.urllib.request.urlopen")
    def test_non_string_message_content(self, mock_urlopen):
        response = MagicMock()
        response.read.return_value = json.dumps({
            "message": {"content": 123}
        }).encode("utf-8")

        mock_urlopen.return_value.__enter__.return_value = response

        with self.assertRaisesRegex(RuntimeError, "invalid response"):
            chat("Hello")

    @patch("app.ollama_client.urllib.request.urlopen")
    def test_request_configuration(self, mock_urlopen):
        response = MagicMock()
        response.read.return_value = json.dumps({
            "message": {"content": "Test response"}
        }).encode("utf-8")

        mock_urlopen.return_value.__enter__.return_value = response

        chat("Explain Python")

        request = mock_urlopen.call_args.args[0]
        timeout = mock_urlopen.call_args.kwargs["timeout"]
        payload = json.loads(request.data.decode("utf-8"))

        self.assertEqual(
            request.full_url,
            "http://localhost:11434/api/chat"
        )
        self.assertEqual(request.method, "POST")
        self.assertEqual(payload["model"], "qwen2.5-coder:3b-instruct")

        self.assertEqual(payload["messages"][0]["role"], "system")
        self.assertIn(
            "conversation history",
            payload["messages"][0]["content"].lower()
        )
        self.assertEqual(
            payload["messages"][1]["content"],
            "Explain Python"
        )

        self.assertFalse(payload["stream"])
        self.assertEqual(timeout, 120)

    @patch("app.ollama_client.urllib.request.urlopen")
    def test_conversation_history_is_sent(self, mock_urlopen):
        response = MagicMock()
        response.read.return_value = json.dumps({
            "message": {"content": "The answer is 42."}
        }).encode("utf-8")

        mock_urlopen.return_value.__enter__.return_value = response

        messages = [
            {"role": "user", "content": "What is the answer?"},
            {"role": "assistant", "content": "Let me think."},
            {"role": "user", "content": "Give me the final answer."},
        ]

        result = chat_messages(messages)

        request = mock_urlopen.call_args.args[0]
        payload = json.loads(request.data.decode("utf-8"))

        self.assertEqual(result, "The answer is 42.")
        self.assertEqual(payload["messages"][0]["role"], "system")
        self.assertIn(
            "conversation history",
            payload["messages"][0]["content"].lower()
        )
        self.assertEqual(payload["messages"][1:], messages)

    def test_empty_conversation_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "cannot be empty"):
            chat_messages([])


class TestOllamaHealthChecks(unittest.TestCase):

    @patch("app.ollama_client.urllib.request.urlopen")
    def test_ollama_connection_success(self, mock_urlopen):
        response = MagicMock()
        response.status = 200
        mock_urlopen.return_value.__enter__.return_value = response

        self.assertTrue(check_ollama_connection())

        request = mock_urlopen.call_args.args[0]
        self.assertEqual(
            request.full_url,
            "http://localhost:11434/api/tags"
        )
        self.assertEqual(request.method, "GET")
        self.assertEqual(mock_urlopen.call_args.kwargs["timeout"], 5)

    @patch("app.ollama_client.urllib.request.urlopen")
    def test_ollama_connection_failure(self, mock_urlopen):
        mock_urlopen.side_effect = URLError("Connection refused")

        self.assertFalse(check_ollama_connection())

    @patch("app.ollama_client.urllib.request.urlopen")
    def test_installed_model_is_available(self, mock_urlopen):
        response = MagicMock()
        response.read.return_value = json.dumps({
            "models": [
                {"name": "qwen2.5-coder:3b-instruct"}
            ]
        }).encode("utf-8")

        mock_urlopen.return_value.__enter__.return_value = response

        self.assertTrue(check_model_available())

    @patch("app.ollama_client.urllib.request.urlopen")
    def test_missing_model_is_not_available(self, mock_urlopen):
        response = MagicMock()
        response.read.return_value = json.dumps({
            "models": [
                {"name": "llama3:latest"}
            ]
        }).encode("utf-8")

        mock_urlopen.return_value.__enter__.return_value = response

        self.assertFalse(check_model_available())

    @patch("app.ollama_client.urllib.request.urlopen")
    def test_model_check_connection_failure(self, mock_urlopen):
        mock_urlopen.side_effect = URLError("Connection refused")

        self.assertFalse(check_model_available())

    @patch("app.ollama_client.urllib.request.urlopen")
    def test_model_check_invalid_json(self, mock_urlopen):
        response = MagicMock()
        response.read.return_value = b"invalid json"

        mock_urlopen.return_value.__enter__.return_value = response

        self.assertFalse(check_model_available())


if __name__ == "__main__":
    unittest.main()
