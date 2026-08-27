"""
Curated catalog of tested OpenVINO INT4 models with hardware fit estimations.
"""

CATALOG = [
    # ==========================================
    # 🧠 RAZONAMIENTO & DEEPSEEK R1 (CoT / Thought)
    # ==========================================
    {
        "id": "OpenVINO/DeepSeek-R1-Distill-Qwen-7B-int4-ov",
        "alias": "deepseek-r1-7b",
        "aliases": ["r1-7b", "deepseek-r1", "deepseek-7b"],
        "name": "DeepSeek R1 Distill Qwen 7B",
        "category": "Razonamiento",
        "params": "7.6B",
        "ctx": "32k",
        "use": "Razonamiento paso a paso (CoT), resolución de problemas y lógica avanzada",
        "ram": "~5.8 GB",
        "speed": "~12 tok/s",
        "fit": "[bold green]Perfecto (INT4)[/bold green]"
    },
    {
        "id": "OpenVINO/DeepSeek-R1-Distill-Qwen-1.5B-int4-ov",
        "alias": "deepseek-r1-1.5b",
        "aliases": ["r1-1.5b", "deepseek-1.5b"],
        "name": "DeepSeek R1 Distill Qwen 1.5B",
        "category": "Razonamiento",
        "params": "1.5B",
        "ctx": "32k",
        "use": "Razonamiento ultrarrápido y bajo consumo de memoria",
        "ram": "~1.6 GB",
        "speed": "~45 tok/s",
        "fit": "[bold green]Perfecto (INT4)[/bold green]"
    },
    {
        "id": "OpenVINO/DeepSeek-R1-Distill-Qwen-14B-int4-ov",
        "alias": "deepseek-r1-14b",
        "aliases": ["r1-14b", "deepseek-14b"],
        "name": "DeepSeek R1 Distill Qwen 14B",
        "category": "Razonamiento",
        "params": "14.8B",
        "ctx": "32k",
        "use": "Máxima capacidad de razonamiento matemático, código y deducción",
        "ram": "~9.5 GB",
        "speed": "~6.5 tok/s",
        "fit": "[bold yellow]Ajustado (INT4)[/bold yellow]"
    },
    {
        "id": "Qwen/Qwen2.5-Math-7B-Instruct",
        "alias": "qwen2.5-math-7b",
        "aliases": ["qwen-math-7b", "math-7b"],
        "name": "Qwen 2.5 Math 7B Instruct",
        "category": "Razonamiento",
        "params": "7.6B",
        "ctx": "32k",
        "use": "Especialista en matemáticas, cálculo, algoritmos y demostraciones",
        "ram": "~5.8 GB",
        "speed": "~12 tok/s",
        "fit": "[bold green]Perfecto (INT4)[/bold green]"
    },

    # ==========================================
    # 🛡️ CIBERSEGURIDAD, HACKING & SOC
    # ==========================================
    {
        "id": "WhiteRabbitNeo/WhiteRabbitNeo-2.5-Qwen-2.5-Coder-7B",
        "alias": "whiterabbitneo-7b",
        "aliases": ["whiterabbitneo-2.5-7b", "whiterabbitneo"],
        "name": "WhiteRabbitNeo 2.5 Coder 7B",
        "category": "Ciberseguridad",
        "params": "7.6B",
        "ctx": "32k",
        "use": "Hacking ofensivo, análisis de exploits, scripting y CTFs (Qwen 2.5 Coder)",
        "ram": "~5.8 GB",
        "speed": "~12 tok/s",
        "fit": "[bold green]Perfecto (INT4)[/bold green]"
    },
    {
        "id": "fdtn-ai/Foundation-Sec-8B-Instruct",
        "alias": "foundation-sec-8b",
        "aliases": ["foundation-sec", "foundation-sec-8b-instruct"],
        "name": "Foundation-Sec 8B Instruct",
        "category": "Ciberseguridad",
        "params": "8.0B",
        "ctx": "32k",
        "use": "Seguridad defensiva, análisis de CVEs/CWEs, SOC, auditoría y MITRE ATT&CK",
        "ram": "~6.0 GB",
        "speed": "~11 tok/s",
        "fit": "[bold green]Perfecto (INT4)[/bold green]"
    },
    {
        "id": "fdtn-ai/Foundation-Sec-8B-Reasoning",
        "alias": "foundation-sec-reasoning",
        "aliases": ["foundation-sec-r1", "foundation-reasoning"],
        "name": "Foundation-Sec 8B Reasoning",
        "category": "Ciberseguridad",
        "params": "8.0B",
        "ctx": "32k",
        "use": "Ciberseguridad con cadena de pensamiento profunda y análisis de amenazas",
        "ram": "~6.0 GB",
        "speed": "~11 tok/s",
        "fit": "[bold green]Perfecto (INT4)[/bold green]"
    },
    {
        "id": "WhiteRabbitNeo/Llama-3.1-WhiteRabbitNeo-2-8B",
        "alias": "whiterabbitneo-llama3-8b",
        "aliases": ["whiterabbitneo-8b"],
        "name": "Llama 3.1 WhiteRabbitNeo 8B",
        "category": "Ciberseguridad",
        "params": "8.0B",
        "ctx": "32k",
        "use": "Hacking ofensivo/defensivo y auditorías basado en Llama 3.1",
        "ram": "~6.0 GB",
        "speed": "~11 tok/s",
        "fit": "[bold green]Perfecto (INT4)[/bold green]"
    },
    {
        "id": "WhiteRabbitNeo/WhiteRabbitNeo-13B-v1",
        "alias": "whiterabbitneo-13b",
        "aliases": ["whiterabbitneo-13b-v1"],
        "name": "WhiteRabbitNeo 13B v1",
        "category": "Ciberseguridad",
        "params": "13.0B",
        "ctx": "4k",
        "use": "Modelo clásico de hacking y pentesting (mayor consumo RAM)",
        "ram": "~8.5 GB",
        "speed": "~7 tok/s",
        "fit": "[bold yellow]Ajustado (INT4)[/bold yellow]"
    },
    {
        "id": "WhiteRabbitNeo/WhiteRabbitNeo-7B-v1.5a",
        "alias": "whiterabbitneo-7b-v1.5",
        "aliases": ["whiterabbitneo-mistral-7b"],
        "name": "WhiteRabbitNeo 7B v1.5a",
        "category": "Ciberseguridad",
        "params": "7.2B",
        "ctx": "32k",
        "use": "Modelo de seguridad basado en Mistral 7B",
        "ram": "~5.5 GB",
        "speed": "~12 tok/s",
        "fit": "[bold green]Perfecto (INT4)[/bold green]"
    },

    # ==========================================
    # 🔓 AGENTES, TOOL CALLING & UNCENSORED
    # ==========================================
    {
        "id": "NousResearch/Hermes-3-Llama-3.1-8B",
        "alias": "hermes-3-8b",
        "aliases": ["hermes-8b", "hermes3"],
        "name": "Hermes 3 Llama 3.1 8B",
        "category": "Agentes",
        "params": "8.0B",
        "ctx": "32k",
        "use": "Llamadas a funciones (Tool Calling), agentes autónomos y sin censura",
        "ram": "~6.0 GB",
        "speed": "~11 tok/s",
        "fit": "[bold green]Perfecto (INT4)[/bold green]"
    },
    {
        "id": "cognitivecomputations/dolphin-2.9.4-llama3.1-8b",
        "alias": "dolphin-2.9-8b",
        "aliases": ["dolphin-8b", "dolphin"],
        "name": "Dolphin 2.9.4 Llama 3.1 8B",
        "category": "Agentes",
        "params": "8.0B",
        "ctx": "32k",
        "use": "Modelo totalmente desalineado / sin censura para investigación y análisis",
        "ram": "~6.0 GB",
        "speed": "~11 tok/s",
        "fit": "[bold green]Perfecto (INT4)[/bold green]"
    },

    # ==========================================
    # 💻 CÓDIGO & INGENIERÍA DE SOFTWARE
    # ==========================================
    {
        "id": "OpenVINO/Qwen2.5-Coder-7B-Instruct-int4-ov",
        "alias": "qwen2.5-coder-7b",
        "aliases": ["coder-7b", "qwen-coder-7b"],
        "name": "Qwen 2.5 Coder 7B Instruct",
        "category": "Código",
        "params": "7.6B",
        "ctx": "32k",
        "use": "Refactorización avanzada, programación completa y pair programming top",
        "ram": "~5.8 GB",
        "speed": "~11 tok/s",
        "fit": "[bold green]Perfecto[/bold green]"
    },
    {
        "id": "OpenVINO/Qwen2.5-Coder-3B-Instruct-int4-ov",
        "alias": "qwen2.5-coder-3b",
        "aliases": ["coder-3b", "qwen-coder-3b"],
        "name": "Qwen 2.5 Coder 3B Instruct",
        "category": "Código",
        "params": "3.1B",
        "ctx": "32k",
        "use": "Código rápido, desarrollo en VS Code / Continue.dev con gran agilidad",
        "ram": "~2.8 GB",
        "speed": "~28 tok/s",
        "fit": "[bold green]Perfecto[/bold green]"
    },
    {
        "id": "deepseek-ai/deepseek-coder-6.7b-instruct",
        "alias": "deepseek-coder-6.7b",
        "aliases": ["deepseek-coder"],
        "name": "DeepSeek Coder 6.7B Instruct",
        "category": "Código",
        "params": "6.7B",
        "ctx": "16k",
        "use": "Especialista clásico en código, scripts y depuración de errores",
        "ram": "~5.2 GB",
        "speed": "~13 tok/s",
        "fit": "[bold green]Perfecto (INT4)[/bold green]"
    },

    # ==========================================
    # ⚡ MODELOS ULTRALIGEROS (1B - 3B)
    # ==========================================
    {
        "id": "HuggingFaceTB/SmolLM2-1.7B-Instruct",
        "alias": "smollm2-1.7b",
        "aliases": ["smollm", "smollm2"],
        "name": "SmolLM2 1.7B Instruct",
        "category": "Ultraligero",
        "params": "1.7B",
        "ctx": "8k",
        "use": "Ultracompacto de Hugging Face, ideal para pipelines ligeros en segundo plano",
        "ram": "~1.6 GB",
        "speed": "~48 tok/s",
        "fit": "[bold green]Perfecto (INT4)[/bold green]"
    },
    {
        "id": "OpenVINO/gemma-2b-it-int4-ov",
        "alias": "gemma-2-2b",
        "aliases": ["gemma-2b", "gemma2"],
        "name": "Google Gemma 2 2B Instruct",
        "category": "Ultraligero",
        "params": "2.6B",
        "ctx": "8k",
        "use": "Gran calidad por parámetro de Google, respuestas directas y concisas",
        "ram": "~2.2 GB",
        "speed": "~35 tok/s",
        "fit": "[bold green]Perfecto[/bold green]"
    },
    {
        "id": "OpenVINO/Qwen2.5-1.5B-Instruct-int4-ov",
        "alias": "qwen2.5-1.5b",
        "aliases": ["qwen1.5b"],
        "name": "Qwen 2.5 1.5B Instruct",
        "category": "Ultraligero",
        "params": "1.5B",
        "ctx": "32k",
        "use": "Ultrarrápido, bajísimo consumo de recursos y buena fluidez",
        "ram": "~1.5 GB",
        "speed": "~45 tok/s",
        "fit": "[bold green]Perfecto[/bold green]"
    },

    # ==========================================
    # 📝 PROPÓSITO GENERAL & ANÁLISIS LARGO
    # ==========================================
    {
        "id": "OpenVINO/Phi-3.5-mini-instruct-int4-ov",
        "alias": "phi-3.5-mini",
        "aliases": ["phi3.5", "phi-3.5"],
        "name": "Phi-3.5 Mini Instruct",
        "category": "General",
        "params": "3.8B",
        "ctx": "128k",
        "use": "Resumen de páginas web, libros y documentos extremadamente largos (128k)",
        "ram": "~3.5 GB",
        "speed": "~24 tok/s",
        "fit": "[bold green]Perfecto[/bold green]"
    },
    {
        "id": "OpenVINO/Qwen2.5-7B-Instruct-int4-ov",
        "alias": "qwen2.5-7b",
        "aliases": ["qwen7b"],
        "name": "Qwen 2.5 7B Instruct",
        "category": "General",
        "params": "7.6B",
        "ctx": "32k",
        "use": "Máxima calidad en español, redacción compleja, resúmenes y razonamiento",
        "ram": "~5.8 GB",
        "speed": "~12 tok/s",
        "fit": "[bold green]Perfecto[/bold green]"
    },
    {
        "id": "OpenVINO/Mistral-7B-Instruct-v0.3-int4-ov",
        "alias": "mistral-7b",
        "aliases": ["mistral"],
        "name": "Mistral 7B Instruct v0.3",
        "category": "General",
        "params": "7.2B",
        "ctx": "32k",
        "use": "Redacción creativa, estructuración de información y chat general",
        "ram": "~5.5 GB",
        "speed": "~12 tok/s",
        "fit": "[bold green]Perfecto[/bold green]"
    }
]

def resolve_model_id(query: str, installed_models: list = None) -> str:
    """Resolves an alias or partial query to a full Hugging Face Repo ID."""
    q_lower = query.strip().lower()
    
    # 1. Search in curated catalog
    for item in CATALOG:
        all_aliases = [item["alias"].lower(), item["id"].lower()] + [a.lower() for a in item.get("aliases", [])]
        if q_lower in all_aliases:
            return item["id"]
            
    # 2. Search in local installed models
    if installed_models:
        for item in installed_models:
            if q_lower in [item["id"].lower(), item["alias"].lower()]:
                return item["id"]
                
    # 3. Partial match in catalog
    for item in CATALOG:
        if q_lower in item["alias"].lower() or q_lower in item["id"].lower():
            return item["id"]

    # 4. If no repo owner provided, default to OpenVINO official hub
    if "/" not in query:
        return f"OpenVINO/{query}"
        
    return query
