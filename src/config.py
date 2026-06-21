import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_DIR = BASE_DIR / "vector_db"

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "").lower()                                              
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

if not LLM_PROVIDER:
    if GEMINI_API_KEY:
        LLM_PROVIDER = "gemini"
    elif OPENAI_API_KEY:
        LLM_PROVIDER = "openai"
    elif GROQ_API_KEY:
        LLM_PROVIDER = "groq"
    elif OPENROUTER_API_KEY:
        LLM_PROVIDER = "openrouter"
    else:
        LLM_PROVIDER = "openai"                    

if LLM_PROVIDER == "gemini" and not GEMINI_API_KEY:
    LLM_PROVIDER = "openai" if OPENAI_API_KEY else "groq" if GROQ_API_KEY else "openrouter" if OPENROUTER_API_KEY else "gemini"
elif LLM_PROVIDER == "openai" and not OPENAI_API_KEY:
    LLM_PROVIDER = "gemini" if GEMINI_API_KEY else "groq" if GROQ_API_KEY else "openrouter" if OPENROUTER_API_KEY else "openai"
elif LLM_PROVIDER == "groq" and not GROQ_API_KEY:
    LLM_PROVIDER = "openrouter" if OPENROUTER_API_KEY else "openai" if OPENAI_API_KEY else "gemini" if GEMINI_API_KEY else "groq"
elif LLM_PROVIDER == "openrouter" and not OPENROUTER_API_KEY:
    LLM_PROVIDER = "groq" if GROQ_API_KEY else "openai" if OPENAI_API_KEY else "gemini" if GEMINI_API_KEY else "openrouter"

EMBEDDING_PROVIDER = os.getenv("EMBEDDING_PROVIDER", "local").lower()                                 

FAISS_INDEX_PATH = DB_DIR / "faiss_index"

CONFIDENCE_THRESHOLD = float(os.getenv("CONFIDENCE_THRESHOLD", "0.40"))
MAX_TURNS_FRUSTRATED = int(os.getenv("MAX_TURNS_FRUSTRATED", "2"))

SENSITIVE_KEYWORDS = [
    "close my account", 
    "delete my account", 
    "cancel my subscription", 
    "cancel subscription",
    "billing dispute", 
    "unauthorized charge", 
    "gdpr deletion", 
    "legal action", 
    "sue", 
    "lawyer", 
    "court",
    "fraud",
    "refund dispute",
    "stolen credit card"
]

os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(DB_DIR, exist_ok=True)
