import os
import logging
from supabase import create_client, Client
from config import SUPABASE_URL, SUPABASE_KEY

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SimpleDB:
    def __init__(self):
        self.supabase = None
        self.usuarios = {}  # Diccionario simple como respaldo
        self.conectado = False
        
        # Intentar conectar a Supabase
        if SUPABASE_URL and SUPABASE_KEY:
            try:
                self.supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
                logger.info("✅ Cliente Supabase inicializado")
                self.conectado = True
                
                # Probar conexión básica
                try:
                    # Intentar una consulta simple para verificar conexión
                    result = self.supabase.table('usuarios').select('count', count='exact').limit(1).execute()
                    logger.info("✅ Conexión a Supabase verificada correctamente")
                except Exception as e:
                    logger.warning(f"⚠️  Error en prueba de conexión: {e}. Usando modo simple.")
                    self.conectado = False
                    
            except Exception as e:
                logger.error(f"❌ Error al crear cliente Supabase: {e}. Usando modo simple.")
                self.conectado = False
        else:
            logger.warning("⚠️  Variables de Supabase no configuradas. Usando modo simple.")
    
    def verificar_conexion(self):
        """Verifica si hay conexión a la base de datos"""
        return self.conectado
    
    def obtener_usuario(self, telegram_id):
        """Obtiene un usuario por su ID de Telegram"""
        # Primero intentar con Supabase si está conectado
        if self.conectado:
            try:
                response = self.supabase.table('usuarios')\
                    .select('*')\
                    .eq('telegram_id', telegram_id)\
                    .execute()
                
                if response.data and len(response.data) > 0:
                    usuario = response.data[0]
                    logger.info(f"✅ Usuario {usuario.get('nombre_mostrar', 'N/A')} encontrado en BD")
                    return usuario
            except Exception as e:
                logger.warning(f"⚠️  Error al obtener usuario de Supabase: {e}. Usando modo simple.")
        
        # Modo simple (si no hay conexión a BD o falla)
        if telegram_id not in self.usuarios:
            self.usuarios[telegram_id] = {
                'id': f'simple-{telegram_id}',
                'telegram_id': telegram_id,
                'nombre_mostrar': f'Usuario{telegram_id}',
                'rol': 'cliente',
                'verificado': True
            }
            logger.info(f"✅ Usuario {telegram_id} creado en modo simple")
        
        return self.usuarios[telegram_id]
    
    def crear_usuario(self, telegram_id, nombre, rol="cliente"):
        """Crea un nuevo usuario"""
        usuario_data = {
            'telegram_id': telegram_id,
            'nombre_mostrar': nombre,
            'rol': rol,
            'verificado': True
        }
        
        # Intentar crear en Supabase si está conectado
        if self.conectado:
            try:
                response = self.supabase.table('usuarios')\
                    .insert(usuario_data)\
                    .execute()
                
                if response.data and len(response.data) > 0:
                    usuario = response.data[0]
                    logger.info(f"✅ Usuario creado en Supabase: {nombre}")
                    return usuario
            except Exception as e:
                logger.warning(f"⚠️  Error al crear usuario en Supabase: {e}. Usando modo simple.")
        
        # Modo simple
        usuario_data['id'] = f'simple-{telegram_id}'
        self.usuarios[telegram_id] = usuario_data
        logger.info(f"✅ Usuario creado en modo simple: {nombre}")
        return usuario_data
    
    def verificar_superadmin(self, telegram_id):
        """Verifica si el usuario es superadmin"""
        if self.conectado:
            try:
                response = self.supabase.table('superadmins')\
                    .select('*')\
                    .eq('telegram_id', telegram_id)\
                    .execute()
                
                return len(response.data) > 0
            except Exception as e:
                logger.warning(f"⚠️  Error al verificar superadmin: {e}")
                return False
        
        # En modo simple, verificar contra una lista hardcodeada
        superadmins = [123456789]  # Reemplaza con los IDs reales de superadmins
        return telegram_id in superadmins

# Instancia global fácil de usar
db = SimpleDB()