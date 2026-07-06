import importlib.util
import os
from pathlib import Path

import streamlit as st
from crewai import LLM
from dotenv import load_dotenv

try:
    from crew import ResearchCrew
except ModuleNotFoundError:
    from financial_researcher.crew import ResearchCrew


load_dotenv()

APP_ROOT = Path(__file__).resolve().parent
REPORT_PATH = APP_ROOT / "output" / "report.md"
DEFAULT_OPENAI_BASE_URL = "https://api.openai.com/v1"
DEFAULT_OLLAMA_BASE_URL = "http://localhost:11434"

OPENAI_MODEL_OPTIONS = [
    "gpt-5.5",
    "gpt-5.4",
    "gpt-5.4-mini",
    "gpt-5.4-nano",
    "gpt-4o-mini",
    "gpt-4o",
]

OLLAMA_MODEL_OPTIONS = [
    "Qwen3:latest",
    "gemma4:e4b",
    "gemma4:cloud",
    "gemma4:31b-cloud",
    "qwen3.5:cloud",
    "qwen3.5:397b-cloud",
    "qwen3-coder:480b-cloud",
    "gpt-oss:20b-cloud",
    "gpt-oss:120b-cloud",
    "glm-5.2:cloud",
    "glm-5.1:cloud",
    "glm-5:cloud",
    "kimi-k2.7-code:cloud",
    "minimax-m2.7:cloud",
    "minimax-m2.5:cloud",
    "nemotron-3-ultra:cloud",
    "nemotron-3-super:cloud",
    "deepseek-v4-flash:cloud",
    "deepseek-v4-pro:cloud",
    "gemini-3-flash-preview:cloud",
]


def env_value(*names: str, default: str = "") -> str:
    for name in names:
        value = os.getenv(name)
        if value:
            return value
    return default


def env_temperature() -> float:
    raw_value = env_value("MODEL_TEMPERATURE", "TEMPERATURE", "LLM_TEMPERATURE")
    if not raw_value:
        return 0.1

    try:
        return float(raw_value)
    except ValueError:
        return 0.1


def unique_options(options: list[str]) -> list[str]:
    seen = set()
    values = []
    for option in options:
        if option and option not in seen:
            values.append(option)
            seen.add(option)
    return values


def preferred_index(options: list[str], preferred: str) -> int:
    return options.index(preferred) if preferred in options else 0


def ollama_llm_base_url(base_url: str) -> str:
    base = base_url.rstrip("/")
    if base.endswith("/api"):
        base = base[:-4].rstrip("/")
    if base.endswith("/v1"):
        base = base[:-3].rstrip("/")
    return base


def model_with_provider(provider: str, model: str) -> str:
    return model if "/" in model else f"{provider}/{model}"


def build_llm(provider: str, model: str, temperature: float, api_key: str = "", base_url: str = "") -> LLM:
    if provider == "OpenAI":
        return LLM(
            model=model_with_provider("openai", model),
            api_key=api_key,
            base_url=base_url or DEFAULT_OPENAI_BASE_URL,
            temperature=temperature,
        )

    ollama_base_url = ollama_llm_base_url(base_url or DEFAULT_OLLAMA_BASE_URL)
    ollama_model = model_with_provider("ollama_chat", model)

    if importlib.util.find_spec("litellm") is not None:
        return LLM(
            model=ollama_model,
            is_litellm=True,
            api_base=ollama_base_url,
            temperature=temperature,
        )

    return LLM(
        model=ollama_model,
        base_url=ollama_base_url,
        temperature=temperature,
    )


def run_crew(company: str, llm: LLM) -> str:
    REPORT_PATH.parent.mkdir(exist_ok=True)
    result = ResearchCrew(llm=llm).crew().kickoff(inputs={"company": company})
    return getattr(result, "raw", str(result))


st.set_page_config(page_title="Financial Researcher", layout="wide")
st.title("Financial Researcher")

