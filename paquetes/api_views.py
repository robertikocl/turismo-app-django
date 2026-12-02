from rest_framework import viewsets, status
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, OpenApiExample
from .models import Paquete, Reserva
from .serializers import (
    PaqueteSerializer,
    ReservaAdminSerializer,
    ReservaUsuarioSerializer,
)
from destinos.permissions import (
    PermisoMantenedor,
    PermisoTransaccionReserva,
    es_administrador,
)


@extend_schema(
    tags=['3. Mantenedor Paquetes'],
    examples=[
        OpenApiExample(
            'Ejemplo creación de Paquete Turístico',
            value={
                'titulo': 'Escapada Astronómica Elqui',
                'destino': 1,
                'noches': 3,
                'precio': 180000,
                'incluye': 'Alojamiento, desayuno y tour observatorio',
            },
            request_only=True,
        ),
    ],
)
class PaqueteViewSet(viewsets.ModelViewSet):
    """CRUD RESTful completo (GET, POST, PUT, DELETE) para el Mantenedor N°2: Paquetes Turísticos."""
    queryset = Paquete.objects.select_related('destino').all().order_by('id')
    serializer_class = PaqueteSerializer
    permission_classes = [PermisoMantenedor]

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        titulo = instance.titulo
        self.perform_destroy(instance)
        return Response(
            {
                'error': False,
                'codigo_http': 200,
                'mensaje': f"Paquete '{titulo}' eliminado correctamente.",
            },
            status=status.HTTP_200_OK,
        )


@extend_schema(
    tags=['4. Transacción Reservas'],
    examples=[
        OpenApiExample(
            'Ejemplo registro de Reserva',
            value={
                'nombre_cliente': 'Camila Soto',
                'rut_cliente': '19.456.789-2',
                'correo_cliente': 'camila.soto@ejemplo.cl',
                'paquete': 1,
                'cantidad_personas': 2,
                'fecha_viaje': '2026-12-15',
                'estado': 'Confirmada',
            },
            request_only=True,
        ),
    ],
)
class ReservaViewSet(viewsets.ModelViewSet):
    """
    CRUD RESTful de la Transacción del Negocio (Reservas):
    - Calcula total_pagar automáticamente en el servidor.
    - Si el token JWT corresponde a Administrador, retorna todos los campos (incluyendo RUT, correo y total_pagar).
    - Si corresponde a Supervisor o Administrativo, oculta los datos sensibles y financieros.
    """
    queryset = Reserva.objects.select_related('paquete', 'registrado_por').all().order_by('-fecha_creacion')
    permission_classes = [PermisoTransaccionReserva]

    def get_serializer_class(self):
        if getattr(self, 'swagger_fake_view', False):
            return ReservaAdminSerializer
        if es_administrador(self.request.user):
            return ReservaAdminSerializer
        return ReservaUsuarioSerializer

    def perform_create(self, serializer):
        serializer.save(registrado_por=self.request.user)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        codigo = instance.codigo_reserva
        self.perform_destroy(instance)
        return Response(
            {
                'error': False,
                'codigo_http': 200,
                'mensaje': f"Reserva '{codigo}' eliminada correctamente.",
            },
            status=status.HTTP_200_OK,
        )