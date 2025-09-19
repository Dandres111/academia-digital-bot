#!/usr/bin/env python3
from flask import Flask, request, render_template
from twilio.twiml.messaging_response import MessagingResponse
import sqlite3
import os
from services import Services
from conversation_manager import ConversationManager

# ============================================
# FLASK APP
# ============================================
app = Flask(__name__)

# Inicializar servicios y manager
services = Services()
conversation_manager = ConversationManager(services)

@app.route('/')
def home():
    return '✅ Servidor Flask funcionando correctamente.'

@app.route('/admin')
def admin_panel():
    conn = sqlite3.connect('chatbot.db')
    c = conn.cursor()
    pagos_brutos = c.execute(
        "SELECT id, nombre, numero, imagen, estado, curso, fecha_hora FROM pagos ORDER BY fecha_hora DESC"
    ).fetchall()
    conn.close()

    pagos = []
    for p in pagos_brutos:
        img_file = p[3]
        img_path = os.path.join('static', 'comprobantes', img_file) if img_file else None
        pagos.append({
            'id': p[0],
            'nombre': p[1],
            'numero': p[2],
            'imagen': img_file if img_file and img_path and os.path.exists(img_path) else None,
            'estado': p[4],
            'curso': p[5] or 'sin_curso',
            'fecha': p[6]
        })
    return render_template('admin.html', pagos=pagos)

@app.route('/aprobar/<int:pago_id>')
def aprobar_pago(pago_id):
    conn = sqlite3.connect('chatbot.db')
    c = conn.cursor()
    c.execute("SELECT numero, nombre, curso FROM pagos WHERE id=?", (pago_id,))
    pago = c.fetchone()
    if pago:
        numero, nombre, curso = pago
        c.execute("UPDATE pagos SET estado='aprobado' WHERE id=?", (pago_id,))
        conn.commit()

        # Mensaje personalizado por curso
        if curso == "melamina":
            mensaje_aprobacion = (
                f"🎉 ¡Felicitaciones, {nombre}! 🥳🎊\n\n"
                "Tu compra del *Curso Completo de Melamina* ha sido confirmada con éxito.\n\n"
                "Ahora tienes acceso inmediato a:\n"
                "📽️ Videos paso a paso con técnicas profesionales.\n"
                "📄 Plantillas y materiales exclusivos listos para descargar.\n"
                "📜 Certificado digital de finalización.\n"
                "💬 Acceso a comunidad privada para resolver dudas y compartir avances.\n\n"
                "🔗 Aquí está tu enlace privado de acceso:\n"
                "https://drive.google.com/drive/folders/1LlycsmF_Y-eBsAmkheujfcqbygBFXuYY?usp=sharing\n\n"
                "🚀 Disfruta aprendiendo y creando — este curso es tuyo para siempre. ¡Gracias por confiar en nosotros! 🙌✨"
            )
        elif curso == "futbol":
            mensaje_aprobacion = (
                f"🎉 ¡Felicitaciones, {nombre}! ⚽🎊\n\n"
                "Tu compra del *Curso Completo de Fútbol* ha sido confirmada con éxito.\n\n"
                "Ahora tienes acceso inmediato a:\n"
                "📽️ Videos paso a paso con técnicas y estrategias profesionales.\n"
                "🏃‍♂️ Rutinas de entrenamiento específicas para futbolistas.\n"
                "📜 Certificado digital de finalización.\n"
                "💬 Acceso a comunidad privada para resolver dudas y compartir progreso.\n\n"
                "🔗 Aquí está tu enlace privado de acceso:\n"
                "https://drive.google.com/drive/folders/1LlycsmF_Y-eBsAmkheujfcqbygBFXuYY?usp=sharing\n\n"
                "⚽ ¡Entrena duro y alcanza tu máximo potencial! ¡Gracias por confiar en nosotros! 🙌✨"
            )
        elif curso == "derecho":
            mensaje_aprobacion = (
                f"🎉 ¡Felicitaciones, {nombre}! ⚖️🎊\n\n"
                "Tu compra del *Curso Completo de Derecho* ha sido confirmada con éxito.\n\n"
                "Ahora tienes acceso inmediato a:\n"
                "📽️ Videos paso a paso con fundamentos jurídicos.\n"
                "📄 Plantillas de documentos legales y contratos.\n"
                "📜 Certificado digital de finalización.\n"
                "💬 Acceso a comunidad privada para resolver dudas jurídicas.\n\n"
                "🔗 Aquí está tu enlace privado de acceso:\n"
                "https://drive.google.com/drive/folders/1LlycsmF_Y-eBsAmkheujfcqbygBFXuYY?usp=sharing\n\n"
                "⚖️ ¡Domina el derecho y defiende la justicia! ¡Gracias por confiar en nosotros! 🙌✨"
            )
        else:
            mensaje_aprobacion = (
                f"🎉 ¡Felicitaciones, {nombre}! Tu compra ha sido confirmada.\n\n"
                "🔗 Aquí está tu enlace de acceso:\n"
                "https://drive.google.com/drive/folders/1LlycsmF_Y-eBsAmkheujfcqbygBFXuYY?usp=sharing\n\n"
                "¡Gracias por confiar en nosotros! 🙌"
            )

        services.enviar_whatsapp(numero, mensaje_aprobacion)
    conn.close()
    return "Pago aprobado y notificado ✅ <a href='/admin'>Volver</a>"

