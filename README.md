# ⚡ OVM — OpenVINO Model Manager

<p align="center">
  <b>A fast, lightweight CLI and OpenAI-compatible server for local LLMs, optimized for Intel® GPUs (Iris Xe, Arc, Core Ultra) and CPUs using OpenVINO™ GenAI.</b>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-blue?logo=python" alt="Python Version">
  <img src="https://img.shields.io/badge/Intel-OpenVINO™%20GenAI-0071C5?logo=intel" alt="Intel OpenVINO">
  <img src="https://img.shields.io/badge/API-OpenAI%20Compatible-green" alt="OpenAI API Compatible">
  <img src="https://img.shields.io/badge/License-MIT-purple" alt="MIT License">
</p>

---

## 🌟 Highlights

- 🏎️ **Native Intel Hardware Acceleration:** Runs LLMs on Intel Iris Xe integrated graphics, Intel Arc dedicated GPUs, and optimized multi-threaded CPUs.
- 🔄 **Hot Model-Switching:** Switch active models on the fly via CLI or API without breaking client connections.
- 🌐 **OpenAI-Compatible API:** Drop-in replacement for `http://127.0.0.1:8000/v1` in **AnythingLLM**, **Open WebUI**, **Continue.dev (VS Code)**, **Chatbox**, **LangChain**, and the official OpenAI Python/Node SDK.
- 📦 **Curated Catalog with Hardware Fit:** Download pre-quantized INT4 models (Phi-3.5, Qwen 2.5, Mistral, Llama 3.2) with estimated RAM and token/s performance.
- 💬 **Live Streaming Terminal Chat:** Benchmark inference speed (tokens/second) in real-time right from your terminal.
- 📋 **Interactive TUI Menu:** Full interactive terminal interface with arrow/numeric menus.

---

## 🚀 Quick Start

### 1. Installation

Clone the repository and run the automated installer:

```bash
git clone https://github.com/xtoxico/openvino-model-manager.git
cd openvino-model-manager
./install.sh
```

*(The installer will configure a dedicated virtual environment, install dependencies, set up the `ovm` command in `~/.local/bin/`, and configure the background systemd service).*

---

## 💻 Usage

### 1. Interactive Menu (TUI)
Simply type:
```bash
ovm
```
This opens an interactive menu to search, download, switch models, benchmark, and chat.

```text
╭───────────── OVM - OpenVINO Model Manager ─────────────╮
│ Gestor de modelos locales acelerados por Intel Iris Xe │
╰────────────────────────────────────────────────────────╯
● Servidor ACTIVO: OpenVINO/Qwen2.5-Coder-3B-Instruct-int4-ov en GPU

Opciones:
  1. 📋 Listar modelos instalados
  2. 🔍 Buscar y explorar catálogo de modelos
  3. 📥 Descargar un nuevo modelo (Pull)
  4. 🔄 Cambiar modelo activo en el servidor (Use)
  5. 💬 Chat rápido en terminal con benchmarks
  6. 🚀 Iniciar / Reiniciar servidor
  7. 🛑 Detener servidor
  8. 🗑️  Eliminar modelo de la caché
  0. 🚪 Salir
```

---

### 2. Command Line Interface (CLI)

| Command | Description | Example |
| :--- | :--- | :--- |
| `ovm list` | List downloaded models, disk sizes & active status | `ovm list` |
| `ovm search [query]` | Show curated catalog (Hacking, Security, Coding, etc.) | `ovm search ciberseguridad` |
| `ovm pull <model>` | Download or auto-convert/quantize a model to OpenVINO INT4 | `ovm pull whiterabbitneo-7b` |
| `ovm convert <model>` | Convert any Hugging Face repo to OpenVINO INT4/INT8 | `ovm convert fdtn-ai/Foundation-Sec-8B-Instruct` |
| `ovm use <model>` | Switch active model in running server (hot-switch) | `ovm use foundation-sec-8b` |
| `ovm chat [model]` | Interactive terminal chat with tokens/sec metrics | `ovm chat whiterabbitneo-7b` |
| `ovm status` | Show server health, active model, and GPU device | `ovm status` |
| `ovm start / stop` | Manage background OpenVINO systemd service | `ovm start` |
| `ovm rm <model>` | Remove downloaded model weights to free disk | `ovm rm whiterabbitneo-7b` |

