"""
Model cache management, downloads, auto-quantization/export, and systemd service control.
"""

import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Dict, List, Optional

import httpx
from huggingface_hub import HfApi, snapshot_download

CONFIG_FILE = Path.home() / ".config" / "ovm" / "config.json"
HF_CACHE_DIR = Path.home() / ".cache" / "huggingface" / "hub"
SERVER_URL = "http://127.0.0.1:8000"

def ensure_config_dir():
    CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)

def load_config() -> dict:
    ensure_config_dir()
    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE, "r") as f:
                return json.load(f)
        except Exception:
            pass
    return {
        "model_id": "OpenVINO/Qwen2.5-Coder-3B-Instruct-int4-ov",
        "device": "GPU",
        "port": 8000
    }

def save_config(cfg: dict):
    ensure_config_dir()
    try:
        with open(CONFIG_FILE, "w") as f:
            json.dump(cfg, f, indent=2)
    except Exception as e:
        print(f"Error guardando configuración: {e}")

def get_installed_models() -> List[Dict]:
    """Scan Hugging Face hub cache for OpenVINO IR models."""
    models = []
    if not HF_CACHE_DIR.exists():
        return models
        
    for d in HF_CACHE_DIR.glob("models--*"):
        if d.is_dir() and not d.name.startswith("."):
            parts = d.name.replace("models--", "").split("--")
            if len(parts) >= 2:
                repo_id = "/".join(parts)
                size_bytes = sum(f.stat().st_size for f in d.glob("**/*") if f.is_file())
                size_gb = size_bytes / (1024 ** 3)
                
                # Check if it contains an actual OpenVINO IR model
                has_ov = any(f.name.endswith(".xml") for f in d.glob("**/*") if f.is_file())
                if has_ov:
                    alias = os.path.basename(repo_id).lower().replace("-int4-ov", "").replace("-ov", "")
                    models.append({
                        "id": repo_id,
                        "dir": d,
                        "size_gb": size_gb,
                        "alias": alias
                    })
    return sorted(models, key=lambda x: x["id"])

def get_server_status() -> Optional[dict]:
    """Query the OpenVINO server health endpoint."""
    try:
        r = httpx.get(f"{SERVER_URL}/health", timeout=1.5)
        if r.status_code == 200:
            return r.json()
    except Exception:
        pass
    return None

def resolve_model_path(model_id: str) -> str:
    """Finds the local directory for an OpenVINO model."""
    if os.path.isdir(model_id) and (Path(model_id) / "openvino_model.xml").exists():
        return model_id

    repo_slug = f"models--{model_id.replace('/', '--')}"
    repo_dir = HF_CACHE_DIR / repo_slug
    if repo_dir.exists():
        snapshots_dir = repo_dir / "snapshots"
        if snapshots_dir.exists():
            for s in snapshots_dir.iterdir():
                if s.is_dir() and (s / "openvino_model.xml").exists():
                    return str(s)
                    
    return snapshot_download(
        repo_id=model_id,
        allow_patterns=["*.xml", "*.bin", "*.json", "*.txt"]
    )

def is_openvino_repo(repo_id: str) -> bool:
    """Checks if a Hugging Face repo has pre-converted OpenVINO XML models."""
    try:
        api = HfApi()
        files = api.list_repo_files(repo_id=repo_id)
        return any(f.endswith(".xml") for f in files)
    except Exception:
        return False

def export_openvino_model(repo_or_path: str, weight_format: str = "int4") -> Path:
    """Exports any Hugging Face model to OpenVINO IR INT4 format using Optimum."""
    repo_slug = repo_or_path.replace("/", "--")
    dest_dir = HF_CACHE_DIR / f"models--{repo_slug}" / "snapshots" / "main"
    dest_dir.mkdir(parents=True, exist_ok=True)
    
    optimum_bin = Path(sys.executable).parent / "optimum-cli"
    cmd = [
        str(optimum_bin) if optimum_bin.exists() else "optimum-cli",
        "export", "openvino",
        "--model", repo_or_path,
        "--weight-format", weight_format,
        "--group-size-fallback", "adjust",
        "--trust-remote-code",
        str(dest_dir)
    ]
    
    proc = subprocess.run(cmd)
    if proc.returncode != 0:
        raise RuntimeError(f"Fallo en la exportación de Optimum con código {proc.returncode}")
        
    refs_dir = HF_CACHE_DIR / f"models--{repo_slug}" / "refs"
    refs_dir.mkdir(parents=True, exist_ok=True)
    with open(refs_dir / "main", "w") as f:
        f.write("main")
        
    return dest_dir

def download_model(model_id: str) -> str:
    """Download or auto-convert model to OpenVINO INT4."""
    # 1. If already installed locally
    installed = get_installed_models()
    if any(m["id"].lower() == model_id.lower() for m in installed):
        return resolve_model_path(model_id)

    # 2. If pre-converted OpenVINO on Hugging Face
    if is_openvino_repo(model_id):
        return snapshot_download(
            repo_id=model_id,
            allow_patterns=["*.xml", "*.bin", "*.json", "*.txt"]
        )
        
    # 3. If standard HF repo, export to INT4
    path = export_openvino_model(model_id, weight_format="int4")
    return str(path)

def delete_model(model_id: str) -> bool:
    """Delete a cached model from disk."""
    installed = get_installed_models()
    target = next((m for m in installed if m["id"].lower() == model_id.lower()), None)
    if target and target["dir"].exists():
        shutil.rmtree(target["dir"], ignore_errors=True)
        return True
    return False

def start_server():
    """Start the openvino-server via systemd user service."""
    subprocess.run(["systemctl", "--user", "start", "openvino-server"], check=False)

def stop_server():
    """Stop the openvino-server via systemd user service."""
    subprocess.run(["systemctl", "--user", "stop", "openvino-server"], check=False)

def restart_server():
    """Restart the openvino-server via systemd user service."""
    subprocess.run(["systemctl", "--user", "restart", "openvino-server"], check=False)
