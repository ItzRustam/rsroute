# RSRoute

> Self-hostable FastAPI gateway providing a **unified REST API** for multiple LLM providers, powered by LangChain.

[![GitHub Sponsor](https://img.shields.io/badge/Sponsor-GitHub-ea4aaa?style=for-the-badge&logo=github)](https://github.com/sponsors/ItzRustam)
[![Ko-fi](https://img.shields.io/badge/Support-Ko--fi-F16061?style=for-the-badge&logo=ko-fi)](https://ko-fi.com/itzrustam)
[![PyPI](https://img.shields.io/badge/PyPI-rsroute-blue?style=for-the-badge&logo=pypi)](https://pypi.org/project/rsroute/)

> [NOTE]
> This project is under active development. APIs may change between releases.

## WARNING
> RSRoute Error schema has been changed in this version. RSRoute Python SDK is not usable right now, And Guide also need updates, This warning will be removed when all these Issues will be fixed

---

## Why RSRoute?

Managing multiple LLM providers across projects is painful — different SDKs, different API key schemes, different error formats. RSRoute fixes that:

```
        Project A ──┐
        Project B ──┼──▶  RSRoute  ──▶  LLM Providers
        Project C ──┘
```

One server. One API. All providers.

---

## Features

- 🔑 **Centralized API key management** — store keys once on the server, not in every project
- 🔀 **Unified REST API** — identical request/response schema across all providers
- 🤖 **Agentic tool-use support** — bind tools and run full ReAct loops with any provider
- 🛡️ **Authentication layer** — optional `master_key` gating for the whole gateway
- 🔌 **Provider abstraction** — powered by LangChain under the hood

---

## Supported Providers

| Provider | Chat | Agent (Tool Use) | Class Names |
| :--- | :---: | :---: | :--- |
| **Google Gemini** | ✅ | ✅ | `ChatGemini`, `GeminiAgent` |
| **MistralAI** | ✅ | ✅ | `ChatMistral` / `ChatMistralAI` / `MistralAI`, `MistralAgent` |
| **Groq** | ✅ | ✅ | `ChatGroq`, `GroqAgent` |
| **OpenRouter** | ✅ | ✅ | `ChatOpenRouter` / `OpenRouter`, `OpenRouterAgent` |
| **OpenAI** | ✅ | ✅ | `ChatGPT` / `ChatOpenAI`, `GPTAgent` / `OpenAIAgent` |

---

## Installation

```bash
pip install rsroute
```

---

## Quick Start

### Chat Models

```python
from rsroute import ChatGPT, ChatGemini, ChatMistral, ChatGroq, ChatOpenRouter

# OpenAI — org ID is auto-loaded from .env if not passed
client = ChatGPT(
    master_key="RSRoute_your_key",
    model="gpt-6-luna",
    temperature=0.7,
    organization_id="org-xxxxxxxx",   # or leave None to auto-detect
)
response = client("Explain black holes in 3 sentences.")
print(response["content"])

# Gemini with extended thinking
client = ChatGemini(
    master_key="RSRoute_your_key",
    model="gemini-3.5-flash-lite",
    thinking_level="high",
    thinking_budget=1024,
)
response = client.invoke("What is the Riemann Hypothesis?")
print(response["content"])
```

### Agent Mode (Tool Use)

```python
from rsroute import GPTAgent, GeminiAgent
from langchain_core.tools import tool

@tool
def web_search(query: str) -> str:
    """Search the web for up-to-date information."""
    return f"[search result for: {query}]"

@tool
def calculator(expression: str) -> str:
    """Evaluate a math expression."""
    return str(eval(expression))

# OpenAI Agent — auto-loads org ID from .env
agent = GPTAgent(
    master_key="RSRoute_your_key",
    model="gpt-6-luna",
    tools=[web_search, calculator],
    max_tool_calls=5,
)
result = agent.invoke("What is 123 * 456?")
print(result["content"])
print("Tools used:", result.get("tools_used"))
```

---

## API Reference

### Common Parameters

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `master_key` | `str` | env lookup | RSRoute authentication key (prefix `RSRoute_`). Auto-loaded from `.env`. |
| `model` | `str` | provider default | Model name to use. |
| `temperature` | `float` | `0.7` | Sampling temperature (0.0 – 2.0). |
| `max_tokens` | `int` | `4096` | Max tokens to generate. |
| `max_retries` | `int` | `2` | Automated retry attempts on failure. |
| `timeout` | `int` | `30` / `60`¹ | Request timeout in seconds. |
| `end_point` | `str` | `None` | Custom base URL for proxies or private gateways. |
| `rsroute_url` | `str` | `http://0.0.0.0:8000` | Override the RSRoute server base URL. |
| `system_prompt` | `str` | `None` | System prompt prepended to every query. |

> ¹ Default timeout is `60s` for OpenAI chat and `120s` for all agent classes.

### OpenAI-specific Parameters

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `organization_id` | `str \| None` | auto-detect | OpenAI org ID. If `None`, loaded automatically from `.env` via `get_org_id()`. |
| `org_id` | `str \| None` | `None` | Alias for `organization_id`. |
| `use_response_api` | `bool` | `False` | Use OpenAI Responses API instead of Chat Completions. |

### OpenAI Organization ID Resolution

When `organization_id` and `org_id` are both `None`, the client calls `get_org_id()` which scans your `.env` for any of:

```
org_id  |  ORG_ID  |  organization_id  |  ORGANIZATION_ID  |  openai_org_id  |  OPENAI_ORG_ID
```

### Agent-specific Parameters

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `tools` | `List[StructuredTool]` | **required** | LangChain `StructuredTool` instances to bind. |
| `max_tool_calls` | `int` | `10` | Max ReAct loop iterations before raising `BufferError`. |

---

## Response Schema

All endpoints return a consistent JSON structure:

```json
{
  "content": "The model's response text",
  "query": [{"role": "user", "content": "..."}],
  "error": "No Error Found",
  "login": true,
  "auth": true,
  "usage_metadata": {
    "input_tokens": 42,
    "output_tokens": 18,
    "total_tokens": 60
  },
  "response_metadata": {
    "finish_reason": "stop",
    "model_name": "gpt-6-luna"
  },
  "initlized_parameters": {
    "model": "gpt-6-luna",
    "temperature": 0.7,
    "max_tokens": 4096
  }
}
```

Agent responses additionally include:

```json
{
  "tool_calls": [
    {"name": "web_search", "args": {"query": "..."}, "id": "call_abc", "type": "tool_call"}
  ],
  "tools_used": ["web_search"],
  "initlized_parameters": {
    "binded_tools": [{"name": "web_search", "description": "..."}]
  }
}
```

---

## Environment Variables

Create a `.env` file in your project root (or on the server):

```env
# RSRoute authentication
RSROUTE_MASTER_KEY=RSRoute_your_secret_here

# Provider API keys (server-side)
GOOGLE_API_KEY=...
MISTRAL_API_KEY=...
GROQ_API_KEY=...
OPENROUTER_API_KEY=...
OPENAI_API_KEY=...

# OpenAI organization ID (auto-detected by the client)
OPENAI_ORG_ID=org-xxxxxxxx
```

---

## Class Aliases

| Canonical Name | Aliases |
| :--- | :--- |
| `ChatMistral` | `ChatMistralAI`, `MistralAI` |
| `ChatOpenRouter` | `OpenRouter` |
| `ChatGPT` | `ChatOpenAI` |
| `GPTAgent` | `OpenAIAgent`, `ChatGPTAgent` |
| `OpenRouterAgent` | `ChatOpenRouterAgent` |

---

## Citation

```bibtex
@software{RSRoute,
  author = {Rustam Bhadouriya (ItzRustam)},
  year   = {2026},
  title  = {RSRoute: Unified API Routing for Large Language Model Providers},
  url    = {https://github.com/ItzRustam/RSRoute}
}
```

---

<p align="center">If this project helped you, please ⭐ the repo — it really helps!</p>
