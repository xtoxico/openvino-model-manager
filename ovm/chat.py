"""
Interactive terminal chat with OpenVINO streaming and benchmark metrics.
"""

import os
import sys
import time
from typing import Optional

from rich.console import Console
from rich.prompt import Prompt

import openvino_genai as ov_genai
from .catalog import resolve_model_id
from .manager import download_model, get_installed_models, get_server_status

console = Console()

def run_chat(model_query: Optional[str] = None):
    installed = get_installed_models()
    
    if model_query:
        model_id = resolve_model_id(model_query, installed)
    else:
        server = get_server_status()
        if server and server.get("model_id"):
            model_id = server.get("model_id")
        elif installed:
            model_id = installed[0]["id"]
        else:
            model_id = "OpenVINO/Qwen2.5-Coder-3B-Instruct-int4-ov"

    console.print(f"\n[bold cyan]Iniciando Chat OpenVINO con:[/bold cyan] [bold white]{model_id}[/bold white]")
    console.print("[dim]Cargando pipeline en la GPU Intel Iris Xe... Escribe 'salir' o 'exit' para terminar.[/dim]\n")

    try:
        model_path = download_model(model_id)
        pipe = ov_genai.LLMPipeline(model_path, "GPU")
        tokenizer = ov_genai.Tokenizer(model_path)
    except Exception as e:
        console.print(f"[bold red]Error cargando el modelo {model_id}:[/bold red] {e}")
        return

    history = []
    alias = os.path.basename(model_id).replace("-int4-ov", "").replace("-ov", "")

    while True:
        try:
            user_input = Prompt.ask("[bold green]Tú[/bold green]")
            if not user_input.strip():
                continue
            if user_input.strip().lower() in ["salir", "exit", "quit", "q"]:
                break

            history.append({"role": "user", "content": user_input})
            
            try:
                formatted = tokenizer.apply_chat_template(history, add_generation_prompt=True)
            except Exception:
                formatted = ""
                for m in history:
                    formatted += f"<|im_start|>{m['role']}\n{m['content']}<|im_end|>\n"
                formatted += "<|im_start|>assistant\n"

            console.print(f"[bold cyan]{alias}[/bold cyan]: ", end="")
            token_count = 0
            t_first = 0
            t_start = time.perf_counter()
            response_text = ""

            def streamer(token_str):
                nonlocal token_count, t_first, response_text
                if token_count == 0:
                    t_first = time.perf_counter()
                token_count += 1
                response_text += token_str
                sys.stdout.write(token_str)
                sys.stdout.flush()
                return False

            config = ov_genai.GenerationConfig()
            config.max_new_tokens = 1024
            config.temperature = 0.7

            pipe.generate(formatted, config=config, streamer=streamer)
            t_end = time.perf_counter()
            console.print()

            history.append({"role": "assistant", "content": response_text})

            # Calculate and display inference speed metrics
            if token_count > 1 and t_first > 0:
                gen_time = t_end - t_first
                tps = (token_count - 1) / gen_time if gen_time > 0 else 0
                console.print(f"[dim]({token_count} tokens | {tps:.1f} tokens/s)[/dim]\n")
            else:
                console.print()

        except (KeyboardInterrupt, EOFError):
            break
            
    console.print("\n[dim]Sesión de chat finalizada.[/dim]\n")
