from django.db import models
from django.contrib.auth.models import User
from destinos.models import Destino

class Paquete(models.Model):
    titulo = models.CharField(max_length=150, verbose_name="Título del Paquete")
    destino = models.ForeignKey(Destino, on_delete=models.CASCADE, related_name="paquetes", verbose_name="Destino Asociado")
    noches = models.PositiveIntegerField(verbose_name="Cantidad de Noches")
    precio = models.PositiveIntegerField(verbose_name="Precio ($ CLP)")
    incluye = models.TextField(verbose_name="Servicios Incluidos")

    class Meta:
        verbose_name = "Paquete Turístico"
        verbose_name_plural = "Paquetes Turísticos"

    def __str__(self):
        return f"{self.titulo} - {self.destino.nombre} (${self.precio})"


class Reserva(models.Model):
    ESTADOS = [
        ('Confirmada', 'Confirmada'),
        ('Pendiente', 'Pendiente'),
        ('Anulada', 'Anulada'),
    ]
    codigo_reserva = models.CharField(max_length=20, unique=True, verbose_name="Código de Reserva")
    nombre_cliente = models.CharField(max_length=120, verbose_name="Nombre del Cliente")
    rut_cliente = models.CharField(max_length=15, verbose_name="RUT del Cliente")
    correo_cliente = models.EmailField(verbose_name="Correo del Cliente")
    paquete = models.ForeignKey(Paquete, on_delete=models.CASCADE, related_name="reservas", verbose_name="Paquete Turístico")
    cantidad_personas = models.PositiveIntegerField(verbose_name="Cantidad de Personas")
    fecha_viaje = models.DateField(verbose_name="Fecha de Viaje")
    total_pagar = models.PositiveIntegerField(verbose_name="Total a Pagar ($ CLP)")
    estado = models.CharField(max_length=20, choices=ESTADOS, default='Confirmada', verbose_name="Estado")
    registrado_por = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, verbose_name="Registrado por")
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Reserva"
        verbose_name_plural = "Reservas"

    def __str__(self):
        return f"{self.codigo_reserva} - {self.nombre_cliente}"