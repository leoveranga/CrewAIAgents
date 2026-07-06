# Financial Researcher

Streamlit wrapper for a CrewAI financial research crew. The app keeps the agent and task definitions in the existing YAML files under `config/` and lets you choose the LLM provider at runtime.

## Setup

Create and activate a virtual environment, then install dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Create a `.env` file from the example:

```powershell
Copy-Item .env.example .env
```

Fill in the values you need:

```env
SERPER_API_KEY=your_serper_key
MODEL_TEMPERATURE=0.1

OPENAI_API_KEY=your_openai_key
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-4o-mini

OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=gemma4:e4b
```

`MODEL_TEMPERATURE` defaults to `0.1` when it is not set or cannot be parsed.

## Run The App

Start Streamlit from this directory:

```powershell
streamlit run streamlit_app.py
```

Open the local URL Streamlit prints, usually:

```text
http://localhost:8501
```

## Using Ollama

1. Start Ollama locally.
2. Pull a model that supports tool calling, for example:

```powershell
ollama pull gemma4:e4b
```

For Ollama cloud models, sign in first and pull the cloud model ID you want to use:

```powershell
ollama signin
ollama pull qwen3.5:397b-cloud
```

3. In the app sidebar, choose `Ollama`.
4. Confirm the Ollama base URL, usually `http://localhost:11434`.
5. Select one of the listed local or cloud Ollama models and run the research.

The selector includes local models plus Ollama cloud models such as `qwen3.5:397b-cloud`, `gpt-oss:20b-cloud`, `gpt-oss:120b-cloud`, `gemma4:31b-cloud`, `qwen3-coder:480b-cloud`, and `glm-5.2:cloud`. Choose `Custom model ID` for another Ollama model tag.

## Using OpenAI

1. In the app sidebar, choose `OpenAI`.
2. Enter an OpenAI API key or set `OPENAI_API_KEY` in `.env`.
3. Keep the default base URL unless you are using a compatible endpoint:

```text
https://api.openai.com/v1
```

4. Select a model or enter a custom model ID.

## Inputs And Output

The app asks for:

- Company name
- Serper API key for the researcher agent search tool
- LLM provider settings
- Temperature

When the crew finishes, the report is shown in the Streamlit UI and saved to:

```text
output/report.md
```

## CLI Entry Point

The original command-line entry point is still available:

```powershell
python main.py
```

That path uses the defaults already defined by the project and does not show the Streamlit controls.
