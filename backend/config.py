import os
from dotenv import load_dotenv

load_dotenv()

# Flask secret key used for session signing.
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-this")

# SQLite database used by SQLAlchemy.
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///academic_manager.db")

# Groq API key for LLM endpoints.
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

# Default study start time (24h format hour).
STUDY_START_HOUR = int(os.getenv("STUDY_START_HOUR", "15"))

# Default user daily availability.
DEFAULT_AVAILABLE_HOURS = float(os.getenv("DEFAULT_AVAILABLE_HOURS", "6.0"))