---

## 📚 Curated Model Catalog

### 🧠 Reasoning & DeepSeek R1 (Thinking / Chain of Thought)
| Alias | Base Model | Params | Context | Recommended Use | Estimated Speed |
| :--- | :--- | :---: | :---: | :--- | :---: |
| `deepseek-r1-7b` | `OpenVINO/DeepSeek-R1-Distill-Qwen-7B-int4-ov` | 7.6B | **32k** | Step-by-step reasoning, logic & math | ~12 tok/s |
| `deepseek-r1-1.5b` | `OpenVINO/DeepSeek-R1-Distill-Qwen-1.5B-int4-ov` | 1.5B | **32k** | Ultra-fast reasoning with tiny footprint | ~45 tok/s |
| `deepseek-r1-14b` | `OpenVINO/DeepSeek-R1-Distill-Qwen-14B-int4-ov` | 14.8B | **32k** | Maximum reasoning & problem-solving power | ~6.5 tok/s |
| `qwen2.5-math-7b` | `Qwen/Qwen2.5-Math-7B-Instruct` | 7.6B | **32k** | Advanced math, proofs & formal algorithms | ~12 tok/s |

### 🛡️ Cybersecurity & Hacking Models
| Alias | Base Model | Params | Context | Recommended Use | Estimated Speed |
| :--- | :--- | :---: | :---: | :--- | :---: |
| `whiterabbitneo-7b` | `WhiteRabbitNeo/WhiteRabbitNeo-2.5-Qwen-2.5-Coder-7B` | 7.6B | **32k** | Offensive hacking, exploit analysis & CTFs | ~12 tok/s |
| `foundation-sec-8b` | `fdtn-ai/Foundation-Sec-8B-Instruct` | 8.0B | **32k** | Defensive security, CVE/CWE, SOC & MITRE ATT&CK | ~11 tok/s |
| `foundation-sec-reasoning` | `fdtn-ai/Foundation-Sec-8B-Reasoning` | 8.0B | **32k** | Deep threat analysis with chain-of-thought | ~11 tok/s |
| `whiterabbitneo-llama3-8b` | `WhiteRabbitNeo/Llama-3.1-WhiteRabbitNeo-2-8B` | 8.0B | **32k** | Offensive & defensive security on Llama 3.1 | ~11 tok/s |
| `whiterabbitneo-13b` | `WhiteRabbitNeo/WhiteRabbitNeo-13B-v1` | 13.0B | **4k** | Classic 13B hacking & pentesting model | ~7 tok/s |
| `whiterabbitneo-7b-v1.5` | `WhiteRabbitNeo/WhiteRabbitNeo-7B-v1.5a` | 7.2B | **32k** | Security model fine-tuned on Mistral 7B | ~12 tok/s |

### 🔓 Agentic, Function Calling & Uncensored
| Alias | Base Model | Params | Context | Recommended Use | Estimated Speed |
| :--- | :--- | :---: | :---: | :--- | :---: |
| `hermes-3-8b` | `NousResearch/Hermes-3-Llama-3.1-8B` | 8.0B | **32k** | Autonomous agents, tool calling & roleplay | ~11 tok/s |
| `dolphin-2.9-8b` | `cognitivecomputations/dolphin-2.9.4-llama3.1-8b` | 8.0B | **32k** | Unfiltered research & raw model capabilities | ~11 tok/s |

