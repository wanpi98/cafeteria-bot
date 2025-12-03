import os
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")

print("🔍 Verificando configuración...")
print(f"Token: {'✅' if TOKEN else '❌'} {'Encontrado' if TOKEN else 'No encontrado'}")
print(f"Longitud del token: {len(TOKEN) if TOKEN else 0} caracteres")

if TOKEN:
    print(f"Primeros 10 caracteres: {TOKEN[:10]}...")