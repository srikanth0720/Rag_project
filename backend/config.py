import os
import secrets
from dotenv import load_dotenv

load_dotenv()

# SQLite file by default. Set DATABASE_URL to use PostgreSQL later.
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./documind.db")
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

# Used to sign login tokens. Set a long random value in .env.
SECRET_KEY = os.getenv("SECRET_KEY")
if not SECRET_KEY:
    print("WARNING: SECRET_KEY is not set. Using a temporary key; logins reset on restart.")
    SECRET_KEY = secrets.token_hex(32)

TOKEN_HOURS = int(os.getenv("TOKEN_HOURS", "24"))
MAX_UPLOAD_MB = int(os.getenv("MAX_UPLOAD_MB", "10"))
ALLOWED_ORIGINS = [o.strip() for o in os.getenv("ALLOWED_ORIGINS", "*").split(",")]
# Groq LLM. Get a free key at https://console.groq.com/keys
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b").strip()