### 💻 Coding & Software Engineering
| Alias | Base Model | Params | Context | Recommended Use | Estimated Speed |
| :--- | :--- | :---: | :---: | :--- | :---: |
| `qwen2.5-coder-7b` | `OpenVINO/Qwen2.5-Coder-7B-Instruct-int4-ov` | 7.6B | **32k** | Advanced software engineering & complex refactor | ~11 tok/s |
| `qwen2.5-coder-3b` | `OpenVINO/Qwen2.5-Coder-3B-Instruct-int4-ov` | 3.1B | **32k** | Coding & pair programming in VS Code | ~28 tok/s |
| `deepseek-coder-6.7b` | `deepseek-ai/deepseek-coder-6.7b-instruct` | 6.7B | **16k** | Classic coding, shell scripts & debugging | ~13 tok/s |

### ⚡ Ultra-Lightweight & Edge (1B - 3B)
| Alias | Base Model | Params | Context | Recommended Use | Estimated Speed |
| :--- | :--- | :---: | :---: | :--- | :---: |
| `smollm2-1.7b` | `HuggingFaceTB/SmolLM2-1.7B-Instruct` | 1.7B | **8k** | Ultra-compact HF model for background scripts | ~48 tok/s |
| `gemma-2-2b` | `OpenVINO/gemma-2b-it-int4-ov` | 2.6B | **8k** | High efficiency per parameter from Google | ~35 tok/s |
| `qwen2.5-1.5b` | `OpenVINO/Qwen2.5-1.5B-Instruct-int4-ov` | 1.5B | **32k** | Ultra-fast lightweight tasks | ~45 tok/s |

### 📝 General Purpose & Long Context
| Alias | Base Model | Params | Context | Recommended Use | Estimated Speed |
| :--- | :--- | :---: | :---: | :--- | :---: |
| `phi-3.5-mini` | `OpenVINO/Phi-3.5-mini-instruct-int4-ov` | 3.8B | **128k** | Web summarization & huge documents (128k) | ~24 tok/s |
| `qwen2.5-7b` | `OpenVINO/Qwen2.5-7B-Instruct-int4-ov` | 7.6B | **32k** | Spanish fluency, text synthesis & writing | ~12 tok/s |
| `mistral-7b` | `OpenVINO/Mistral-7B-Instruct-v0.3-int4-ov` | 7.2B | **32k** | Creative writing & general chat | ~12 tok/s |

---

## 🔌 Client Integrations

### AnythingLLM
1. Open **AnythingLLM** Settings -> **LLM Preference**.
2. Select **Generic OpenAI** (or **Custom OpenAI Compatible**).
3. Set **Base URL:** `http://127.0.0.1:8000/v1`
4. Set **API Key:** `openvino` *(or any dummy string)*.
5. Set **Chat Model:** `qwen2.5-coder-3b-openvino` *(or whichever model is active)*.

### VS Code (Continue Extension)
Add to your `~/.continue/config.json`:
```json
{
  "models": [
    {
      "title": "OpenVINO Local",
      "provider": "openai",
      "model": "qwen2.5-coder-3b-openvino",
      "apiBase": "http://127.0.0.1:8000/v1",
      "apiKey": "openvino"
    }
  ]
}
```

### Curl (Direct API Request)
```bash
curl http://127.0.0.1:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [
      {"role": "user", "content": "¿Qué es la computación cuántica?"}
    ],
    "temperature": 0.7
  }'
```

### Python SDK
```python
from openai import OpenAI

client = OpenAI(
    base_url="http://127.0.0.1:8000/v1",
    api_key="openvino"
)

response = client.chat.completions.create(
    model="default",
    messages=[{"role": "user", "content": "Resume este artículo..."}]
)

print(response.choices[0].message.content)
```

---

## 🏗️ Architecture

```mermaid
graph TD
    Client["Clients (AnythingLLM / VS Code / Terminal)"] -->|OpenAI API HTTP| Server["FastAPI Server (ovm.server)"]
    Server -->|Inference / Generation| Engine["OpenVINO™ GenAI Engine"]
    Engine -->|Hardware Acceleration| GPU["Intel® Iris Xe / Arc GPU / CPU"]
    CLI["OVM CLI (ovm.cli)"] -->|Hot Switch / Manage| Server
    CLI -->|Download INT4| HF["Hugging Face Hub"]
```

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.
