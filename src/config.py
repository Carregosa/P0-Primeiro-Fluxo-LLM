import os
from dotenv import load_dotenv

class ConfigError(Exception):
    """Erro de configuração ou credencial ausente."""

def carregar_configuracao() -> dict:
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key or api_key == "sua_chave_api_aqui":
        raise ConfigError(
            "Credencial GEMINI_API_KEY ausente ou não configurada. "
            "Copie .env.example para .env e informe sua chave válida."
        )
    model = os.getenv("GEMINI_MODEL", "models/gemini-3.5-flash-lite").strip()
    return {"api_key": api_key, "model": model}
