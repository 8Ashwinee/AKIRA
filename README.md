# AKIRA

### Your Personal AI Developer

AKIRA is a local-first AI coding assistant designed to help developers understand code, explore projects, generate solutions and solve programming problems.

Built with Python, Streamlit and Ollama, AKIRA runs AI inference locally using Qwen2.5-Coder, without requiring paid AI APIs.

The long-term vision is to build a capable personal AI developer that can understand entire projects, assist with development workflows, manage files with permission and work alongside the developer.

**Big capabilities. Lightweight execution.**

---

## Current Status

**Current milestone: Version 1.5 — Project-Aware AI Assistance**

AKIRA currently supports:

- Local AI conversations through Ollama.
- Programming questions and coding assistance.
- Code generation and explanation.
- Conversation history within the current session.
- Explicit project folder selection.
- Project directory scanning.
- Safe reading of supported project files.
- Keyword-based project code search.
- Relevant project context in AI conversations.
- Ollama connection and model availability checks.

The current implementation is focused on project understanding and assistance. Automated file modification, terminal execution and autonomous coding workflows are planned for future milestones.

---

## Features

### 1. Local AI Coding Assistant

AKIRA uses a locally running language model to assist with everyday programming tasks.

- Ask programming questions.
- Generate code.
- Explain existing code.
- Get help debugging problems.
- Discuss programming concepts.
- Continue conversations using session history.

### 2. Project Awareness

AKIRA can work with a project folder explicitly selected by the user.

It can:

- Scan the project structure.
- Identify supported source-code and text files.
- Read individual files.
- Search project files for relevant keywords.
- Retrieve relevant source files for a question.
- Provide selected project context to the AI model.

This allows users to ask questions about their actual codebase rather than relying entirely on manually pasted code.

### 3. Lightweight Project Search

Project search is implemented in Python rather than requiring another AI model or an embedding database.

The current implementation uses bounded keyword-based retrieval with limits on:

- Number of candidate files.
- Individual file size.
- Total file content read.
- Number of context files.
- Total context size sent to the model.

This keeps project exploration relatively lightweight.

### 4. Local AI Infrastructure

- Ollama integration.
- Qwen2.5-Coder 3B Instruct as the default model.
- Local HTTP API communication.
- Model availability checks.
- Connection health checks.
- Request timeouts and error handling.

No paid AI API is required for the current implementation.

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application logic |
| Streamlit | User interface |
| Ollama | Local model runtime |
| Qwen2.5-Coder 3B | Default AI model |
| Pillow | Image handling |
| unittest | Automated testing |

The project intentionally avoids unnecessary dependencies and additional background services.

---

## Project Structure

```text
AKIRA/
│
├── app/
│   ├── main.py
│   ├── ollama_client.py
│   ├── project_access.py
│   └── project_search.py
│
├── assets/
│   └── akira-logo.webp
│
├── tests/
│   ├── test_ollama_client.py
│   ├── test_ollama_project_context.py
│   ├── test_project_access.py
│   └── test_project_search.py
│
├── .gitignore
├── requirements.txt
└── README.md
```

### Main Components

**`app/main.py`**

Contains the Streamlit application, interface, conversation handling and project-aware chat workflow.

**`app/ollama_client.py`**

Handles communication with Ollama, model availability checks, connection health checks and AI responses.

**`app/project_access.py`**

Handles project scanning, supported file identification and controlled file reading.

**`app/project_search.py`**

Searches project files and builds bounded context for AI conversations.

**`tests/`**

Contains automated tests for the AI client, project access, project search and project-context integration.

---

## Installation

### Prerequisites

Install the following:

- Python 3.10 or newer.
- [Ollama](https://ollama.com/).
- Git.

### 1. Clone the repository

```bash
git clone https://github.com/8Ashwinee/AKIRA.git
cd AKIRA
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment

**Windows PowerShell:**

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

**Linux / macOS:**

```bash
source .venv/bin/activate
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Download the AI model

Make sure Ollama is installed and running.

```bash
ollama pull qwen2.5-coder:3b-instruct
```

### 6. Start AKIRA

```bash
python -m streamlit run app/main.py --server.address 127.0.0.1
```

Open the local address displayed by Streamlit, normally:

```text
http://127.0.0.1:8501
```

AKIRA is now running locally.

---

## Running Tests

Run the complete test suite:

```bash
python -m unittest discover -s tests -v
```

Check Python compilation:

```bash
python -m compileall -q app tests
```

The current project milestone has **57 passing automated tests**.

---

## Safety and Privacy

AKIRA is being developed with controlled access and user approval as core principles.

Current project-access protections include:

- Project folders must be explicitly selected.
- Common unnecessary directories are excluded from scanning.
- Sensitive filename patterns are excluded.
- Unsupported files are not read.
- File size and scanning limits are enforced.
- File paths are validated before reading.
- Project contents are treated as untrusted reference material.

AKIRA does not currently provide unrestricted terminal access or automatic project-file modification.

Future development will preserve approval checkpoints for consequential operations.

---

## Roadmap

AKIRA is being developed incrementally.

| Version | Planned capabilities |
|---|---|
| 1.0 | Basic local AI coding assistant |
| 1.1 | Voice input |
| 1.2 | Voice output |
| 1.5 | Project-aware AI assistance |
| 2.0 | Controlled coding agent and file operations |
| 3.0 | Background task management |
| 4.0 | Integrated personal AI developer |

### Version 2.0 — Coding Agent

Planned capabilities:

- Create and edit project files.
- Propose code changes.
- Preview modifications.
- Execute approved terminal commands.
- Run project tests.
- Diagnose and help fix errors.
- Verify changes after modifications.

### Version 3.0 — Background Tasks

Planned capabilities:

- Task queue and progress tracking.
- Background development tasks.
- Pause, resume and cancel operations.
- Task logs and approval checkpoints.

### Version 4.0 — Integrated Personal AI Developer

The long-term vision includes:

- Conversational intelligence.
- Project-wide understanding.
- Coding and debugging assistance.
- Controlled file management.
- Terminal integration.
- Voice interaction.
- Persistent memory.
- Background task management.
- VS Code integration.
- Resource monitoring and recovery.

These are development goals, not currently implemented features.

---

## Design Philosophy

AKIRA follows a few core principles:

**Local First**

Keep AI inference and development workflows local wherever practical.

**Resource Conscious**

Build useful capabilities without unnecessary dependencies, excessive memory consumption or multiple model instances.

**User Control**

The developer remains in control of file changes, terminal commands and consequential operations.

**Incremental Development**

Build, test and improve each milestone before moving to the next.

**Practical Engineering**

Prefer understandable, maintainable code over unnecessary complexity.

---

## Hardware Considerations

AKIRA uses local model inference, so performance depends on available RAM, CPU, GPU support and background processes.

The default 3B model is intended to keep the resource requirements relatively modest, but actual performance varies by machine.

Lower-memory systems may experience slower responses, particularly when analyzing larger projects.

---

## Project Information

**Project:** AKIRA  
**Developer:** Ashwinee  
**Repository:** https://github.com/8Ashwinee/AKIRA  
**Primary Language:** Python  
**AI Runtime:** Ollama  
**Development Approach:** Local-first

---

*AKIRA is a continuously evolving personal AI developer project. The goal is not simply to build another chatbot, but to create a capable development companion that understands projects and helps developers work more effectively.*