with st.sidebar:
    st.header("Run Settings")
    provider = st.radio("LLM provider", ["Ollama", "OpenAI"], horizontal=True)
    temperature = st.number_input(
        "Temperature",
        min_value=0.0,
        max_value=2.0,
        value=env_temperature(),
        step=0.05,
    )
    serper_api_key = st.text_input(
        "Serper API key",
        value=env_value("SERPER_API_KEY"),
        type="password",
        help="Required by the Serper search tool used by the researcher agent.",
    )

    if provider == "Ollama":
        ollama_base_url = st.text_input(
            "Ollama base URL",
            value=env_value("OLLAMA_BASE_URL", "OLLAMA_HOST", default=DEFAULT_OLLAMA_BASE_URL),
        )
        preferred_ollama_model = env_value("OLLAMA_MODEL")
        ollama_options = unique_options([preferred_ollama_model] + OLLAMA_MODEL_OPTIONS + ["Custom model ID"])
        selected_ollama_option = st.selectbox(
            "Ollama model",
            ollama_options,
            index=preferred_index(ollama_options, preferred_ollama_model),
            help="Available Ollama local and cloud models for this app.",
        )
        if selected_ollama_option == "Custom model ID":
            selected_model = st.text_input("Model ID", value=preferred_ollama_model or "qwen3.5:397b-cloud")
        else:
            selected_model = selected_ollama_option
        openai_api_key = ""
        openai_base_url = ""
    else:
        openai_api_key = st.text_input(
            "OpenAI API key",
            value=env_value("OPENAI_API_KEY"),
            type="password",
        )
        openai_base_url = st.text_input(
            "OpenAI base URL",
            value=env_value("OPENAI_BASE_URL", default=DEFAULT_OPENAI_BASE_URL),
        )
        openai_options = unique_options([env_value("OPENAI_MODEL")] + OPENAI_MODEL_OPTIONS + ["Custom model ID"])
        selected_openai_option = st.selectbox("OpenAI model", openai_options)
        if selected_openai_option == "Custom model ID":
            selected_model = st.text_input("Model ID", value=env_value("OPENAI_MODEL", default="gpt-4o-mini"))
        else:
            selected_model = selected_openai_option
        ollama_base_url = ""

company = st.text_input("Company", value=env_value("COMPANY", default="Apple"))

missing = []
if not company.strip():
    missing.append("company")
if not serper_api_key.strip():
    missing.append("Serper API key")
if provider == "OpenAI" and not openai_api_key.strip():
    missing.append("OpenAI API key")
if not selected_model.strip():
    missing.append("model")

run_button = st.button("Run research", type="primary", disabled=bool(missing))

if missing:
    st.info("Fill in: " + ", ".join(missing))

if run_button:
    os.environ["SERPER_API_KEY"] = serper_api_key.strip()
    if provider == "OpenAI":
        os.environ["OPENAI_API_KEY"] = openai_api_key.strip()
        os.environ["OPENAI_BASE_URL"] = openai_base_url.strip() or DEFAULT_OPENAI_BASE_URL
    else:
        os.environ["OLLAMA_BASE_URL"] = ollama_base_url.strip() or DEFAULT_OLLAMA_BASE_URL

    llm = build_llm(
        provider=provider,
        model=selected_model.strip(),
        temperature=temperature,
        api_key=openai_api_key.strip(),
        base_url=(openai_base_url if provider == "OpenAI" else ollama_base_url).strip(),
    )

    with st.spinner("Running the research crew..."):
        try:
            st.session_state["report"] = run_crew(company.strip(), llm)
            st.session_state["report_path"] = str(REPORT_PATH)
        except Exception as exc:
            st.error(f"Research run failed: {exc}")
            st.stop()

if "report" in st.session_state:
    st.subheader("Final Report")
    st.markdown(st.session_state["report"])
    st.download_button(
        "Download report",
        data=st.session_state["report"],
        file_name=f"{company.strip().lower().replace(' ', '_')}_report.md",
        mime="text/markdown",
    )

    if REPORT_PATH.exists():
        st.caption(f"Saved to {REPORT_PATH}")
