"""
Curated catalog of tested OpenVINO INT4 models with hardware fit estimations.
"""

CATALOG = [
    {
        "id": "OpenVINO/Phi-3.5-mini-instruct-int4-ov",
        "alias": "phi-3.5-mini",
        "name": "Phi-3.5 Mini Instruct",
        "params": "3.8B",
        "ctx": "128k",
        "use": "Resumen de webs, documentos largos y análisis",
        "ram": "~3.5 GB",
        "speed": "~24 tok/s",
        "fit": "[bold green]Perfecto[/bold green]"
    },
    {
        "id": "OpenVINO/Qwen2.5-7B-Instruct-int4-ov",
        "alias": "qwen2.5-7b",
        "name": "Qwen 2.5 7B Instruct",
        "params": "7.6B",
        "ctx": "32k",
        "use": "Redacción, máxima calidad en español y síntesis",
        "ram": "~5.8 GB",
        "speed": "~12 tok/s",
        "fit": "[bold green]Perfecto[/bold green]"
    },
    {
        "id": "OpenVINO/Qwen2.5-Coder-3B-Instruct-int4-ov",
        "alias": "qwen2.5-coder-3b",
        "name": "Qwen 2.5 Coder 3B Instruct",
        "params": "3.1B",
        "ctx": "32k",
        "use": "Código, desarrollo de software, pair programming",
        "ram": "~2.8 GB",
        "speed": "~28 tok/s",
        "fit": "[bold green]Perfecto[/bold green]"
    },
    {
        "id": "OpenVINO/Mistral-7B-Instruct-v0.3-int4-ov",
        "alias": "mistral-7b",
        "name": "Mistral 7B Instruct v0.3",
        "params": "7.2B",
        "ctx": "32k",
        "use": "Redacción creativa, estructuración de texto y chat",
        "ram": "~5.5 GB",
        "speed": "~12 tok/s",
        "fit": "[bold green]Perfecto[/bold green]"
    },
    {
        "id": "OpenVINO/Qwen2.5-1.5B-Instruct-int4-ov",
        "alias": "qwen2.5-1.5b",
        "name": "Qwen 2.5 1.5B Instruct",
        "params": "1.5B",
        "ctx": "32k",
        "use": "Ultrarrápido, bajo consumo de RAM, tareas simples",
        "ram": "~1.5 GB",
        "speed": "~45 tok/s",
        "fit": "[bold green]Perfecto[/bold green]"
    },
    {
        "id": "OpenVINO/Qwen2.5-Coder-7B-Instruct-int4-ov",
        "alias": "qwen2.5-coder-7b",
        "name": "Qwen 2.5 Coder 7B Instruct",
        "params": "7.6B",
        "ctx": "32k",
        "use": "Refactorización avanzada y programación compleja",
        "ram": "~5.8 GB",
        "speed": "~11 tok/s",
        "fit": "[bold green]Perfecto[/bold green]"
    }
]

def resolve_model_id(query: str, installed_models: list = None) -> str:
    """Resolves an alias or partial query to a full Hugging Face Repo ID."""
    q_lower = query.strip().lower()
    
    # 1. Search in curated catalog
    for item in CATALOG:
        if q_lower in [item["id"].lower(), item["alias"].lower()]:
            return item["id"]
            
    # 2. Search in local installed models
    if installed_models:
        for item in installed_models:
            if q_lower in [item["id"].lower(), item["alias"].lower()]:
                return item["id"]
                
    # 3. If no repo owner provided, default to OpenVINO official hub
    if "/" not in query:
        return f"OpenVINO/{query}"
        
    return query
