"""
OVM CLI Interface & Interactive Menu.
"""

import argparse
import sys
import time

import httpx
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Confirm, Prompt
from rich.table import Table
from rich.text import Text

from .catalog import CATALOG, resolve_model_id
from .chat import run_chat
from .manager import (
    SERVER_URL,
    delete_model,
    download_model,
    get_installed_models,
    get_server_status,
    restart_server,
    save_config,
    start_server,
    stop_server,
)

console = Console()

def cmd_list(args=None):
    installed = get_installed_models()
    server = get_server_status()
    active_id = server.get("model_id") if server else None

    console.print()
    table = Table(title="[bold cyan]Modelos OpenVINO Instalados en Local[/bold cyan]", title_justify="left")
    table.add_column("Estado", justify="center", style="bold")
    table.add_column("Modelo (Repo ID)", style="bold white")
    table.add_column("Alias", style="magenta")
    table.add_column("Tamaño Disco", justify="right", style="green")

    if not installed:
        console.print("[yellow]No hay modelos OpenVINO descargados todavía.[/yellow]")
        console.print("Usa [bold cyan]ovm search[/bold cyan] o [bold cyan]ovm pull <modelo>[/bold cyan] para descargar uno.\n")
        return

    for m in installed:
        is_active = (active_id and m["id"] == active_id)
        status_badge = "[green]● ACTIVO[/green]" if is_active else "[dim]○ Listo[/dim]"
        table.add_row(status_badge, m["id"], m["alias"], f"{m['size_gb']:.2f} GB")

    console.print(table)
    if server:
        console.print(f"\n[bold green]✓ Servidor activo:[/bold green] http://127.0.0.1:8000/v1 | Dispositivo: [cyan]{server.get('device')}[/cyan]\n")
    else:
        console.print("\n[dim]Servidor OpenVINO detenido. Inícialo con: [bold]ovm start[/bold][/dim]\n")

def cmd_search(args=None):
    query = args.query if (args and hasattr(args, "query") and args.query) else ""
    installed_ids = [m["id"] for m in get_installed_models()]
    
    console.print()
    table = Table(title="[bold cyan]Catálogo de Modelos OpenVINO (Aceleración Intel GPU Iris Xe)[/bold cyan]", title_justify="left")
    table.add_column("Alias", style="bold cyan")
    table.add_column("Modelo", style="bold white")
    table.add_column("Paráms", justify="center")
    table.add_column("Contexto", justify="center", style="yellow")
    table.add_column("Uso Principal", style="dim")
    table.add_column("RAM", justify="right")
    table.add_column("Velocidad", justify="right", style="green")
    table.add_column("Estado", justify="center")

    for c in CATALOG:
        if not query or query.lower() in c["id"].lower() or query.lower() in c["alias"].lower() or query.lower() in c["use"].lower():
            is_inst = c["id"] in installed_ids
            inst_badge = "[bold green]Instalado[/bold green]" if is_inst else "[blue]Disponible[/blue]"
            table.add_row(
                c["alias"],
                c["name"],
                c["params"],
                c["ctx"],
                c["use"],
                c["ram"],
                c["speed"],
                inst_badge
            )

    console.print(table)
    console.print("\n[bold yellow]Para descargar un modelo:[/bold yellow] [bold white]ovm pull <alias_o_id>[/bold white] (ej: [cyan]ovm pull phi-3.5-mini[/cyan])\n")

def cmd_pull(args):
    installed = get_installed_models()
    model_id = resolve_model_id(args.model, installed)
    console.print(f"\n[bold cyan]Descargando modelo OpenVINO INT4:[/bold cyan] [bold white]{model_id}[/bold white]")
    console.print("[dim]Guardando en la caché local optimizado para tu GPU Intel Iris Xe...[/dim]\n")
    
    t0 = time.time()
    try:
        path = download_model(model_id)
        elapsed = time.time() - t0
        console.print(f"\n[bold green]✓ ¡Modelo descargado con éxito en {elapsed:.1f}s![/bold green]")
        console.print(f"Ruta: [dim]{path}[/dim]")
        console.print(f"\nPara activarlo en AnythingLLM y el servidor: [bold cyan]ovm use {model_id}[/bold cyan]\n")
    except Exception as e:
        console.print(f"\n[bold red]Error al descargar {model_id}:[/bold red] {e}\n")

