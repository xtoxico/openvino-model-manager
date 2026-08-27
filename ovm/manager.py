"""
Model cache management, downloads, and systemd service control.
"""

import json
import os
import shutil
import subprocess
import time
from pathlib import Path
from typing import Dict, List, Optional

import httpx
from huggingface_hub import snapshot_download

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

def download_model(model_id: str) -> str:
    """Download OpenVINO INT4 model weights from Hugging Face."""
    return snapshot_download(
        repo_id=model_id,
        allow_patterns=["*.xml", "*.bin", "*.json", "*.txt"]
    )

def delete_model(model_id: str) -> bool:
    """Delete a cached model from disk."""
    installed = get_installed_models()
    target = next((m for m in installed if m["id"] == model_id), None)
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
