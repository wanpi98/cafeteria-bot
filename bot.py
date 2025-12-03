import logging
import os
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from config import TELEGRAM_BOT_TOKEN
from database import db

# Configurar logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# ===== MANEJADORES DE COMANDOS =====

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Maneja el comando /start"""
    user = update.effective_user
    telegram_id = user.id
    
    logger.info(f"👤 Usuario {user.first_name} ({telegram_id}) inició sesión")
    
    # Verificar si el usuario existe en la base de datos
    usuario = db.get_user(telegram_id)
    
    if usuario:
        mensaje = f"""
👋 ¡Hola de nuevo {user.first_name}!

✅ Ya estás registrado en el sistema.
📊 Tu rol: {usuario.get('rol', 'cliente')}

💡 Comandos disponibles:
/menu - Ver el menú disponible
/miinfo - Ver mi información
/ayuda - Mostrar ayuda
        """
    else:
        mensaje = f"""
👋 ¡Hola {user.first_name}!

Bienvenido al Sistema de Gestión de Cafeterías.

📝 Para registrarte, usa:
/registrar <tu_nombre>

💡 O pide un código de verificación en tu cafetería.
        """
    
    await update.message.reply_text(mensaje)

async def registrar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Registra un nuevo usuario"""
    if not context.args:
        await update.message.reply_text("❌ Usa: /registrar <tu_nombre>")
        return
    
    nombre = " ".join(context.args)
    telegram_id = update.effective_user.id
    
    # Verificar si ya existe
    if db.get_user(telegram_id):
        await update.message.reply_text("✅ Ya estás registrado en el sistema.")
        return
    
    # Crear nuevo usuario
    user_data = {
        'telegram_id': telegram_id,
        'nombre': nombre,
        'nombre_mostrar': update.effective_user.first_name,
        'rol': 'cliente',
        'verificado': False
    }
    
    usuario = db.create_user(user_data)
    
    if usuario:
        await update.message.reply_text(
            f"✅ ¡Registro exitoso, {nombre}!\n\n"
            f"📋 Ahora puedes usar:\n"
            f"/menu - Ver el menú\n"
            f"/miinfo - Ver tu información"
        )
    else:
        await update.message.reply_text("❌ Error al registrar. Intenta más tarde.")

async def menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Muestra el menú desde la base de datos"""
    items = db.get_menu_items()
    
    if not items:
        await update.message.reply_text("📋 El menú está vacío o no disponible.")
        return
    
    menu_text = "🍽️ **MENÚ DISPONIBLE**\n\n"
    
    # Agrupar por categoría
    categorias = {}
    for item in items:
        categoria = item.get('categoria', 'General')
        if categoria not in categorias:
            categorias[categoria] = []
        categorias[categoria].append(item)
    
    for categoria, productos in categorias.items():
        menu_text += f"**{categoria.upper()}**\n"
        for producto in productos:
            precio = producto.get('precio', 0)
            menu_text += f"• {producto['nombre']} - ${precio}\n"
        menu_text += "\n"
    
    await update.message.reply_text(menu_text)

async def miinfo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Muestra la información del usuario"""
    telegram_id = update.effective_user.id
    usuario = db.get_user(telegram_id)
    
    if not usuario:
        await update.message.reply_text("❌ No estás registrado. Usa /registrar")
        return
    
    info_text = f"""
📊 **TU INFORMACIÓN**

👤 Nombre: {usuario.get('nombre', 'No especificado')}
🔰 Rol: {usuario.get('rol', 'cliente')}
✅ Verificado: {'Sí' if usuario.get('verificado') else 'No'}
🆔 ID: {usuario.get('telegram_id')}
    """
    
    await update.message.reply_text(info_text)

async def ayuda(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Muestra ayuda"""
    ayuda_text = """
🆘 **AYUDA - COMANDOS DISPONIBLES**

👤 **PARA USUARIOS:**
/start - Iniciar el bot
/registrar <nombre> - Registrarse en el sistema
/menu - Ver el menú disponible
/miinfo - Ver mi información
/ayuda - Mostrar esta ayuda

👨‍💼 **PARA ADMINISTRADORES:**
/admin - Panel de administración (si tienes permisos)
    """
    
    await update.message.reply_text(ayuda_text)

async def admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Panel de administración"""
    telegram_id = update.effective_user.id
    usuario = db.get_user(telegram_id)
    
    if usuario and usuario.get('rol') in ['admin', 'superadmin']:
        await update.message.reply_text("👨‍💼 **PANEL DE ADMINISTRACIÓN**\n\n(En desarrollo)")
    else:
        await update.message.reply_text("❌ No tienes permisos de administrador.")

async def desconocido(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Maneja comandos desconocidos"""
    await update.message.reply_text("❌ Comando no reconocido. Usa /ayuda")

# ===== CONFIGURACIÓN PRINCIPAL =====

def main():
    """Función principal"""
    if not TELEGRAM_BOT_TOKEN:
        logger.error("❌ No se encontró TELEGRAM_BOT_TOKEN")
        return
    
    logger.info("🚀 Iniciando bot de cafetería...")
    
    # Verificar conexión a base de datos
    if db.connected:
        logger.info("✅ Conectado a Supabase")
    else:
        logger.error("❌ No se pudo conectar a la base de datos")
    
    # Crear aplicación
    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
    
    # Agregar manejadores
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("registrar", registrar))
    application.add_handler(CommandHandler("menu", menu))
    application.add_handler(CommandHandler("miinfo", miinfo))
    application.add_handler(CommandHandler("ayuda", ayuda))
    application.add_handler(CommandHandler("admin", admin))
    application.add_handler(MessageHandler(filters.COMMAND, desconocido))
    
    # Iniciar bot
    logger.info("🤖 Bot iniciado - Escuchando mensajes...")
    application.run_polling()

if __name__ == '__main__':
    main()