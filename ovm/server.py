"""
OpenAI-Compatible FastAPI Server for OpenVINO GenAI models.
Supports streaming, hot model-switching, and dynamic discovery of local models.
"""

import argparse
import json
import os
import queue
import sys
import threading
import time
import uuid
from typing import Any, Dict, List, Optional, Union

import uvicorn
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel, Field

import openvino_genai as ov_genai

from .manager import download_model, get_installed_models, load_config, save_config

cfg = load_config()

app = FastAPI(
    title="OpenVINO OpenAI-Compatible Server",
    description="High-performance Intel GPU/CPU LLM Server powered by OpenVINO GenAI",
    version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global inference pipeline state
pipeline: Optional[ov_genai.LLMPipeline] = None
tokenizer: Optional[ov_genai.Tokenizer] = None
model_id_hf: str = cfg.get("model_id", "OpenVINO/Qwen2.5-Coder-3B-Instruct-int4-ov")
model_name: str = os.path.basename(model_id_hf).lower().replace("-int4-ov", "").replace("-ov", "")
device_name: str = cfg.get("device", "GPU")
infer_lock = threading.Lock()

def load_pipeline(target_model_id: str, target_device: str = "GPU"):
    global pipeline, tokenizer, model_id_hf, model_name, device_name
    with infer_lock:
        print(f"\n[OpenVINO] Cargando modelo: {target_model_id} en {target_device}...")
        try:
            model_path = download_model(target_model_id)
        except Exception as e:
            print(f"[OpenVINO] Error descargando {target_model_id}: {e}")
            raise HTTPException(status_code=400, detail=f"No se pudo descargar/encontrar {target_model_id}: {e}")

        try:
            pipeline = ov_genai.LLMPipeline(model_path, target_device)
            device_name = target_device
        except Exception as err:
            print(f"[OpenVINO] Fallo al cargar en {target_device}: {err}. Cambiando a CPU...")
            try:
                pipeline = ov_genai.LLMPipeline(model_path, "CPU")
                device_name = "CPU"
            except Exception as cpu_err:
                raise HTTPException(status_code=500, detail=f"Error compilando en GPU y CPU: {cpu_err}")

        tokenizer = ov_genai.Tokenizer(model_path)
        model_id_hf = target_model_id
        model_name = os.path.basename(model_id_hf).lower().replace("-int4-ov", "").replace("-ov", "")
        
        save_config({
            "model_id": model_id_hf,
            "device": device_name,
            "port": cfg.get("port", 8000)
        })
        print(f"[OpenVINO] ¡Modelo {model_name} cargado con éxito en {device_name}!\n")

class LoadModelRequest(BaseModel):
    model: str
    device: Optional[str] = "GPU"

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatCompletionRequest(BaseModel):
    model: Optional[str] = None
    messages: List[ChatMessage]
    temperature: Optional[float] = 0.7
    top_p: Optional[float] = 0.95
    max_tokens: Optional[int] = 1024
    stream: Optional[bool] = False
    stop: Optional[Union[str, List[str]]] = None

class CompletionRequest(BaseModel):
    prompt: Union[str, List[str]]
    model: Optional[str] = None
    temperature: Optional[float] = 0.2
    max_tokens: Optional[int] = 256
    stream: Optional[bool] = False
    stop: Optional[Union[str, List[str]]] = None

@app.get("/health")
@app.get("/")
def health():
    return {
        "status": "ok",
        "model": model_name,
        "model_id": model_id_hf,
        "device": device_name,
        "engine": "OpenVINO GenAI",
        "loaded": pipeline is not None
    }

@app.get("/v1/models")
def list_models():
    installed = get_installed_models()
    model_data = [
        {
            "id": model_name,
            "object": "model",
            "created": int(time.time()),
            "owned_by": "openvino-local",
            "active": True
        },
        {
            "id": model_id_hf,
            "object": "model",
            "created": int(time.time()),
            "owned_by": "openvino-local",
            "active": True
        }
    ]
    
    for m in installed:
        if m["alias"] != model_name and m["id"] != model_id_hf:
            model_data.append({
                "id": m["alias"],
                "object": "model",
                "created": int(time.time()),
                "owned_by": "openvino-local",
                "full_repo": m["id"],
                "active": False
            })
            model_data.append({
                "id": m["id"],
                "object": "model",
                "created": int(time.time()),
                "owned_by": "openvino-local",
                "active": False
            })

    return {"object": "list", "data": model_data}

@app.post("/v1/models/load")
def api_load_model(req: LoadModelRequest):
    load_pipeline(req.model, req.device or "GPU")
    return {
        "status": "success",
        "model": model_name,
        "model_id": model_id_hf,
        "device": device_name
    }

@app.post("/v1/chat/completions")
async def chat_completions(req: ChatCompletionRequest):
    global pipeline, tokenizer
    
    # Auto-switch model if requested specific model is installed and not currently loaded
    if req.model and req.model not in [model_name, model_id_hf]:
        for inst in get_installed_models():
            if req.model in [inst["id"], inst["alias"]]:
                load_pipeline(inst["id"], device_name)
                break

    if pipeline is None:
        raise HTTPException(status_code=503, detail="Modelo aún no cargado.")
    
    msgs = [{"role": m.role, "content": m.content} for m in req.messages]
    
    try:
        formatted_prompt = tokenizer.apply_chat_template(msgs, add_generation_prompt=True)
    except Exception:
        formatted_prompt = ""
        for m in req.messages:
            formatted_prompt += f"<|im_start|>{m.role}\n{m.content}<|im_end|>\n"
        formatted_prompt += "<|im_start|>assistant\n"

    gen_config = ov_genai.GenerationConfig()
    gen_config.max_new_tokens = req.max_tokens or 1024
    gen_config.temperature = max(0.01, req.temperature if req.temperature is not None else 0.7)
    if req.top_p:
        gen_config.top_p = req.top_p

    req_id = f"chatcmpl-{uuid.uuid4().hex[:12]}"
    created_ts = int(time.time())

    if req.stream:
        def stream_generator():
            token_q = queue.Queue()
            
            def streamer_callback(word: str) -> bool:
                token_q.put(word)
                return False

            def run_inference():
                with infer_lock:
                    try:
                        pipeline.generate(formatted_prompt, config=gen_config, streamer=streamer_callback)
                    except Exception as err:
                        token_q.put(f"[ERROR: {err}]")
                    finally:
                        token_q.put(None)

            t = threading.Thread(target=run_inference)
            t.start()

            first_chunk = {
                "id": req_id,
                "object": "chat.completion.chunk",
                "created": created_ts,
                "model": model_name,
                "choices": [{
                    "index": 0,
                    "delta": {"role": "assistant", "content": ""},
                    "finish_reason": None
                }]
            }
            yield f"data: {json.dumps(first_chunk)}\n\n"

            while True:
                chunk = token_q.get()
                if chunk is None:
                    break
                delta_payload = {
                    "id": req_id,
                    "object": "chat.completion.chunk",
                    "created": created_ts,
                    "model": model_name,
                    "choices": [{
                        "index": 0,
                        "delta": {"content": chunk},
                        "finish_reason": None
                    }]
                }
                yield f"data: {json.dumps(delta_payload)}\n\n"

            finish_chunk = {
                "id": req_id,
                "object": "chat.completion.chunk",
                "created": created_ts,
                "model": model_name,
                "choices": [{
                    "index": 0,
                    "delta": {},
                    "finish_reason": "stop"
                }]
            }
            yield f"data: {json.dumps(finish_chunk)}\n\n"
            yield "data: [DONE]\n\n"
            t.join()

        return StreamingResponse(stream_generator(), media_type="text/event-stream")

    else:
        with infer_lock:
            result = pipeline.generate(formatted_prompt, config=gen_config)
            text_output = str(result)
            
        return {
            "id": req_id,
            "object": "chat.completion",
            "created": created_ts,
            "model": model_name,
            "choices": [{
                "index": 0,
                "message": {
                    "role": "assistant",
                    "content": text_output
                },
                "finish_reason": "stop"
            }],
            "usage": {
                "prompt_tokens": len(formatted_prompt) // 4,
                "completion_tokens": len(text_output) // 4,
                "total_tokens": (len(formatted_prompt) + len(text_output)) // 4
            }
        }

@app.post("/v1/completions")
async def completions(req: CompletionRequest):
    if pipeline is None:
        raise HTTPException(status_code=503, detail="Modelo aún no cargado.")
    
    prompt_str = req.prompt if isinstance(req.prompt, str) else "\n".join(req.prompt)
    gen_config = ov_genai.GenerationConfig()
    gen_config.max_new_tokens = req.max_tokens or 256
    gen_config.temperature = max(0.01, req.temperature if req.temperature is not None else 0.2)

    req_id = f"cmpl-{uuid.uuid4().hex[:12]}"
    created_ts = int(time.time())

    if req.stream:
        def stream_generator():
            token_q = queue.Queue()
            def streamer_callback(word: str) -> bool:
                token_q.put(word)
                return False

            def run_inference():
                with infer_lock:
                    try:
                        pipeline.generate(prompt_str, config=gen_config, streamer=streamer_callback)
                    finally:
                        token_q.put(None)

            t = threading.Thread(target=run_inference)
            t.start()

            while True:
                chunk = token_q.get()
                if chunk is None:
                    break
                delta_payload = {
                    "id": req_id,
                    "object": "text_completion",
                    "created": created_ts,
                    "model": model_name,
                    "choices": [{"text": chunk, "index": 0, "finish_reason": None}]
                }
                yield f"data: {json.dumps(delta_payload)}\n\n"
            
            yield f"data: {json.dumps({'id': req_id, 'object': 'text_completion', 'created': created_ts, 'model': model_name, 'choices': [{'text': '', 'index': 0, 'finish_reason': 'stop'}]})}\n\n"
            yield "data: [DONE]\n\n"
            t.join()

        return StreamingResponse(stream_generator(), media_type="text/event-stream")
    else:
        with infer_lock:
            result = pipeline.generate(prompt_str, config=gen_config)
            text_output = str(result)
        return {
            "id": req_id,
            "object": "text_completion",
            "created": created_ts,
            "model": model_name,
            "choices": [{"text": text_output, "index": 0, "finish_reason": "stop"}]
        }

def run_server(host: str = "127.0.0.1", port: int = 8000, model: str = None, device: str = None):
    active_model = model or cfg.get("model_id", "OpenVINO/Qwen2.5-Coder-3B-Instruct-int4-ov")
    active_device = device or cfg.get("device", "GPU")
    server_port = port or cfg.get("port", 8000)

    print(f"\n==================================================")
    print(f" Servidor OpenVINO LLM (OpenAI Compatible)")
    print(f" Modelo Inicial: {active_model}")
    print(f" Dispositivo:    {active_device}")
    print(f" URL Endpoint:   http://{host}:{server_port}/v1")
    print(f"==================================================\n")

    try:
        load_pipeline(active_model, active_device)
    except Exception as e:
        print(f"[Aviso] No se pudo cargar el modelo inicial ({e}). Arrancando servidor para recibir peticiones...")

    uvicorn.run(app, host=host, port=server_port, log_level="info")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Servidor OpenVINO OpenAI-Compatible")
    parser.add_argument("--model", default=None, help="ID de HuggingFace o ruta del modelo")
    parser.add_argument("--device", default=None, choices=["CPU", "GPU", "AUTO"], help="Dispositivo")
    parser.add_argument("--host", default="127.0.0.1", help="Host IP")
    parser.add_argument("--port", type=int, default=8000, help="Puerto")
    args = parser.parse_args()

    run_server(args.host, args.port, args.model, args.device)
