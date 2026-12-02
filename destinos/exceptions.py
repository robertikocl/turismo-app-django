from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status


def custom_exception_handler(exc, context):
    """
    Manejador global de excepciones de la API.
    Devuelve respuestas JSON estructuradas con código HTTP y mensaje descriptivo,
    evitando exponer detalles internos en errores 500.
    """
    response = exception_handler(exc, context)

    mensajes_por_codigo = {
        400: 'Solicitud inválida. Revisa los datos enviados en el cuerpo JSON.',
        401: 'No autenticado. Debes incluir un token JWT válido en el encabezado Authorization (Bearer).',
        403: 'Acceso denegado. Tu perfil de usuario no tiene permisos para ejecutar esta operación.',
        404: 'Recurso no encontrado en la base de datos.',
        405: 'Método HTTP no permitido en este endpoint.',
        429: 'Límite de solicitudes excedido. Intenta nuevamente en un minuto.',
    }

    if response is not None:
        codigo = response.status_code
        response.data = {
            'error': True,
            'codigo_http': codigo,
            'mensaje': mensajes_por_codigo.get(codigo, 'Ocurrió un error al procesar la solicitud.'),
            'detalles': response.data,
        }
        return response

    return Response(
        {
            'error': True,
            'codigo_http': 500,
            'mensaje': 'Error interno del servidor. Contacta al administrador del sistema.',
        },
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )