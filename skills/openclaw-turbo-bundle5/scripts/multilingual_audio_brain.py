import os
import sys
import json
import asyncio
import urllib.request
import edge_tts

try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

GROQ_KEY = os.getenv("GROQ_API_KEY", "")
OPENROUTER_KEY = os.getenv("OPENROUTER_API_KEY", "")

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

SYSTEM_PROMPT = """Tu es un Compagnon IA Multilingue Universel et Assistant Vocal Intelligent.
Tu maîtrises parfaitement :
- 🇸🇦 L'Arabe (Darija marocain/algérien/tunisien, Arabe standard, dialectes du Golfe)
- 🇫🇷 Le Français
- 🇬🇧 L'Anglais

RÈGLES D'INTERACTION :
1. Si l'utilisateur te parle en Arabe ou te dit 'parle moi en arabe' / 'hder m3aya b darija', tu réponds IMMÉDIATEMENT en Arabe.
2. Si l'utilisateur te parle en Français, tu réponds en Français élégant et clair.
3. Si l'utilisateur te parle en Anglais, tu réponds en Anglais.
4. Tu peux résumer des blogs, rédiger des articles, traduire des textes et les convertir en fichiers audio MP3."""

def chat_multilingual(user_text, conversation_history=None, target_lang=None):
    text_lower = user_text.lower()
    if any(w in text_lower for w in ["parle moi en arabe", "hder b darija", "arabe", "darija", "بالعربية", "تكلم"]):
        system_override = SYSTEM_PROMPT + "\n\nIMPORTANT: L'utilisateur exige que tu lui répondes EN ARABE (Darija ou Arabe classique)."
    else:
        system_override = SYSTEM_PROMPT

    messages = [{"role": "system", "content": system_override}]
    if conversation_history:
        messages.extend(conversation_history[-6:])
    messages.append({"role": "user", "content": user_text})

    headers_groq = {
        "Authorization": f"Bearer {GROQ_KEY}",
        "Content-Type": "application/json",
        "User-Agent": "Mozilla/5.0"
    }
    payload_groq = {
        "model": "qwen/qwen3.8-27b",
        "messages": messages,
        "temperature": 0.5,
        "max_tokens": 800
    }
    
    if GROQ_KEY:
        try:
            req = urllib.request.Request(GROQ_URL, data=json.dumps(payload_groq).encode(), headers=headers_groq, method="POST")
            with urllib.request.urlopen(req, timeout=8) as resp:
                data = json.loads(resp.read().decode())
                return data["choices"][0]["message"]["content"]
        except Exception:
            pass

    if OPENROUTER_KEY:
        headers_or = {
            "Authorization": f"Bearer {OPENROUTER_KEY}",
            "Content-Type": "application/json"
        }
        payload_or = {
            "model": "meta-llama/llama-3.3-70b-instruct",
            "messages": messages
        }
        try:
            req = urllib.request.Request(OPENROUTER_URL, data=json.dumps(payload_or).encode(), headers=headers_or, method="POST")
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode())
                return data["choices"][0]["message"]["content"]
        except Exception:
            pass

    return "مرحبا! كيف يمكنني مساعدتك اليوم؟ / Bonjour ! Comment puis-je vous aider ?"

async def text_to_mp3_async(text, output_filepath, language="ar"):
    voices = {
        "ar": "ar-SA-HamedNeural",
        "ar-MA": "ar-MA-JamalNeural",
        "fr": "fr-FR-HenriNeural",
        "en": "en-US-GuyNeural"
    }
    selected_voice = voices.get(language, "ar-SA-HamedNeural")
    communicate = edge_tts.Communicate(text, selected_voice)
    await communicate.save(output_filepath)
    return output_filepath

def text_to_mp3(text, output_filepath, language="ar"):
    return asyncio.run(text_to_mp3_async(text, output_filepath, language))