@app.route('/rechazar/<int:pago_id>')
def rechazar_pago(pago_id):
    conn = sqlite3.connect('chatbot.db')
    c = conn.cursor()
    c.execute("SELECT numero, nombre FROM pagos WHERE id=?", (pago_id,))
    pago = c.fetchone()
    if pago:
        numero, nombre = pago
        c.execute("UPDATE pagos SET estado='rechazado' WHERE id=?", (pago_id,))
        conn.commit()
        services.enviar_whatsapp(numero, f"❌ {nombre}, tu comprobante no fue válido. Por favor verifica e intenta nuevamente.")
    conn.close()
    return "Pago rechazado y notificado ❌ <a href='/admin'>Volver</a>"

@app.route('/whatsapp', methods=['POST'])
def whatsapp():
    # Datos del mensaje
    raw_body = request.values.get('Body', '') or ''
    incoming_msg = raw_body.strip()
    entrada = services.limpiar_texto(incoming_msg)

    from_number = request.values.get('From', '')
    media_url = request.values.get('MediaUrl0', None)
    media_type = request.values.get('MediaContentType0', '') or ''

    resp = MessagingResponse()

    # Delegar todo al conversation_manager
    resultado = conversation_manager.handle_message(
        from_number, raw_body, entrada, media_url or "", media_type
    )

    # Si el resultado es una lista (múltiples mensajes), enviarlos secuencialmente
    if isinstance(resultado, list):
        # Solo establecer estado de inscripción cuando realmente se envíe el QR de pago
        # La lógica de estado debe manejarse desde los módulos de curso, no aquí
        current_state, nombre_actual, curso_actual = services.get_user_state(from_number)
        
        # Solo configurar estado "inscripcion" si el usuario realmente está en el flujo de pago
        # (cuando se incluye media QR en la respuesta)
        tiene_qr = any(isinstance(item, tuple) and len(item) == 2 and item[0] == "media" for item in resultado)
        if tiene_qr and current_state == "precio":
            services.set_user_state(from_number, "inscripcion", nombre_actual, curso_actual)

        for item in resultado:
            if isinstance(item, tuple) and len(item) == 2 and item[0] == "media":
                # Mandar imagen real (tu QR en este caso)
                msg = resp.message("Aquí tienes tu comprobante 📎")
                msg.media("https://i.ibb.co/tM0gdDyz/QR.jpg")
            else:
                resp.message(item)
    else:
        # Mensaje único
        resp.message(resultado)

    return str(resp)

if __name__ == '__main__':
    # En producción cambia debug=False
    app.run(host='0.0.0.0', port=3000, debug=True)