
"""AKIRA - Local AI Developer interface."""

from pathlib import Path

import streamlit as st
from PIL import Image

from app.ollama_client import (
    DEFAULT_MODEL,
    check_model_available,
    check_ollama_connection,
    chat_messages,
)
from app.project_access import (
    ProjectAccessError,
    read_project_file,
    scan_project,
)
from app.project_search import (
    build_project_context,
    search_project,
)


BASE_DIR = Path(__file__).resolve().parent.parent
LOGO_PATH = BASE_DIR / "assets" / "akira-logo.webp"

logo = Image.open(LOGO_PATH)

st.set_page_config(
    page_title="AKIRA | Personal AI Developer",
    page_icon=logo,
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_data(ttl=15)
def get_system_status():
    """Return the current Ollama and model availability."""

    ollama_online = check_ollama_connection()

    if not ollama_online:
        return False, False

    model_available = check_model_available(DEFAULT_MODEL)

    return True, model_available


ollama_online, model_available = get_system_status()
system_ready = ollama_online and model_available


# Initialize session state.
if "messages" not in st.session_state:
    st.session_state.messages = []

if "selected_project_path" not in st.session_state:
    st.session_state.selected_project_path = None

if "project_files" not in st.session_state:
    st.session_state.project_files = []

if "project_error" not in st.session_state:
    st.session_state.project_error = None

if "project_file_content" not in st.session_state:
    st.session_state.project_file_content = None

if "project_file_read_error" not in st.session_state:
    st.session_state.project_file_read_error = None

if "project_file_content_path" not in st.session_state:
    st.session_state.project_file_content_path = None


# Lightweight AKIRA-inspired styling.
st.markdown(
    """
    <style>
    :root {
        --akira-red: #e32636;
        --akira-dark-red: #a91522;
        --akira-black: #0b0b0d;
        --akira-panel: #141417;
        --akira-border: #29292e;
        --akira-white: #f2f2f2;
        --akira-muted: #92929b;
    }

    .stApp {
        background: var(--akira-black);
        color: var(--akira-white);
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    [data-testid="stSidebar"] {
        background: #101013;
        border-right: 1px solid var(--akira-border);
    }

    [data-testid="stSidebar"] > div:first-child {
        padding-top: 1.5rem;
    }

    .akira-brand {
        color: var(--akira-red);
        font-size: 38px;
        font-weight: 900;
        letter-spacing: 5px;
        margin: 0;
        line-height: 1.2;
    }

    .akira-tagline {
        color: var(--akira-muted);
        font-size: 11px;
        letter-spacing: 3px;
        margin-top: 5px;
    }

    .akira-kicker {
        color: var(--akira-red);
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 2px;
        text-transform: uppercase;
    }

    .akira-status {
        display: inline-block;
        border-radius: 20px;
        padding: 5px 12px;
        font-size: 11px;
        letter-spacing: 1px;
    }

    .akira-status-online {
        color: #7ee0a0;
        background: rgba(60, 180, 100, 0.10);
        border: 1px solid rgba(60, 180, 100, 0.35);
    }

    .akira-status-offline {
        color: #ff6b75;
        background: rgba(227, 38, 54, 0.10);
        border: 1px solid rgba(227, 38, 54, 0.35);
    }

    .akira-welcome {
        background: linear-gradient(135deg, #17171b, #101013);
        border: 1px solid var(--akira-border);
        border-left: 3px solid var(--akira-red);
        border-radius: 10px;
        padding: 22px;
        margin: 20px 0;
    }

    .akira-welcome h2 {
        color: var(--akira-white);
        margin: 0 0 8px 0;
        font-size: 23px;
    }

    .akira-welcome p {
        color: var(--akira-muted);
        margin: 0;
        font-size: 14px;
    }

    .stChatMessage {
        background: var(--akira-panel);
        border: 1px solid var(--akira-border);
        border-radius: 10px;
        padding: 12px;
        margin-bottom: 12px;
    }

    [data-testid="stChatInput"] {
        border: 1px solid #38383e;
        border-radius: 10px;
        background: #151518;
    }

    [data-testid="stChatInput"]:focus-within {
        border-color: var(--akira-red);
    }

    .stButton button {
        background: #a91522;
        color: white;
        border: 1px solid #c52230;
        border-radius: 7px;
        transition: background-color 0.15s ease;
    }

    .stButton button:hover {
        background: #d32132;
        color: white;
        border-color: #e32636;
    }

    [data-testid="stSidebar"] hr {
        border-color: var(--akira-border);
    }

    #MainMenu, footer {
        visibility: hidden;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# Sidebar
with st.sidebar:
    st.image(logo, width=145)

    st.markdown(
        '<p class="akira-brand">AKIRA</p>'
        '<p class="akira-tagline">PERSONAL AI DEVELOPER</p>',
        unsafe_allow_html=True,
    )

    st.divider()

    st.markdown(
        '<p class="akira-kicker">Workspace</p>',
        unsafe_allow_html=True,
    )

    if st.button("＋ New conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.divider()

    st.markdown(
        '<p class="akira-kicker">Project access</p>',
        unsafe_allow_html=True,
    )

    st.text_input(
        "Project folder path",
        placeholder=r"C:\Users\YourName\Documents\MyProject",
        key="project_path_input",
        help="Enter the full path of a project folder you want AKIRA to inspect.",
    )

    if st.button("Open project", use_container_width=True):
        project_path = st.session_state.project_path_input.strip()

        try:
            files = scan_project(project_path)
            resolved_path = str(Path(project_path).expanduser().resolve())

            st.session_state.selected_project_path = resolved_path
            st.session_state.project_files = files
            st.session_state.project_error = None
            st.session_state.project_file_content = None
            st.session_state.project_file_content_path = None
            st.session_state.project_file_read_error = None
            st.session_state.project_file_selection = (
                files[0]["path"] if files else ""
            )

        except (ProjectAccessError, OSError) as error:
            st.session_state.project_error = str(error)
            st.session_state.selected_project_path = None
            st.session_state.project_files = []
            st.session_state.project_file_content = None
            st.session_state.project_file_content_path = None

    if st.session_state.project_error:
        st.error(st.session_state.project_error)

    if st.session_state.selected_project_path:
        st.success("Project opened")
        st.caption(
            f"{len(st.session_state.project_files)} supported files found"
        )
        st.caption(st.session_state.selected_project_path)

    st.divider()

    st.markdown(
        '<p class="akira-kicker">AI Engine</p>',
        unsafe_allow_html=True,
    )

    st.markdown("**Qwen2.5-Coder 3B**")
    st.caption("Powered by Ollama")

    if not ollama_online:
        st.error("Ollama is offline")
    elif not model_available:
        st.warning("Required model is not installed")
    else:
        st.success("AI engine ready")

    st.divider()

    st.markdown(
        """
        <p style="
            text-align: center;
            color: #92929b;
            font-size: 11px;
            letter-spacing: 1px;
            margin-top: 12px;
        ">Made by <span style="color: #e32636;">Ashwinee</span></p>
        """,
        unsafe_allow_html=True,
    )


# Main header
header_left, header_right = st.columns([5, 1])

with header_left:
    st.markdown(
        '<p class="akira-brand">AKIRA</p>'
        '<p class="akira-tagline">YOUR PERSONAL AI DEVELOPER</p>',
        unsafe_allow_html=True,
    )

with header_right:
    if system_ready:
        status_class = "akira-status-online"
        status_text = "● LOCAL"
    else:
        status_class = "akira-status-offline"
        status_text = "● OFFLINE"

    st.markdown(
        f'<p style="text-align:right; margin-top:15px;">'
        f'<span class="akira-status {status_class}">'
        f'{status_text}</span></p>',
        unsafe_allow_html=True,
    )

st.divider()


# Show actual system status.
if not ollama_online:
    st.error(
        "AKIRA cannot connect to Ollama. "
        "Please start Ollama and try again."
    )
elif not model_available:
    st.warning(
        f"Required model '{DEFAULT_MODEL}' is not installed. "
        f"Install it using: ollama pull {DEFAULT_MODEL}"
    )


# Project explorer
if st.session_state.selected_project_path:
    st.markdown(
        '<p class="akira-kicker">Project Explorer</p>',
        unsafe_allow_html=True,
    )

    st.subheader(
        Path(st.session_state.selected_project_path).name
    )

    project_files = st.session_state.project_files

    if not project_files:
        st.info("No supported text files were found in this project.")
    else:
        file_paths = [item["path"] for item in project_files]

        selected_file = st.selectbox(
            "Select a project file",
            options=file_paths,
            key="project_file_selection",
        )

        if st.button("Read selected file"):
            try:
                content = read_project_file(
                    st.session_state.selected_project_path,
                    selected_file,
                )

                st.session_state.project_file_content = content
                st.session_state.project_file_content_path = selected_file
                st.session_state.project_file_read_error = None

            except ProjectAccessError as error:
                st.session_state.project_file_content = None
                st.session_state.project_file_read_error = str(error)

        if st.session_state.project_file_read_error:
            st.error(st.session_state.project_file_read_error)

        if st.session_state.project_file_content is not None:
            st.markdown(
                f"**Currently reading:** "
                f"`{st.session_state.project_file_content_path}`"
            )

            st.code(
                st.session_state.project_file_content,
                language="text",
                line_numbers=True,
            )

    st.divider()


# Welcome area
if not st.session_state.messages:
    welcome_status = "SYSTEM READY" if system_ready else "SYSTEM UNAVAILABLE"

    st.markdown(
        f"""
        <div class="akira-welcome">
            <p class="akira-kicker">{welcome_status}</p>
            <h2>What are we building today?</h2>
            <p>
                Generate code, debug problems, explore ideas,
                or learn something new.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


# Display conversation history.
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        project_sources = message.get("project_sources", [])

        if project_sources:
            st.caption(
                "Project files used: " + ", ".join(project_sources)
            )


# Process new messages only when the AI engine is ready.
if prompt := st.chat_input(
    "Message AKIRA...",
    disabled=not system_ready,
):
    user_message = {"role": "user", "content": prompt}

    st.session_state.messages.append(user_message)

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("AKIRA is processing..."):
            project_context = None
            project_sources = []
            search_warning = None

            # Search the selected project for relevant source files.
            if st.session_state.selected_project_path:
                try:
                    recent_user_messages = [
                        message["content"]
                        for message in st.session_state.messages
                        if message["role"] == "user"
                    ][-3:]

                    search_query = " ".join(recent_user_messages)[-1000:]

                    search_results = search_project(
                        st.session_state.selected_project_path,
                        search_query,
                    )

                    project_context = build_project_context(
                        search_results
                    )

                    project_sources = [
                        str(result["path"])
                        for result in search_results
                    ]

                except (ProjectAccessError, OSError, ValueError) as error:
                    search_warning = str(error)

            # Send only role and content to Ollama.
            # UI metadata such as project_sources stays local.
            conversation_messages = [
                {
                    "role": message["role"],
                    "content": message["content"],
                }
                for message in st.session_state.messages
            ]

            try:
                response = chat_messages(
                    conversation_messages,
                    project_context=project_context,
                )

                if not response.strip():
                    st.error(
                        "AKIRA received an empty response. "
                        "Please try again."
                    )
                else:
                    st.markdown(response)

                    if project_sources:
                        st.caption(
                            "Project files used: "
                            + ", ".join(project_sources)
                        )
                    elif st.session_state.selected_project_path:
                        st.caption(
                            "No matching project files were found. "
                            "AKIRA answered without project source context."
                        )

                    if search_warning:
                        st.warning(
                            "Project search could not be completed. "
                            "AKIRA answered without project context. "
                            f"Details: {search_warning}"
                        )

                    st.session_state.messages.append(
                        {
                            "role": "assistant",
                            "content": response,
                            "project_sources": project_sources,
                        }
                    )

            except RuntimeError as error:
                st.error(f"AKIRA encountered an error: {error}")

            except ValueError as error:
                st.error(f"Invalid request: {error}")
