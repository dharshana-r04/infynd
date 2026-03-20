from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

import requests


OLLAMA_URL = "http://localhost:11434"


def check_ollama_running() -> bool:
    try:
        response = requests.get(OLLAMA_URL, timeout=3)
        return response.status_code == 200
    except requests.RequestException:
        return False


def list_local_models() -> set[str]:
    result = subprocess.run(["ollama", "list"], capture_output=True, text=True, check=True)
    installed: set[str] = set()
    for line in result.stdout.splitlines()[1:]:
        parts = line.strip().split()
        if parts:
            installed.add(parts[0].split(":")[0])
    return installed


def ensure_model(model_name: str) -> None:
    installed = list_local_models()
    if model_name not in installed:
        subprocess.run(["ollama", "pull", model_name], check=True)


def main() -> None:
    if shutil.which("ollama") is None:
        print("Ollama CLI not found. Install Ollama and ensure 'ollama' is on PATH.")
        sys.exit(1)

    if not check_ollama_running():
        print("Please start Ollama first: run 'ollama serve' in a new terminal")
        sys.exit(1)

    ensure_model("llama3.1")
    ensure_model("nomic-embed-text")

    Path("./data").mkdir(parents=True, exist_ok=True)

    subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "backend.main:app", "--reload", "--port", "8000"],
        cwd=str(Path(__file__).parent),
    )
    print("Backend running at http://localhost:8000")


if __name__ == "__main__":
    main()