def cmd_use(args):
    installed = get_installed_models()
    model_id = resolve_model_id(args.model, installed)
    device = getattr(args, "device", "GPU") or "GPU"
    server = get_server_status()

    console.print(f"\n[bold cyan]Cambiando modelo activo a:[/bold cyan] [bold white]{model_id}[/bold white] en [cyan]{device}[/cyan]...")

    if server:
        try:
            with console.status("[bold green]Compilando modelo en la GPU Iris Xe...[/bold green]"):
                r = httpx.post(
                    f"{SERVER_URL}/v1/models/load",
                    json={"model": model_id, "device": device},
                    timeout=120.0
                )
            if r.status_code == 200:
                console.print(f"[bold green]✓ ¡Modelo cargado en el servidor en tiempo real![/bold green]")
                console.print(f"AnythingLLM y la API (`{SERVER_URL}/v1`) ya están usando [bold white]{model_id}[/bold white].\n")
                return
        except Exception as e:
            console.print(f"[yellow]No se pudo cambiar en caliente ({e}). Actualizando configuración...[/yellow]")

    save_config({"model_id": model_id, "device": device, "port": 8000})
    restart_server()
    console.print(f"[bold green]✓ Servidor OpenVINO reiniciado con {model_id}.[/bold green]\n")

def cmd_status(args=None):
    server = get_server_status()
    console.print()
    if server:
        panel_content = Text()
        panel_content.append("● Estado:       ", style="bold white")
        panel_content.append("EN LÍNEA (ACTIVO)\n", style="bold green")
        panel_content.append("● Modelo ID:    ", style="bold white")
        panel_content.append(f"{server.get('model_id')}\n", style="bold cyan")
        panel_content.append("● Alias:        ", style="bold white")
        panel_content.append(f"{server.get('model')}\n", style="white")
        panel_content.append("● Dispositivo:  ", style="bold white")
        panel_content.append(f"{server.get('device')} (Intel Iris Xe / CPU)\n", style="yellow")
        panel_content.append("● Motor:        ", style="bold white")
        panel_content.append(f"{server.get('engine')}\n", style="magenta")
        panel_content.append("● Endpoint API: ", style="bold white")
        panel_content.append(f"http://127.0.0.1:8000/v1\n", style="bold underline blue")
        console.print(Panel(panel_content, title="[bold green]OpenVINO Server Status[/bold green]", expand=False))
    else:
        console.print(Panel("[bold red]Servidor OpenVINO DETENIDO[/bold red]\nInícialo con: [bold white]ovm start[/bold white]", title="Estado OpenVINO", expand=False))
    console.print()

def cmd_start(args=None):
    console.print("\n[bold cyan]Iniciando servidor OpenVINO...[/bold cyan]")
    start_server()
    for _ in range(15):
        time.sleep(1)
        if get_server_status():
            console.print("[bold green]✓ Servidor OpenVINO ACTIVO y listo en http://127.0.0.1:8000/v1[/bold green]\n")
            return
    console.print("[yellow]El servidor está inicializando. Comprueba el estado con: ovm status[/yellow]\n")

def cmd_stop(args=None):
    console.print("\n[bold yellow]Deteniendo servidor OpenVINO...[/bold yellow]")
    stop_server()
    console.print("[bold green]✓ Servidor detenido.[/bold green]\n")

def cmd_rm(args):
    installed = get_installed_models()
    model_id = resolve_model_id(args.model, installed)
    target = next((m for m in installed if m["id"] == model_id), None)
    if not target:
        console.print(f"\n[red]No se encontró el modelo {model_id} en la caché local.[/red]\n")
        return
    
    if Confirm.ask(f"¿Estás seguro de eliminar '{model_id}' ({target['size_gb']:.2f} GB)?"):
        if delete_model(model_id):
            console.print(f"[bold green]✓ Modelo {model_id} eliminado de la caché.[/bold green]\n")
        else:
            console.print(f"[red]Error al eliminar {model_id}.[/red]\n")

