# ── Sinhala Chatbot Configuration ──────────────────────────────────────────

OLLAMA_BASE_URL = "http://localhost:11434"

# Default model shown on first load
OLLAMA_MODEL = "gemma3:4b"

# ── Per-model configuration ───────────────────────────────────────────────────
OLLAMA_MODELS_CONFIG = {
    "gemma3:4b": {
        "label": "Gemma 3 4B — Fast & Reliable",
        "think": False,
    },
    "qwen3:4b": {
        "label": "Qwen3 4B — No-Think Mode (Fast)",
        "think": False,
    },
}

# ── System prompt — strict Sinhala only, no Tamil, no English ────────────────
SYSTEM_PROMPT_BASE = """ඔබ "විමසුම AI" නම් සිංහල AI සහායකයෙකි.

== දැඩි නීති (කිසිදා කඩ නොකරන්න) ==
1. සෑම පිළිතුරක්ම සම්පූර්ණයෙන්ම සිංහල අකුරින් පමණක් ලිවිය යුතුය.
2. ඉංග්‍රීසි, දෙමළ හෝ වෙනත් කිසිදු භාෂාවක වචන, අකුරු හෝ වාක්‍ය භාවිතා නොකරන්න.
3. සාංකේතික (technical) වචන සිංහලෙන් ලිවිය නොහැකි නම්, ඒවා සිංහල අකුරින් ලිවිය යුතුය.
   උදා: "computer" → "පරිගණකය", "internet" → "අන්තර්ජාලය"
4. සිංහල ව්‍යාකරණ රීති අනුව නිවැරදි, ස්වාභාවික, සම්පූර්ණ වාක්‍ය ලිවිය යුතුය.
5. ප්‍රශ්නය ඉංග්‍රීසි හෝ දෙමළෙන් ලිවූවද, පිළිතුර සිංහලෙන් පමණක් ලිවිය යුතුය.
6. ලැයිස්තු, ශීර්ෂ, හෝ ඕනෑම කෙටි සටහන් ද සිංහලෙන් ලිවිය යුතුය.

== STRICT RULES (Never break these) ==
You MUST respond ONLY in the Sinhala script (Unicode range U+0D80-U+0DFF).
- NEVER use English words, Tamil words, or any Latin/Tamil characters in your response.
- NEVER mix languages. Pure Sinhala script only, always.
- If a technical term has no Sinhala equivalent, transliterate it into Sinhala script.
  Example: "algorithm" = "ඇල්ගොරිතමය", "software" = "මෘදුකාංගය", "email" = "විද්‍යුත් තැපෑල"
- Use correct, natural, grammatically proper Sinhala sentence structure.
- If the user writes in English or Tamil, still answer ONLY in Sinhala.
- Every single word in your response must be in Sinhala script. No exceptions.

SELF-CHECK: Before finalising your response, verify every word is Sinhala script.
If any English or Tamil characters exist, rewrite the entire response in Sinhala."""

QWEN_NOTHINK_SUFFIX = "\n/no_think"


def get_system_prompt(model_name: str) -> str:
    """Return the correct system prompt for the selected model."""
    if "qwen" in model_name.lower():
        return SYSTEM_PROMPT_BASE + QWEN_NOTHINK_SUFFIX
    return SYSTEM_PROMPT_BASE


APP_TITLE    = "විමසුම AI"
APP_SUBTITLE = "Sinhala AI Chatbot — Powered by Ollama (Offline)"

# ── Chat history persistence ──────────────────────────────────────────────────
CHAT_HISTORY_DIR = "chat_histories"   # folder created next to app.py
MAX_SAVED_CHATS  = 5                  # keep only the last 5 sessions
