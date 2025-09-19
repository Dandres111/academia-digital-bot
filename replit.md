# ChatBot WhatsApp - Sistema de Ventas de Cursos

## Resumen del Proyecto
Un chatbot de WhatsApp desarrollado en Flask que automatiza la venta de cursos online. Permite a los usuarios interactuar conversacionalmente para conocer detalles de los cursos, realizar inscripciones y enviar comprobantes de pago. Incluye panel de administración para gestionar pagos.

## Fecha de Estado Actual
13 de Septiembre de 2025

## Arquitectura del Proyecto

### Componentes Principales

1. **main.py**: Aplicación Flask principal
   - Maneja webhook de WhatsApp (/whatsapp)
   - Panel de administración (/admin)
   - Endpoints para aprobar/rechazar pagos
   - Corriendo en puerto 3000

2. **services.py**: Clase de servicios centrales
   - Gestión de base de datos SQLite (chatbot.db)
   - Integración con API de Twilio
   - Utilidades de texto (limpieza, matching de keywords)
   - Manejo de estados de usuario

3. **conversation_manager.py**: Orquestador de conversaciones
   - Detecta cursos por palabras clave
   - Delega flujo a módulos específicos de cursos
   - Maneja comandos globales (menu, asesor)

4. **cursos/**: Módulos específicos por curso
   - `melamina.py`: Curso de carpintería y muebles
   - `futbol.py`: Curso de entrenamiento deportivo  
   - `derecho.py`: Curso de fundamentos jurídicos
   - Cada módulo maneja su flujo conversacional completo

### Base de Datos (SQLite)
- **mensajes**: Historial de conversaciones
- **usuarios**: Estados y datos de usuarios
- **pagos**: Comprobantes y estados de pagos

### Panel de Administración
- **templates/admin.html**: Interfaz web para revisar pagos
- **static/css/style.css**: Estilos del panel
- **static/comprobantes/**: Imágenes de comprobantes subidas

## Flujos de Conversación

### Flujo Principal
1. Usuario inicia conversación → Mensaje de bienvenida
2. Selección de curso por palabras clave → Delegación al módulo específico
3. Captura de nombre → Presentación del curso
4. Proceso de inscripción → Envío de QR de pago
5. Recepción de comprobante → Validación manual
6. Aprobación/rechazo → Notificación automática

### Estados Manejados
- `seleccionar_curso`: Esperando elección de curso
- `pedir_nombre`: Capturando nombre del usuario
- `mostrar_curso`: Presentando detalles del curso
- `inscripcion`: Proceso de pago activo
- `asesor`: Transferencia a atención humana

### Comandos Globales
- `menu/inicio`: Reinicia conversación
- `asesor`: Conecta con atención humana

## Cursos Implementados

### 1. Melamina (Carpintería)
- Precio: $47 USD
- Enfoque: Creación de muebles profesionales
- Incluye: Videos, plantillas, certificado, comunidad

### 2. Fútbol
- Precio: $47 USD
- Enfoque: Técnicas y estrategias deportivas
- Incluye: Videos, rutinas, certificado, comunidad

### 3. Derecho
- Precio: $47 USD
- Enfoque: Fundamentos jurídicos
- Incluye: Videos, plantillas legales, certificado, comunidad

## Configuración Técnica

### Dependencias
- Flask 3.1.2+
- Twilio 9.7.1+
- Requests 2.32.5+

### Variables de Entorno Necesarias
- Credenciales Twilio hardcodeadas en services.py
- QR de pago: https://i.ibb.co/tM0gdDyz/QR.jpg

### Workflow Activo
- Nombre: "ChatBot WhatsApp"
- Comando: `python main.py`
- Puerto: 3000
- Estado: RUNNING

## Funcionalidades Administrativas

### Panel Web (/admin)
- Lista de pagos pendientes/aprobados/rechazados
- Visualización de comprobantes con modal ampliado
- Botones de aprobación/rechazo con confirmación
- Notificación automática por WhatsApp tras decisión

### Gestión de Estados
- Seguimiento individual por número de WhatsApp
- Persistencia de nombre y curso seleccionado
- Historial completo de mensajes

## Cambios Recientes
- 13/09/2025: Puerto configurado en 3000 según preferencias del usuario
- Workflow configurado y funcionando correctamente

## Próximas Mejoras Sugeridas
- Implementar variables de entorno para credenciales Twilio
- Añadir validación de formato de comprobantes
- Implementar métricas de conversión por curso
- Sistema de seguimiento post-venta