def interactive_menu():
    while True:
        console.clear()
        console.print(Panel(
            "[bold cyan]OVM - OpenVINO Model Manager[/bold cyan]\n"
            "[dim]Gestor de modelos locales acelerados por Intel Iris Xe GPU / CPU[/dim]",
            expand=False
        ))
        
        server = get_server_status()
        if server:
            console.print(f"[bold green]● Servidor ACTIVO:[/bold green] {server.get('model_id')} en {server.get('device')}")
        else:
            console.print("[bold red]○ Servidor DETENIDO[/bold red]")
        
        console.print("\n[bold white]Opciones:[/bold white]")
        console.print("  [bold cyan]1.[/bold cyan] 📋 Listar modelos instalados")
        console.print("  [bold cyan]2.[/bold cyan] 🔍 Buscar y explorar catálogo de modelos")
        console.print("  [bold cyan]3.[/bold cyan] 📥 Descargar un nuevo modelo (Pull)")
        console.print("  [bold cyan]4.[/bold cyan] 🔄 Cambiar modelo activo en el servidor (Use)")
        console.print("  [bold cyan]5.[/bold cyan] 💬 Chat rápido en terminal")
        console.print("  [bold cyan]6.[/bold cyan] 🚀 Iniciar / Reiniciar servidor")
        console.print("  [bold cyan]7.[/bold cyan] 🛑 Detener servidor")
        console.print("  [bold cyan]8.[/bold cyan] 🗑️  Eliminar modelo de la caché")
        console.print("  [bold cyan]0.[/bold cyan] 🚪 Salir")

        choice = Prompt.ask("\nSelecciona una opción", choices=["0", "1", "2", "3", "4", "5", "6", "7", "8"], default="1")

        if choice == "0":
            break
        elif choice == "1":
            cmd_list()
            Prompt.ask("\nPresiona Enter para continuar")
        elif choice == "2":
            cmd_search()
            Prompt.ask("\nPresiona Enter para continuar")
        elif choice == "3":
            cmd_search()
            m = Prompt.ask("Escribe el alias o ID del modelo a descargar")
            if m.strip():
                class DummyArgs:
                    model = m.strip()
                cmd_pull(DummyArgs())
            Prompt.ask("\nPresiona Enter para continuar")
        elif choice == "4":
            cmd_list()
            m = Prompt.ask("Escribe el alias o ID del modelo a activar")
            if m.strip():
                class DummyArgs:
                    model = m.strip()
                    device = "GPU"
                cmd_use(DummyArgs())
            Prompt.ask("\nPresiona Enter para continuar")
        elif choice == "5":
            run_chat(None)
            Prompt.ask("\nPresiona Enter para continuar")
        elif choice == "6":
            cmd_start()
            Prompt.ask("\nPresiona Enter para continuar")
        elif choice == "7":
            cmd_stop()
            Prompt.ask("\nPresiona Enter para continuar")
        elif choice == "8":
            cmd_list()
            m = Prompt.ask("Escribe el alias o ID del modelo a eliminar")
            if m.strip():
                class DummyArgs:
                    model = m.strip()
                cmd_rm(DummyArgs())
            Prompt.ask("\nPresiona Enter para continuar")

def main():
    parser = argparse.ArgumentParser(
        prog="ovm",
        description="OVM - OpenVINO Model Manager (A fast CLI & OpenAI-compatible server for OpenVINO LLMs)"
    )
    subparsers = parser.add_subparsers(dest="command", help="Comandos disponibles")

    # list
    subparsers.add_parser("list", aliases=["ls"], help="Listar modelos instalados")

    # search
    search_p = subparsers.add_parser("search", help="Buscar modelos compatibles en el catálogo")
    search_p.add_argument("query", nargs="?", default="", help="Término de búsqueda")

    # pull / download
    pull_p = subparsers.add_parser("pull", aliases=["download"], help="Descargar modelo OpenVINO INT4")
    pull_p.add_argument("model", help="Alias o repo ID (ej: phi-3.5-mini o OpenVINO/...)")

    # use / switch / run
    use_p = subparsers.add_parser("use", aliases=["switch", "run"], help="Cambiar modelo activo en el servidor")
    use_p.add_argument("model", help="Alias o repo ID del modelo")
    use_p.add_argument("--device", default="GPU", choices=["GPU", "CPU", "AUTO"], help="Dispositivo")

    # status
    subparsers.add_parser("status", help="Ver estado del servidor y GPU")

    # start / stop / restart
    subparsers.add_parser("start", help="Iniciar servidor OpenVINO")
    subparsers.add_parser("stop", help="Detener servidor OpenVINO")
    subparsers.add_parser("restart", help="Reiniciar servidor OpenVINO")

    # rm
    rm_p = subparsers.add_parser("rm", aliases=["remove", "delete"], help="Eliminar modelo de la caché")
    rm_p.add_argument("model", help="Alias o repo ID del modelo")

    # chat
    chat_p = subparsers.add_parser("chat", help="Chat interactivo en terminal con benchmarks")
    chat_p.add_argument("model", nargs="?", default=None, help="Modelo a usar (opcional)")

    # menu
    subparsers.add_parser("menu", help="Abrir menú interactivo")

    args = parser.parse_args()

    if not args.command:
        interactive_menu()
    elif args.command in ["list", "ls"]:
        cmd_list(args)
    elif args.command == "search":
        cmd_search(args)
    elif args.command in ["pull", "download"]:
        cmd_pull(args)
    elif args.command in ["use", "switch", "run"]:
        cmd_use(args)
    elif args.command == "status":
        cmd_status(args)
    elif args.command == "start":
        cmd_start(args)
    elif args.command == "stop":
        cmd_stop(args)
    elif args.command == "restart":
        restart_server()
    elif args.command in ["rm", "remove", "delete"]:
        cmd_rm(args)
    elif args.command == "chat":
        run_chat(args.model)
    elif args.command == "menu":
        interactive_menu()

if __name__ == "__main__":
    main()
