
# AKIRA — Your Personal AI Developer

**Version:** 1.0  
**Status:** Active Development

AKIRA is a local-first personal AI coding assistant built with Python, Streamlit, and Ollama. It uses locally running language models to help with programming, code explanations, debugging, and development questions.

AKIRA is designed to operate without paid AI APIs or cloud-based inference.

## Features

- Local AI inference through Ollama.
- Qwen2.5-Coder 3B Instruct integration.
- Interactive Streamlit chat interface.
- Multi-turn conversation context.
- Context-aware follow-up responses.
- New conversation support.
- Dark red-and-black interface.
- Automated unit tests.
- No paid AI API required.

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python |
| AI Runtime | Ollama |
| AI Model | Qwen2.5-Coder 3B Instruct |
| Interface | Streamlit |
| Image Handling | Pillow |
| Testing | Python unittest |
| Version Control | Git |

## Project Structure

```text
AKIRA/
├── app/
│   ├── main.py
│   └── ollama_client.py
├── assets/
│   └── akira-logo.webp
├── tests/
│   └── test_ollama_client.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Requirements

- Windows, Linux, or macOS.
- Python 3.10 or newer.
- Ollama installed and running.
- Qwen2.5-Coder 3B Instruct model.
- Recommended: 8 GB RAM or more, depending on other running applications.

Actual performance depends on the operating system, available memory, and model configuration.

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/8Ashwinee/AKIRA.git
cd AKIRA
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Install and configure Ollama

Install Ollama from:

https://ollama.com/

Download the model:

```bash
ollama pull qwen2.5-coder:3b-instruct
```

Make sure Ollama is running locally.

### 5. Start AKIRA

```bash
python -m streamlit run app/main.py --server.address 127.0.0.1
```

Open the local address displayed in the terminal, normally:

http://127.0.0.1:8501

## Running Tests

Run the complete test suite:

```bash
python -m unittest discover -s tests -v
```

## Conversation Memory

AKIRA currently maintains conversation history within the active Streamlit session.

It can use earlier messages to answer follow-up questions.

**Current limitation:** Conversation history is not permanently stored. Restarting the application or losing the session can clear it.

Persistent conversation storage is planned for a future release.

## Development Roadmap

| Version | Planned Capabilities |
|---|---|
| 1.0 | Local AI chat, coding assistance, conversation context |
| 1.1 | Voice input |
| 1.2 | Voice output |
| 1.5 | Controlled workspace and file operations |
| 2.0 | Terminal and development environment integration |
| 3.0 | Background task management |
| 4.0 | Integrated personal AI developer |

## Development Principles

1. Local-first processing.
2. Zero-cost AI inference using local models.
3. Modular and maintainable architecture.
4. User approval before consequential operations.
5. Testing before feature expansion.
6. Resource-conscious development.
7. Privacy and controlled workspace access.

## Security Direction

AKIRA is intended to follow controlled development practices:

- No unrestricted shell access.
- No silent package installations.
- No automatic execution of generated code.
- User approval before modifying or deleting files.
- Workspace-scoped file access.
- Clear operation previews and error handling.

These controls will be implemented progressively as development capabilities expand.

## License

License and distribution terms are yet to be determined.

---

**Made by Ashwinee**
