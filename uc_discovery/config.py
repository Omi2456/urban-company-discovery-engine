from pathlib import Path
import os
from dotenv import load_dotenv

load_dotenv()

DB_PATH = Path(os.getenv("UC_DISCOVERY_DB", "data/uc_discovery.sqlite"))
EXPORT_DIR = Path(os.getenv("UC_DISCOVERY_EXPORT_DIR", "exports"))
AI_PROVIDER = os.getenv("AI_PROVIDER", "none").lower()
AI_BASE_URL = os.getenv("AI_BASE_URL", "").strip()
AI_API_KEY = os.getenv("AI_API_KEY", "").strip()
AI_MODEL = os.getenv("AI_MODEL", "").strip()
YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY", "").strip()
