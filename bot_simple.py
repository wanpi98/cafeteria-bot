import os
import logging
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Cargar variables de entorno
load_dotenv()
TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    logger.info(f"Usuario {user.first_name} inició el bot")
    await update.message.reply_text(f"¡Hola {user.first_name}! 🤖 Bot funcionando correctamente.")

def main():
    if not TOKEN:
        logger.error("❌ No se encontró el token")
        return
    
    print("🚀 Iniciando bot...")
    print(f"📱 Token: {TOKEN[:10]}...")
    
    try:
        application = Application.builder().token(TOKEN).build()
        application.add_handler(CommandHandler("start", start))
        
        print("✅ Bot configurado. Iniciando polling...")
        application.run_polling()
        
    except Exception as e:
        logger.error(f"❌ Error: {e}")

if __name__ == '__main__':
    main()