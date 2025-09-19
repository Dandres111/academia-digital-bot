
import sqlite3
import os
import re
import unicodedata
import requests
from datetime import datetime
from twilio.rest import Client

class Services:
    def __init__(self):
        # Credenciales Twilio
        self.TWILIO_ACCOUNT_SID = "AC6b7321ca8168b24ed7bc5d5dedf9f575"
        self.TWILIO_AUTH_TOKEN = "51e024b05a09f92128ea127b6c1c4c10"
        self.TWILIO_WHATSAPP_NUMBER = "whatsapp:+14155238886"
        
        # URLs
        self.QR_URL = "https://i.ibb.co/tM0gdDyz/QR.jpg"

        
        # Inicializar BD
        self.init_db()
    
    def limpiar_texto(self, texto):
        """Normaliza texto: quita tildes, pasa a minúsculas, elimina caracteres no alfanuméricos (salvo espacios)."""
        if not texto:
            return ""
        texto = ''.join(
            c for c in unicodedata.normalize('NFD', texto)
            if unicodedata.category(c) != 'Mn'
        )
        texto = texto.lower().strip()
        texto = re.sub(r'[^a-z0-9\s]', '', texto)
        texto = re.sub(r'\s+', ' ', texto)
        return texto

    def matches_keyword(self, entrada, keywords):
        """Devuelve True si alguna palabra clave aparece como palabra completa dentro de entrada."""
        if not entrada:
            return False
        entrada_norm = self.limpiar_texto(entrada)
        escaped = [re.escape(self.limpiar_texto(k)) for k in keywords if k is not None and k != ""]
        if not escaped:
            return False
        pattern = r'\b(?:' + '|'.join(escaped) + r')\b'
        return re.search(pattern, entrada_norm) is not None

    def enviar_whatsapp(self, numero, texto, media_url=None):
        client = Client(self.TWILIO_ACCOUNT_SID, self.TWILIO_AUTH_TOKEN)
        message = {
            "from_": self.TWILIO_WHATSAPP_NUMBER,
            "to": numero,
            "body": texto
        }
        if media_url:
            message["media_url"] = [media_url]

        client.messages.create(**message)


    def init_db(self):
        """Crea las tablas necesarias si no existen"""
        conn = sqlite3.connect('chatbot.db')
        c = conn.cursor()
        c.execute('''
            CREATE TABLE IF NOT EXISTS mensajes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                numero TEXT,
                mensaje_recibido TEXT,
                respuesta_enviada TEXT,
                fecha_hora TEXT
            )
        ''')
        c.execute('''
            CREATE TABLE IF NOT EXISTS usuarios (
                numero TEXT PRIMARY KEY,
                estado TEXT,
                nombre TEXT,
                curso TEXT
            )
        ''')
        c.execute('''
            CREATE TABLE IF NOT EXISTS pagos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                numero TEXT,
                nombre TEXT,
                imagen TEXT,
                estado TEXT DEFAULT 'pendiente',
                curso TEXT,
                fecha_hora TEXT
            )
        ''')
        
        # Migración: agregar columna curso si no existe en usuarios
        try:
            c.execute("ALTER TABLE usuarios ADD COLUMN curso TEXT")
            print("✅ Columna 'curso' agregada a tabla usuarios")
        except sqlite3.OperationalError as e:
            if "duplicate column name" in str(e).lower():
                print("✅ Columna 'curso' ya existe en tabla usuarios")
            else:
                print(f"⚠️ Error al agregar columna curso: {e}")
        
        # Migración: agregar columna curso si no existe en pagos
        try:
            c.execute("ALTER TABLE pagos ADD COLUMN curso TEXT")
            print("✅ Columna 'curso' agregada a tabla pagos")
        except sqlite3.OperationalError as e:
            if "duplicate column name" in str(e).lower():
                print("✅ Columna 'curso' ya existe en tabla pagos")
            else:
                print(f"⚠️ Error al agregar columna curso: {e}")
        
        conn.commit()
        conn.close()

    def get_user_state(self, numero):
        """Obtiene el estado, nombre y curso del usuario"""
        conn = sqlite3.connect('chatbot.db')
        c = conn.cursor()
        c.execute("SELECT estado, nombre, curso FROM usuarios WHERE numero = ?", (numero,))
        result = c.fetchone()
        conn.close()
        if result:
            # Asegurar que tenemos 3 valores (estado, nombre, curso)
            estado = result[0] if len(result) > 0 else None
            nombre = result[1] if len(result) > 1 else None
            curso = result[2] if len(result) > 2 else None
            return (estado, nombre, curso)
        return (None, None, None)

    def set_user_state(self, numero, estado, nombre=None, curso=None):
        """Actualiza o inserta estado/nombre/curso del usuario"""
        conn = sqlite3.connect('chatbot.db')
        c = conn.cursor()
        if nombre is not None and curso is not None:
            c.execute("""
                INSERT INTO usuarios (numero, estado, nombre, curso)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(numero) DO UPDATE SET estado=excluded.estado, nombre=excluded.nombre, curso=excluded.curso
            """, (numero, estado, nombre, curso))
        elif nombre is not None:
            c.execute("""
                INSERT INTO usuarios (numero, estado, nombre)
                VALUES (?, ?, ?)
                ON CONFLICT(numero) DO UPDATE SET estado=excluded.estado, nombre=excluded.nombre
            """, (numero, estado, nombre))
        elif curso is not None:
            c.execute("""
                INSERT INTO usuarios (numero, estado, curso)
                VALUES (?, ?, ?)
                ON CONFLICT(numero) DO UPDATE SET estado=excluded.estado, curso=excluded.curso
            """, (numero, estado, curso))
        else:
            c.execute("""
                INSERT INTO usuarios (numero, estado)
                VALUES (?, ?)
                ON CONFLICT(numero) DO UPDATE SET estado=excluded.estado
            """, (numero, estado))
        conn.commit()
        conn.close()

    def guardar_historial(self, numero, recibido, enviado):
        conn = sqlite3.connect('chatbot.db')
        c = conn.cursor()
        c.execute("INSERT INTO mensajes (numero, mensaje_recibido, respuesta_enviada, fecha_hora) VALUES (?, ?, ?, ?)",
                  (numero, recibido, enviado, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        conn.commit()
        conn.close()

    def guardar_comprobante(self, numero, nombre, media_url, curso):
        """Descarga y guarda la imagen en static/comprobantes, registra en BD."""
        safe_num = re.sub(r'\D+', '', numero)
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        filename = f"whatsapp{safe_num}_{timestamp}.jpg"
        folder = os.path.join('static', 'comprobantes')
        filepath = os.path.join(folder, filename)
        try:
            response = requests.get(
                media_url,
                auth=(self.TWILIO_ACCOUNT_SID, self.TWILIO_AUTH_TOKEN),
                timeout=15
            )
            response.raise_for_status()
            os.makedirs(folder, exist_ok=True)
            with open(filepath, 'wb') as f:
                f.write(response.content)

            conn = sqlite3.connect('chatbot.db')
            c = conn.cursor()
            c.execute("""
                INSERT INTO pagos (numero, nombre, imagen, estado, curso, fecha_hora)
                VALUES (?, ?, ?, 'pendiente', ?, ?)
            """, (numero, nombre or 'Sin Nombre', filename, curso or 'sin_curso', datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
            conn.commit()
            conn.close()

            print(f"✅ Imagen guardada: {filename} ({len(response.content)} bytes)")
            return filename
        except Exception as e:
            print(f"❌ Error al guardar comprobante: {e}")
            return None
