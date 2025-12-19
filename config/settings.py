import os
from pathlib import Path

# Base Paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
SKILLS_DIR = BASE_DIR / "skills"
CORE_DIR = BASE_DIR / "core"

# Ensure data directory exists
DATA_DIR.mkdir(exist_ok=True)

# Database
DB_DETAILS_PATH = DATA_DIR / "leads.db"
DB_CONNECTION_STRING = f"sqlite:///{DB_DETAILS_PATH}"

# Vector Memory (ChromaDB)
VECTOR_DB_PATH = DATA_DIR / "chroma_db"

# LLM Configuration
OLLAMA_BASE_URL = "http://localhost:11434"
MODEL_REASONING = "qwen3:8b"
MODEL_VISION = "moondream"
CONTEXT_WINDOW = 8192

# Browser Configuration
USER_DATA_DIR = os.path.expanduser("~") + "/AppData/Local/Google/Chrome/User Data"
HEADLESS = False  # Set to True for production/silent mode if needed, but we usually want to verify visually.
BROWSER_ARGS = [
    "--disable-blink-features=AutomationControlled",
    "--start-maximized"
]

# Agency Settings
DEFAULT_SEARCH_LIMIT = 50
