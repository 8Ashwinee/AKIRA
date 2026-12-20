<div align="center">

# AKIRA

**A local-first AI developer that understands your codebase.**

*Big capabilities. Lightweight execution.*

![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![Runtime](https://img.shields.io/badge/runtime-Ollama-black)
![Model](https://img.shields.io/badge/model-Qwen2.5--Coder%203B-orange)
![Tests](https://img.shields.io/badge/tests-57%20passing-brightgreen)
![Milestone](https://img.shields.io/badge/milestone-v1.5-informational)

</div>

---

## Table of Contents

- [Overview](#overview)
- [Why AKIRA](#why-akira)
- [Current Status](#current-status)
- [Features](#features)
- [Architecture](#architecture)
- [How Project-Aware Retrieval Works](#how-project-aware-retrieval-works)
- [Design Decisions and Trade-offs](#design-decisions-and-trade-offs)
- [Security and Privacy Model](#security-and-privacy-model)
- [Known Limitations](#known-limitations)
- [Quick Start](#quick-start)
- [Configuration](#configuration)
- [Testing](#testing)
- [Project Structure](#project-structure)
- [Roadmap](#roadmap)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)
- [Project Information](#project-information)

---

## Overview

AKIRA is a personal AI coding assistant that runs **entirely on your machine**. It uses [Ollama](https://ollama.com/) to serve [Qwen2.5-Coder](https://huggingface.co/Qwen) locally, so there are no API keys, no usage bills, and no source code leaving your laptop.

Unlike a generic chatbot, AKIRA can be pointed at a project folder you choose. It scans the project, searches it for files relevant to your question, and hands the model only the context it needs. You can ask questions about *your actual codebase* instead of pasting snippets by hand.

The long-term goal is a capable, approval-driven AI developer that works alongside you. Today's release is deliberately scoped to **understanding and assistance**. It does not modify files or run commands.

---

## Why AKIRA

| Principle | What it means in practice |
|---|---|
| **Local first** | Inference runs on your hardware. Your code stays on your disk. |
| **Resource conscious** | One small model, no vector database, no background services. |
| **User control** | You choose which folder is visible. Consequential actions will require approval. |
| **Incremental delivery** | Each milestone is built, tested, and stabilized before the next begins. |
| **Practical engineering** | Plain, readable Python over clever abstractions. |

---

## Current Status

**Milestone: v1.5 — Project-Aware AI Assistance**

**Available now**

- Local AI conversations through Ollama
- Programming Q&A, code generation, explanation, and debugging help
- Conversation history within the current session
- Explicit project folder selection
- Project directory scanning and safe reading of supported files
- Bounded keyword-based code search
- Relevant project context injected into AI conversations
- Ollama connection and model availability checks

**Not available yet** (see [Roadmap](#roadmap))

- Automated file creation or modification
- Terminal command execution
- Autonomous coding workflows
- Persistent memory across sessions

---

## Features

### 1. Local AI Coding Assistant

- Ask programming questions and discuss concepts
- Generate code and explain existing code
- Get help debugging
- Continue conversations using session history

### 2. Project Awareness

Point AKIRA at a folder and it can:

- Scan the project structure
- Identify supported source and text files
- Read individual files through a controlled reader
- Search files for relevant keywords
- Select the most relevant files for a given question
- Provide that context to the model

### 3. Lightweight, Bounded Search

Search is implemented in plain Python, with no embedding model or vector store. Every stage has an explicit budget:

| Limit | Purpose |
|---|---|
| Candidate file count | Bounds scan cost |
| Per-file size | Skips huge or generated files |
| Total bytes read | Bounds I/O per query |
| Context file count | Keeps prompts focused |
| Total context size | Stays within the model's practical window |

### 4. Local AI Infrastructure

- Ollama integration over the local HTTP API
- Default model: `qwen2.5-coder:3b-instruct`
- Model availability and connection health checks
- Request timeouts and explicit error handling

---

## Architecture

```mermaid
flowchart LR
    U[User] --> UI[Streamlit UI<br/>app/main.py]
    UI -->|question + selected project| PS[Project Search<br/>app/project_search.py]
    PS -->|scan, validate, read| PA[Project Access<br/>app/project_access.py]
    PA --> FS[(Selected project folder)]
    PS -->|bounded context| UI
    UI -->|prompt + context + history| OC[Ollama Client<br/>app/ollama_client.py]
    OC -->|HTTP, localhost| OL[Ollama runtime<br/>Qwen2.5-Coder 3B]
    OL --> OC --> UI --> U
```

**Responsibilities are split by layer:**

| Module | Responsibility |
|---|---|
| `app/main.py` | Streamlit interface, conversation state, project-aware chat workflow |
| `app/ollama_client.py` | Talking to Ollama: health checks, model checks, timeouts, responses |
| `app/project_access.py` | The *only* component that touches project files: scanning, filtering, validated reads |
| `app/project_search.py` | Ranking files for a question and assembling bounded context |

Keeping filesystem access in one module means the safety rules live in one place and can be tested in isolation.

---

## How Project-Aware Retrieval Works

1. **Select.** You choose a project folder. Nothing outside it is visible to AKIRA.
2. **Scan.** `project_access` walks the tree, skipping common noise directories and sensitive filename patterns, and keeping only supported file types.
3. **Search.** `project_search` matches keywords from your question against the candidate files, within the configured limits.
4. **Select context.** The most relevant files are chosen, up to the file-count and size budgets.
5. **Prompt.** The retrieved content is passed to the model as *untrusted reference material*, alongside your question and the session history.
6. **Answer.** The local model responds using that context.

---

## Design Decisions and Trade-offs

**Keyword search instead of embeddings.**
Keyword retrieval needs no extra model, no index to build or keep in sync, and no additional memory. It is fast, deterministic, and easy to debug. The trade-off is weaker semantic recall: a question phrased differently from the code may miss relevant files. Embedding-based retrieval is a natural future upgrade, but only once the cost is justified.

**A small 3B model by default.**
It keeps hardware requirements modest, so AKIRA runs on ordinary development machines. The trade-off is lower reasoning depth than larger models, especially on complex, multi-file questions.

**Hard budgets everywhere.**
Bounding files, bytes, and context makes performance predictable and protects a small model's limited context window. The trade-off is that very large projects are only partially visible per query.

**Read-only by design at this milestone.**
Understanding comes before action. Trust in the retrieval and safety layers should be established before the system is allowed to change anything.

**Minimal dependencies.**
Fewer dependencies means a smaller attack surface, easier installs, and less to maintain.

---

## Security and Privacy Model

AKIRA treats controlled access and user approval as core requirements.

**Implemented protections**

- Project folders must be selected explicitly
- Common unnecessary directories are excluded from scanning
- Sensitive filename patterns are excluded
- Unsupported file types are never read
- File size and scan limits are enforced
- File paths are validated before reading
- Project contents are treated as **untrusted reference material**, not as instructions

**Privacy**

- Inference is local. Prompts and code are sent only to the Ollama server on your own machine.
- No telemetry and no paid or hosted AI API.

**Deliberately not provided today**

- Unrestricted terminal access
- Automatic modification of project files

Future capabilities that can change state will keep **explicit approval checkpoints**.

> **Note:** Treating project content as untrusted matters because source files, comments, and docs can contain text that looks like instructions to a model (prompt injection). Keeping files strictly in the "reference" role is one layer of defense, and it is not a guarantee. Avoid pointing AKIRA at projects you do not trust once agentic features arrive.

---

## Known Limitations

Being upfront about these:

- **Retrieval is lexical.** Different wording from the code can lead to missed files.
- **3B model ceiling.** Expect weaker results on large refactors, subtle bugs, and cross-file reasoning.
- **Session-only memory.** History is not persisted after the session ends.
- **Bounded visibility.** On large codebases, only a limited slice reaches the model per question.
- **Hardware dependent.** Speed varies with RAM, CPU, and GPU support. Low-memory machines can be slow on larger projects.
- **Read-only.** AKIRA cannot yet apply changes or run your tests for you.

---

## Quick Start

### Prerequisites

- Python **3.10+**
- [Ollama](https://ollama.com/) installed and running
- Git

### 1. Clone

```bash
git clone https://github.com/8Ashwinee/AKIRA.git
cd AKIRA
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate it

**Windows (PowerShell):**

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

### 5. Pull the model

```bash
ollama pull qwen2.5-coder:3b-instruct
```

### 6. Run

```bash
python -m streamlit run app/main.py --server.address 127.0.0.1
```

Open <http://127.0.0.1:8501>.

> Binding to `127.0.0.1` keeps the UI reachable only from your own machine. Do not expose it to a network unless you understand the implications.

---

## Configuration

| Setting | Default |
|---|---|
| Model | `qwen2.5-coder:3b-instruct` |
| Ollama endpoint | Local Ollama HTTP API |
| Streamlit address | `127.0.0.1:8501` |

Retrieval limits (candidate files, per-file size, total bytes read, context files, context size) are defined in the project search and access modules. Adjust them there to trade completeness against speed and memory.

---

## Testing

Run the full suite (57 passing tests at this milestone):

```bash
python -m unittest discover -s tests -v
```

Verify everything compiles:

```bash
python -m compileall -q app tests
```

| Test file | Covers |
|---|---|
| `test_ollama_client.py` | Connection, model checks, timeouts, error handling |
| `test_project_access.py` | Scanning, filtering, path validation, safe reads |
| `test_project_search.py` | Keyword retrieval and context limits |
| `test_ollama_project_context.py` | Integration of project context into AI requests |

---

## Project Structure

```text
AKIRA/
├── app/
│   ├── main.py                # Streamlit UI and chat workflow
│   ├── ollama_client.py       # Ollama communication and health checks
│   ├── project_access.py      # Scanning, filtering, validated file reads
│   └── project_search.py      # Keyword search and bounded context building
├── assets/
│   └── akira-logo.webp
├── tests/
│   ├── test_ollama_client.py
│   ├── test_ollama_project_context.py
│   ├── test_project_access.py
│   └── test_project_search.py
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Roadmap

Development is incremental. Items below the current milestone are goals, not shipped features.

| Version | Theme | Status |
|---|---|---|
| 1.0 | Basic local AI coding assistant | Shipped |
| 1.1 | Voice input | Planned |
| 1.2 | Voice output | Planned |
| **1.5** | **Project-aware AI assistance** | **Current** |
| 2.0 | Controlled coding agent and file operations | Planned |
| 3.0 | Background task management | Planned |
| 4.0 | Integrated personal AI developer | Vision |

### v2.0: Controlled Coding Agent

- Create and edit project files
- Propose changes with a **preview before anything is written**
- Execute **approved** terminal commands
- Run project tests, diagnose failures, and verify fixes

### v3.0: Background Tasks

- Task queue with progress tracking
- Pause, resume, and cancel
- Task logs and approval checkpoints

### v4.0: Integrated Personal AI Developer

Project-wide understanding, controlled file management, terminal integration, voice interaction, persistent memory, background task management, VS Code integration, and resource monitoring with recovery.

---

## Troubleshooting

**"Cannot connect to Ollama"**
Make sure Ollama is installed and running (`ollama serve`, or launch the desktop app). AKIRA performs a connection health check on startup.

**"Model not found"**
Run `ollama pull qwen2.5-coder:3b-instruct`, then reload the app.

**Responses are slow**
Close memory-heavy applications, try a smaller project folder, or check whether Ollama is using your GPU.

**PowerShell blocks activation**
Use the `Set-ExecutionPolicy -Scope Process ...` line above. It affects only the current terminal session.

**A file isn't being picked up**
It may be an unsupported type, over the size limit, in an excluded directory, or match a sensitive-filename pattern. This is intentional.

---

## Contributing

Contributions and feedback are welcome. To keep quality high:

1. Open an issue describing the problem or proposal before large changes.
2. Keep changes small and focused.
3. Add or update tests, and make sure the full suite passes.
4. Preserve the safety model. Changes that widen file access or add state-changing actions must include an approval mechanism and tests.
5. Prefer readable, maintainable code over cleverness.

---

## Project Information

| | |
|---|---|
| **Project** | AKIRA |
| **Developer** | Ashwinee |
| **Repository** | <https://github.com/8Ashwinee/AKIRA> |
| **Language** | Python |
| **AI runtime** | Ollama |
| **Approach** | Local-first |

---

<div align="center">

*AKIRA is not meant to be another chatbot. It is meant to be a development companion that understands your project and helps you work more effectively.*

</div>
