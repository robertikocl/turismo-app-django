from rest_framework import permissions


def es_administrador(user):
    return bool(
        user
        and user.is_authenticated
        and (user.is_superuser or user.groups.filter(name='Administrador').exists())
    )


def es_supervisor(user):
    return bool(
        user
        and user.is_authenticated
        and user.groups.filter(name='Supervisor').exists()
    )


class PermisoMantenedor(permissions.BasePermission):
    """
    Reglas de acceso para Mantenedores (Regiones, Destinos y Paquetes):
    - GET: Todos los usuarios autenticados (Administrador, Supervisor, Administrativo).
    - POST / PUT / PATCH: Administrador y Supervisor.
    - DELETE: Exclusivo del Administrador.
    """
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.method in permissions.SAFE_METHODS:
            return True
        if request.method in ('POST', 'PUT', 'PATCH'):
            return es_administrador(request.user) or es_supervisor(request.user)
        if request.method == 'DELETE':
            return es_administrador(request.user)
        return False


class PermisoTransaccionReserva(permissions.BasePermission):
    """
    Reglas de acceso para la Transacción del Negocio (Reservas):
    - GET / POST: Administrador, Supervisor y Administrativo.
    - PUT / PATCH: Administrador y Supervisor.
    - DELETE: Exclusivo del Administrador.
    """
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.method in permissions.SAFE_METHODS or request.method == 'POST':
            return True
        if request.method in ('PUT', 'PATCH'):
            return es_administrador(request.user) or es_supervisor(request.user)
        if request.method == 'DELETE':
            return es_administrador(request.user)
        return False