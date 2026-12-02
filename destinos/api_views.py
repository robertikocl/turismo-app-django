from rest_framework import viewsets, status
from rest_framework.response import Response
from django.contrib.auth.models import User
from drf_spectacular.utils import extend_schema, OpenApiExample
from .models import Region, Destino
from .serializers import (
    RegionSerializer,
    DestinoSerializer,
    UsuarioAdminSerializer,
    UsuarioPublicoSerializer,
)
from .permissions import PermisoMantenedor, es_administrador


@extend_schema(
    tags=['1. Mantenedor Regiones'],
    examples=[
        OpenApiExample(
            'Ejemplo creación de Región',
            value={'nombre': 'Región de Coquimbo', 'zona': 'Norte Chico'},
            request_only=True,
        ),
    ],
)
class RegionViewSet(viewsets.ModelViewSet):
    """CRUD RESTful completo (GET, POST, PUT, DELETE) para el mantenedor de Regiones."""
    queryset = Region.objects.all().order_by('id')
    serializer_class = RegionSerializer
    permission_classes = [PermisoMantenedor]

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        nombre = instance.nombre
        self.perform_destroy(instance)
        return Response(
            {
                'error': False,
                'codigo_http': 200,
                'mensaje': f"Región '{nombre}' eliminada correctamente.",
            },
            status=status.HTTP_200_OK,
        )


@extend_schema(
    tags=['2. Mantenedor Destinos'],
    examples=[
        OpenApiExample(
            'Ejemplo creación de Destino',
            value={
                'nombre': 'Valle del Elqui',
                'region': 1,
                'descripcion': 'Destino astronómico y turístico reconocido por sus cielos despejados.',
                'imagen': 'elqui.jpg',
            },
            request_only=True,
        ),
    ],
)
class DestinoViewSet(viewsets.ModelViewSet):
    """CRUD RESTful completo (GET, POST, PUT, DELETE) para el Mantenedor N°1: Destinos."""
    queryset = Destino.objects.select_related('region').all().order_by('id')
    serializer_class = DestinoSerializer
    permission_classes = [PermisoMantenedor]

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        nombre = instance.nombre
        self.perform_destroy(instance)
        return Response(
            {
                'error': False,
                'codigo_http': 200,
                'mensaje': f"Destino '{nombre}' eliminado correctamente.",
            },
            status=status.HTTP_200_OK,
        )


@extend_schema(tags=['5. Usuarios y Perfiles (Protección de Datos)'])
class UsuarioViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Consulta de usuarios con protección de datos sensibles:
    - Administrador: visualiza email, estado activo y fecha de registro (nunca contraseñas).
    - Otros perfiles: solo visualizan id, username y nombre del perfil.
    """
    queryset = User.objects.prefetch_related('groups').all().order_by('id')

    def get_serializer_class(self):
        if getattr(self, 'swagger_fake_view', False):
            return UsuarioAdminSerializer
        if es_administrador(self.request.user):
            return UsuarioAdminSerializer
        return UsuarioPublicoSerializer