import requests
import os
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")

def test_bot_info():
    """Verifica si el bot existe y está activo"""
    url = f"https://api.telegram.org/bot{TOKEN}/getMe"
    
    try:
        response = requests.get(url, timeout=10)
        print(f"📡 Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Bot encontrado y activo!")
            print(f"🤖 Nombre: {data['result']['first_name']}")
            print(f"🔗 Username: @{data['result']['username']}")
            print(f"🆔 ID: {data['result']['id']}")
            
            # Crea el enlace directo
            username = data['result']['username']
            print(f"🔗 Enlace directo: https://t.me/{username}")
            
        elif response.status_code == 401:
            print("❌ Token inválido o bot revocado")
        else:
            print(f"❌ Error: {response.json()}")
            
    except Exception as e:
        print(f"❌ Error de conexión: {e}")

def test_webhook():
    """Verifica si hay webhook configurado (puede interferir)"""
    url = f"https://api.telegram.org/bot{TOKEN}/getWebhookInfo"
    
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            if data['result']['url']:
                print(f"⚠️  Hay webhook configurado: {data['result']['url']}")
                print("💡 Esto puede interferir con polling. Elimínalo con:")
                print(f"💻 https://api.telegram.org/bot{TOKEN}/deleteWebhook")
            else:
                print("✅ No hay webhook configurado")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    print("🔍 Probando conexión con Telegram API...")
    test_bot_info()
    print("\n🔍 Verificando webhooks...")
    test_webhook()