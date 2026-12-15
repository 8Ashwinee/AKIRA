"""Tests for AKIRA's Ollama client."""

import json
import unittest
from unittest.mock import MagicMock, patch
from urllib.error import HTTPError, URLError

from app.ollama_client import chat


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
        self.assertEqual(payload["messages"][0]["content"], "Explain Python")
        self.assertFalse(payload["stream"])
        self.assertEqual(timeout, 120)


if __name__ == "__main__":
    unittest.main()