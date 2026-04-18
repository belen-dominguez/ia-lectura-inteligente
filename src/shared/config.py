import os
import yaml
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

def load_config() -> dict:
    config_path = Path(__file__).parent.parent.parent / "config.yaml"
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

config = load_config()

# OpenAI
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = config["openai"]["model"]
OPENAI_TEMPERATURE = config["openai"]["temperature"]
OPENAI_MAX_TOKENS = config["openai"]["max_tokens"]
OPENAI_EMBEDDING_MODEL = config["openai"]["embedding_model"]

# Supabase
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

# Agent
AGENT_LANGUAGE = config["agent"]["language"]
MAX_EXCHANGES = config["agent"]["max_exchanges_before_summary"]

# Nombres de tablas
TABLES = config["supabase"]