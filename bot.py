def main():
    """Función principal que inicia el bot"""
    
    # Verificar conexión a la base de datos
    if db.verificar_conexion():
        logger.info("✅ Conectado a Supabase")
    else:
        logger.warning("⚠️  Usando modo simple (sin base de datos)")
    
    # Crear la aplicación de Telegram
    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
    
    # Añadir manejadores de comandos
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("verificar", verificar))
    application.add_handler(CommandHandler("menu", menu))
    application.add_handler(CommandHandler("ayuda", ayuda))
    application.add_handler(CommandHandler("empresas", empresas))
    
    # Manejador para comandos desconocidos
    application.add_handler(MessageHandler(filters.COMMAND, desconocido))
    
    # Iniciar el bot
    logger.info("🤖🤖 Bot iniciado correctamente")
    
    # Para producción, usa polling con manejo de errores
    try:
        application.run_polling(
            allowed_updates=Update.ALL_TYPES,
            drop_pending_updates=True
        )
    except Exception as e:
        logger.error(f"❌ Error fatal: {e}")
        # En producción, el sistema reiniciará automáticamente

if __name__ == '__main__':
    main()