import os
import threading

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import httpx

from api_fastapi.api.auth_admin import router as auth_admin_router
from api_fastapi.api.windows_actions import router as windows_actions_router
from api_fastapi.routes import router as antha_router

OLLAMA_BASE_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434").rstrip("/")
OLLAMA_GENERATE_URL = f"{OLLAMA_BASE_URL}/api/generate"
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2").strip()
OLLAMA_KEEP_ALIVE = "60m"

app = FastAPI(
    title="ANTHA API",
    description="Backend API de l'agent IA autonome multiplateforme ANTHA",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_admin_router)
app.include_router(windows_actions_router)
app.include_router(antha_router)


def _threads_cpu_recommandes() -> int:
    env_val = os.getenv("OLLAMA_NUM_THREAD", "").strip()
    if env_val.isdigit() and int(env_val) > 0:
        return int(env_val)
    cpus = os.cpu_count() or 4
    return max(1, min(cpus, 8))


def _prechauffer_ollama() -> None:
    payload = {
        "model": OLLAMA_MODEL,
        "prompt": "ok",
        "stream": False,
        "keep_alive": OLLAMA_KEEP_ALIVE,
        "options": {
            "num_predict": 1,
            "num_ctx": 512,
            "num_thread": _threads_cpu_recommandes(),
        },
    }
    try:
        with httpx.Client(timeout=60.0) as client:
            client.post(OLLAMA_GENERATE_URL, json=payload)
    except Exception:
        pass


@app.on_event("startup")
def demarrer_prechauffage_ollama() -> None:
    threading.Thread(target=_prechauffer_ollama, daemon=True).start()


@app.get("/")
def racine() -> dict:
    return {
        "projet": "ANTHA",
        "phase": "Phase 1 - Fondations & Cerveau IA",
        "documentation": "/docs",
    }