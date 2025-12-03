from dotenv import load_dotenv
import os

# Cargar variables de entorno
load_dotenv()

# Obtener variables de entorno
TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")
DEBUG = os.environ.get("DEBUG", "False").lower() == "true"

# Verificar variables críticas
if not TELEGRAM_BOT_TOKEN:
    raise ValueError("❌ TELEGRAM_BOT_TOKEN no encontrado en variables de entorno")

if not SUPABASE_URL or not SUPABASE_KEY:
    print("⚠️  Advertencia: Variables de Supabase no encontradas. Usando modo simple.")