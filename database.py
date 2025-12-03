import os
import logging
from supabase import create_client
from config import SUPABASE_URL, SUPABASE_KEY

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self):
        self.client = None
        self.connected = False
        
        if SUPABASE_URL and SUPABASE_KEY:
            try:
                self.client = create_client(SUPABASE_URL, SUPABASE_KEY)
                logger.info("✅ Cliente Supabase inicializado")
                self.connected = True
                
                # Probar conexión
                self.test_connection()
                
            except Exception as e:
                logger.error(f"❌ Error conectando a Supabase: {e}")
                self.connected = False
        else:
            logger.error("❌ Faltan credenciales de Supabase")
    
    def test_connection(self):
        """Prueba la conexión a Supabase"""
        try:
            # Intentar una consulta simple
            response = self.client.table('usuarios').select('*').limit(1).execute()
            logger.info("✅ Conexión a Supabase verificada")
            return True
        except Exception as e:
            logger.error(f"❌ Error en prueba de conexión: {e}")
            self.connected = False
            return False
    
    def get_user(self, telegram_id):
        """Obtiene un usuario por Telegram ID"""
        if not self.connected:
            return None
            
        try:
            response = self.client.table('usuarios')\
                .select('*')\
                .eq('telegram_id', telegram_id)\
                .execute()
            
            if response.data:
                return response.data[0]
            return None
        except Exception as e:
            logger.error(f"❌ Error obteniendo usuario: {e}")
            return None
    
    def create_user(self, user_data):
        """Crea un nuevo usuario"""
        if not self.connected:
            return None
            
        try:
            response = self.client.table('usuarios').insert(user_data).execute()
            if response.data:
                return response.data[0]
            return None
        except Exception as e:
            logger.error(f"❌ Error creando usuario: {e}")
            return None
    
    def get_menu_items(self):
        """Obtiene items del menú"""
        if not self.connected:
            return []
            
        try:
            response = self.client.table('menu_items')\
                .select('*')\
                .eq('activo', True)\
                .execute()
            return response.data
        except Exception as e:
            logger.error(f"❌ Error obteniendo menú: {e}")
            return []

# Instancia global
db = DatabaseManager()