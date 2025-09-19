def iniciar_curso(services, from_number):
    """Inicia el flujo del curso de melamina"""
    respuesta = (
        "🪵 ¡Excelente elección! El **Curso Completo de Melamina**.\n\n"
        "Antes de contarte todo lo que incluye, cuéntame: **¿Cómo te llamas?** ✍️"
    )
    services.set_user_state(from_number, "pedir_nombre")
    return respuesta


def manejar_flujo(services,
                  from_number,
                  raw_body,
                  entrada,
                  estado_actual,
                  nombre_guardado,
                  media_url=None,
                  media_type=''):
    """Maneja todo el flujo conversacional del curso de melamina"""

    # Si viene del curso_iniciado, redirigir al inicio del flujo
    if estado_actual == "curso_iniciado":
        respuesta = (
            "🪵 ¡Excelente elección! El **Curso Completo de Melamina**.\n\n"
            "Antes de contarte todo lo que incluye, cuéntame: **¿Cómo te llamas?** ✍️"
        )
        services.set_user_state(from_number, "pedir_nombre", curso="melamina")
        services.guardar_historial(from_number, raw_body, respuesta)
        return respuesta

    # MANEJO DE MULTIMEDIA
    if media_url and 'image' in media_type:
        if estado_actual == "inscripcion":
            filename = services.guardar_comprobante(from_number,
                                                    nombre_guardado, media_url,
                                                    "melamina")
            if filename:
                respuesta = (
                    "🕒 Hemos recibido tu comprobante de pago.\n"
                    "Estamos verificando los datos para enviarte tu acceso. ✅\n\n"
                    "Gracias por tu paciencia, falta muy poco.")
            else:
                respuesta = "❌ Ocurrió un error al descargar tu imagen. Inténtalo de nuevo."
            services.guardar_historial(from_number, '[Imagen comprobante]',
                                       respuesta)
            return respuesta
        else:
            respuesta = (
                "📌 He recibido una imagen, pero solo acepto comprobantes durante la inscripción.\n"
                "Si deseas inscribirte escribe *menu*.")
            services.guardar_historial(from_number, '[Imagen fuera de turno]',
                                       respuesta)
            return respuesta

    # FLUJO DE TEXTO

    # Pedimos y guardamos nombre
    if estado_actual == "pedir_nombre":
        nombre = raw_body.strip()
        if not nombre:
            respuesta = "❓ No pude leer tu nombre. Por favor escribe tu nombre completo."
            services.guardar_historial(from_number, raw_body, respuesta)
            return respuesta
        nombre_formateado = ' '.join(w.capitalize() for w in nombre.split())
        respuesta = (
            f"¡Genial conocerte, {nombre_formateado}! 😄✨\n\n"
            "Te cuento… Nuestro **Curso de Melamina** está diseñado para que, incluso si nunca has trabajado con este material, puedas **aprender desde cero y crear muebles profesionales** en muy poco tiempo.\n\n"
            "Lo mejor: está todo explicado paso a paso, con ejemplos reales y materiales descargables.\n\n"
            "👉 ¿Quieres que te muestre todo lo que aprenderás?\n"
            "1️⃣ Sí, muéstrame todo\n2️⃣ No, gracias\n3️⃣ Quiero hablar con un asesor"
        )
        services.set_user_state(from_number, "presentacion", nombre_formateado,
                                "melamina")
        services.guardar_historial(from_number, raw_body, respuesta)
        return respuesta

    # Presentación del curso
    if estado_actual == "presentacion":
        if services.matches_keyword(entrada, ["1", "si", "sí"]):
            respuesta = (
                "📚 Esto es lo que recibirás al obtener el curso:\n\n"
                "✅ Técnicas fáciles y avanzadas para trabajar melamina como un profesional.\n"
                "✅ Guías para cortar, ensamblar y dar acabados perfectos.\n"
                "✅ Diseños y plantillas descargables para muebles y decoración.\n"
                "✅ Tips y trucos de expertos que no se encuentran en YouTube.\n"
                "✅ Acceso a grupo privado para resolver dudas y compartir proyectos.\n"
                "✅ Certificado digital al completar el curso.\n\n"
                "🔥 Todo en un solo paquete, para que aprendas a tu ritmo y sin pagar mensualidades.\n\n"
                "👉 ¿Te muestro el precio especial de hoy?\n"
                "1️⃣ Sí, quiero verlo\n2️⃣ Hablar con asesor\n3️⃣ Volver al inicio"
            )
            services.set_user_state(from_number, "detalles", nombre_guardado,
                                    "melamina")
            services.guardar_historial(from_number, raw_body, respuesta)
            return respuesta
        elif services.matches_keyword(entrada, ["2", "no"]):
            respuesta = "👌 ¡Entendido! Si más adelante te interesa, escribe *menu* para comenzar de nuevo."
            services.set_user_state(from_number, "finalizado", nombre_guardado,
                                    "melamina")
            services.guardar_historial(from_number, raw_body, respuesta)
            return respuesta
        elif services.matches_keyword(entrada, ["3", "asesor"]):
            respuesta = "🙋‍♂️ Un asesor humano te responderá en breve."
            services.set_user_state(from_number, "asesor")
            services.guardar_historial(from_number, raw_body, respuesta)
            return respuesta
        else:
            respuesta = "❓ No entendí tu respuesta. Por favor elige: 1️⃣ Sí | 2️⃣ No | 3️⃣ Asesor"
            services.guardar_historial(from_number, raw_body, respuesta)
            return respuesta

    # Detalles / llamada a precio
    if estado_actual == "detalles":
        if services.matches_keyword(entrada, ["1", "precio", "si"]):
            respuesta = (
                "💰 Precio regular: **125 Bs.**\n"
                "🎉 **Oferta relámpago de hoy:** 80% de descuento.\n\n"
                "💳 Solo pagas **25 Bs.** y te llevas el curso completo para siempre.\n\n"
                "📦 Al confirmar tu pago, recibirás un enlace privado con todo el contenido: videos, plantillas y certificado.\n\n"
                f"{nombre_guardado or ''}, ¿quieres aprovechar esta promoción y comprarlo ahora?\n"
                "1️⃣ Sí, quiero comprarlo\n2️⃣ Hablar con asesor\n3️⃣ Volver al inicio"
            )
            services.set_user_state(from_number, "precio", nombre_guardado,
                                    "melamina")
            services.guardar_historial(from_number, raw_body, respuesta)
            return respuesta
        elif services.matches_keyword(entrada, ["2", "asesor"]):
            respuesta = "🙋‍♂️ Un asesor humano te responderá en breve."
            services.set_user_state(from_number, "asesor")
            services.guardar_historial(from_number, raw_body, respuesta)
            return respuesta
        elif services.matches_keyword(entrada, ["3", "menu", "inicio"]):
            respuesta = "🔄 Volviendo al inicio...\n\n👋 ¿Cómo te llamas? ✍️"
            services.set_user_state(from_number, "pedir_nombre")
            services.guardar_historial(from_number, raw_body, respuesta)
            return respuesta
        else:
            respuesta = "❓ No entendí tu respuesta. Elige: 1️⃣ Ver precio | 2️⃣ Asesor | 3️⃣ Inicio"
            services.guardar_historial(from_number, raw_body, respuesta)
            return respuesta

    # Precio -> QR y pasos
    if estado_actual == "precio":
        if services.matches_keyword(
                entrada, ["1", "inscribirme", "quiero comprarlo", "si"]):
            # Retornamos lista de mensajes para envío secuencial
            return [
                ("🎉 ¡Excelente elección!\n\n"
                 "Para completar tu compra, realiza el pago escaneando este QR:\n\n"
                 "✅ Pasos rápidos:\n"
                 "1. Abre tu app de banca móvil.\n"
                 "2. Escanea el código QR.\n"
                 "3. Paga **25 Bs.**\n"
                 "4. Envía el comprobante por este chat."),
                ("media", services.QR_URL),
                ("📌 Cuando completes el pago, por favor envía una foto o captura de tu comprobante aquí mismo.\n\n"
                 "En cuanto lo confirmemos, te enviaremos tu enlace privado para acceder al curso."
                 )
            ]
        elif services.matches_keyword(entrada, ["2", "asesor"]):
            respuesta = "🙋‍♂️ Un asesor humano te responderá en breve."
            services.set_user_state(from_number, "asesor")
            services.guardar_historial(from_number, raw_body, respuesta)
            return respuesta
        elif services.matches_keyword(entrada, ["3", "menu", "inicio"]):
            respuesta = "🔄 Volviendo al inicio...\n\n👋 ¿Cómo te llamas? ✍️"
            services.set_user_state(from_number, "pedir_nombre")
            services.guardar_historial(from_number, raw_body, respuesta)
            return respuesta
        else:
            respuesta = "❓ No entendí. Opciones: 1️⃣ Comprar | 2️⃣ Asesor | 3️⃣ Inicio"
            services.guardar_historial(from_number, raw_body, respuesta)
            return respuesta

    # Inscripción: pedimos comprobante
    if estado_actual == "inscripcion":
        respuesta = (
            "✅ Si ya realizaste el pago, envíame el comprobante (imagen).\n\n"
            "📌 Una vez validado, te enviaremos el enlace privado para acceder al curso."
        )
        services.guardar_historial(from_number, raw_body, respuesta)
        return respuesta

    # Caso por defecto del curso
    respuesta = "❓ No entendí tu mensaje. Escribe *menu* para reiniciar o *asesor* para hablar con un humano."
    services.guardar_historial(from_number, raw_body, respuesta)
    return respuesta
