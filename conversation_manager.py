
from typing import Optional
from services import Services
import cursos.melamina as melamina
import cursos.futbol as futbol
import cursos.derecho as derecho

class ConversationManager:
    """
    Orquesta:
    - Detecta curso por keywords (un método por curso).
    - Guarda curso elegido en BD.
    - Delegación del flujo (texto y media) al módulo del curso.
    - Maneja comandos globales (menu/inicio, asesor).
    """

    def __init__(self, services: Services):
        self.sv = services
        # Registro de cursos: nombre -> módulo
        self.courses = {
            "melamina": melamina,
            "futbol": futbol,
            "derecho": derecho,
            # "libros": libros,
            # "ventas": ventas,
        }

    # ---------- Detección por curso ----------
    def detect_melamina(self, entrada: str) -> bool:
        keywords = [
            "melamina", "mueble", "muebles", "tablero", "carpinteria", "carpintería",
            "melamine", "melam", "corte melamina", "curso melamina"
        ]
        return self.sv.matches_keyword(entrada, keywords)

    def detect_futbol(self, entrada: str) -> bool:
        keywords = ["futbol", "fútbol", "balon", "balón", "soccer", "liga", "entrenamiento futbol"]
        return self.sv.matches_keyword(entrada, keywords)

    def detect_derecho(self, entrada: str) -> bool:
        keywords = ["derecho", "abogacia", "abogacía", "leyes", "constitucion", "constitución"]
        return self.sv.matches_keyword(entrada, keywords)

    def detect_course(self, entrada: str) -> Optional[str]:
        # Orden de prioridad. Agrega aquí tus otros detectores.
        if self.detect_melamina(entrada): return "melamina"
        if self.detect_futbol(entrada):   return "futbol"
        if self.detect_derecho(entrada):  return "derecho"
        return None

    def handle_message(self, from_number: str, raw_body: str, entrada: str, media_url: Optional[str] = None, media_type: str = ''):
        """Punto de entrada principal para todos los mensajes"""
        
        # Obtener estado actual
        estado_actual, nombre_guardado, curso_guardado = self.sv.get_user_state(from_number)
        
        # COMANDOS GLOBALES (siempre disponibles)
        if self.sv.matches_keyword(entrada, ["menu", "inicio"]):
            respuesta = self._mensaje_bienvenida()
            self.sv.set_user_state(from_number, "seleccionar_curso")
            self.sv.guardar_historial(from_number, raw_body, respuesta)
            return respuesta

        if self.sv.matches_keyword(entrada, ["asesor"]):
            respuesta = (
                "🤝 Te pondremos en contacto con un asesor humano.\n"
                "En breve alguien del equipo te responderá.\n\n"
                "Si deseas volver al menú del chatbot, escribe *menu*."
            )
            self.sv.set_user_state(from_number, "asesor")
            self.sv.guardar_historial(from_number, raw_body, respuesta)
            return respuesta

        # Si no hay estado, primero intentar detectar curso en el primer mensaje
        if estado_actual is None:
            curso_detectado = self.detect_course(entrada)
            if curso_detectado and curso_detectado in self.courses:
                # Curso detectado en primer mensaje - iniciar flujo directamente
                self.sv.set_user_state(from_number, "curso_iniciado", curso=curso_detectado)
                respuesta = self.courses[curso_detectado].iniciar_curso(self.sv, from_number)
                self.sv.guardar_historial(from_number, raw_body, respuesta)
                return respuesta
            else:
                # No se detectó curso válido - mostrar bienvenida
                respuesta = self._mensaje_bienvenida()
                self.sv.set_user_state(from_number, "seleccionar_curso")
                self.sv.guardar_historial(from_number, raw_body, respuesta)
                return respuesta

        # Estado: seleccionar curso
        if estado_actual == "seleccionar_curso":
            curso_detectado = self.detect_course(entrada)
            if curso_detectado:
                if curso_detectado in self.courses:
                    # Guardar curso y delegar
                    self.sv.set_user_state(from_number, "curso_iniciado", curso=curso_detectado)
                    respuesta = self.courses[curso_detectado].iniciar_curso(self.sv, from_number)
                    self.sv.guardar_historial(from_number, raw_body, respuesta)
                    return respuesta
                else:
                    respuesta = f"📚 El curso de {curso_detectado} estará disponible próximamente.\n\nEscribe *menu* para ver otras opciones."
                    self.sv.guardar_historial(from_number, raw_body, respuesta)
                    return respuesta
            else:
                respuesta = (
                    "❓ No logré identificar el curso que te interesa.\n\n"
                    "Por favor menciona específicamente:\n"
                    "🔸 *Melamina* - Para carpintería y muebles\n"
                    "🔸 *Fútbol* - Para entrenamiento deportivo\n"
                    "🔸 *Derecho* - Para ciencias jurídicas\n\n"
                    "O escribe *asesor* para hablar con una persona."
                )
                self.sv.guardar_historial(from_number, raw_body, respuesta)
                return respuesta

        # Estado: asesor
        if estado_actual == "asesor":
            respuesta = "🙋‍♂️ Un asesor humano te responderá en breve. Escribe *menu* si deseas volver al chatbot."
            self.sv.guardar_historial(from_number, raw_body, respuesta)
            return respuesta

        # ANTES de delegar al curso guardado, verificar si quiere un curso DIFERENTE
        curso_detectado_nuevo = self.detect_course(entrada)
        if curso_detectado_nuevo and curso_detectado_nuevo in self.courses:
            # Usuario quiere un curso diferente - reiniciar flujo con el nuevo curso
            if curso_detectado_nuevo != curso_guardado:
                self.sv.set_user_state(from_number, "curso_iniciado", curso=curso_detectado_nuevo)
                respuesta = self.courses[curso_detectado_nuevo].iniciar_curso(self.sv, from_number)
                self.sv.guardar_historial(from_number, raw_body, respuesta)
                return respuesta

        # Si ya está en un curso y no detectó curso nuevo, delegar al módulo correspondiente
        if curso_guardado and curso_guardado in self.courses:
            return self.courses[curso_guardado].manejar_flujo(
                self.sv, from_number, raw_body, entrada, estado_actual, nombre_guardado, media_url, media_type
            )

        # Caso por defecto
        respuesta = "❓ No entendí tu mensaje. Escribe *menu* para reiniciar o *asesor* para hablar con un humano."
        self.sv.guardar_historial(from_number, raw_body, respuesta)
        return respuesta

    def _mensaje_bienvenida(self):
        return (
            "👋 ¡Hola! Bienvenido/a a nuestros **Cursos Online**.\n\n"
            "📚 Tenemos diferentes cursos disponibles:\n"
            "🔸 *Melamina* - Aprende carpintería y creación de muebles\n"
            "🔸 *Fútbol* - Entrenamiento y técnicas deportivas\n"
            "🔸 *Derecho* - Fundamentos jurídicos\n\n"
            "👉 **¿Qué curso te interesa?**\n"
            "Solo menciona el nombre del curso o escribe *asesor* para hablar con una persona."
        )
