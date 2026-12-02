import uuid
from rest_framework import serializers
from .models import Paquete, Reserva


class PaqueteSerializer(serializers.ModelSerializer):
    destino_nombre = serializers.CharField(source='destino.nombre', read_only=True)

    class Meta:
        model = Paquete
        fields = ['id', 'titulo', 'destino', 'destino_nombre', 'noches', 'precio', 'incluye']

    def validate_titulo(self, value):
        valor = value.strip()
        if len(valor) < 3:
            raise serializers.ValidationError("El título del paquete debe tener al menos 3 caracteres.")
        return valor

    def validate_noches(self, value):
        if value <= 0:
            raise serializers.ValidationError("La cantidad de noches debe ser mayor a 0.")
        return value

    def validate_precio(self, value):
        if value <= 0:
            raise serializers.ValidationError("El precio del paquete debe ser mayor a 0.")
        return value


class ReservaBaseSerializer(serializers.ModelSerializer):
    paquete_titulo = serializers.CharField(source='paquete.titulo', read_only=True)
    codigo_reserva = serializers.CharField(max_length=20, required=False)

    def validate_codigo_reserva(self, value):
        codigo = value.strip().upper()
        qs = Reserva.objects.filter(codigo_reserva=codigo)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("Ya existe una reserva registrada con ese código.")
        return codigo

    def validate_cantidad_personas(self, value):
        if value <= 0:
            raise serializers.ValidationError("La cantidad de personas debe ser al menos 1.")
        return value

    def validate_rut_cliente(self, value):
        rut = value.strip()
        if rut and len(rut) < 8:
            raise serializers.ValidationError("Ingrese un RUT válido (mínimo 8 caracteres).")
        return rut

    def create(self, validated_data):
        if not validated_data.get('codigo_reserva'):
            validated_data['codigo_reserva'] = f"RES-{uuid.uuid4().hex[:6].upper()}"
        # Cálculo financiero seguro en backend (previene manipulación desde el cliente)
        paquete = validated_data['paquete']
        personas = validated_data['cantidad_personas']
        validated_data['total_pagar'] = paquete.precio * personas
        return super().create(validated_data)

    def update(self, instance, validated_data):
        paquete = validated_data.get('paquete', instance.paquete)
        personas = validated_data.get('cantidad_personas', instance.cantidad_personas)
        validated_data['total_pagar'] = paquete.precio * personas
        return super().update(instance, validated_data)


class ReservaAdminSerializer(ReservaBaseSerializer):
    """Perfil Administrador: visualiza todos los campos, incluyendo datos sensibles y financieros."""
    registrado_por_username = serializers.CharField(source='registrado_por.username', read_only=True)

    class Meta:
        model = Reserva
        fields = [
            'id',
            'codigo_reserva',
            'nombre_cliente',
            'rut_cliente',
            'correo_cliente',
            'paquete',
            'paquete_titulo',
            'cantidad_personas',
            'fecha_viaje',
            'total_pagar',
            'estado',
            'registrado_por',
            'registrado_por_username',
            'fecha_creacion',
        ]
        read_only_fields = ['total_pagar', 'registrado_por', 'fecha_creacion']


class ReservaUsuarioSerializer(ReservaBaseSerializer):
    """
    Perfil Supervisor / Administrativo:
    - Oculta en todas las respuestas JSON: rut_cliente, correo_cliente, total_pagar y registrado_por.
    - Acepta rut_cliente y correo_cliente solo en escritura (write_only) al crear la reserva.
    """
    rut_cliente = serializers.CharField(max_length=15, write_only=True, required=False)
    correo_cliente = serializers.EmailField(write_only=True, required=False)

    class Meta:
        model = Reserva
        fields = [
            'id',
            'codigo_reserva',
            'nombre_cliente',
            'rut_cliente',
            'correo_cliente',
            'paquete',
            'paquete_titulo',
            'cantidad_personas',
            'fecha_viaje',
            'estado',
            'fecha_creacion',
        ]
        read_only_fields = ['fecha_creacion']

    def validate(self, attrs):
        if self.instance is None:
            if not attrs.get('rut_cliente'):
                raise serializers.ValidationError({
                    'rut_cliente': 'El RUT del cliente es obligatorio al registrar una nueva reserva.'
                })
            if not attrs.get('correo_cliente'):
                raise serializers.ValidationError({
                    'correo_cliente': 'El correo del cliente es obligatorio al registrar una nueva reserva.'
                })
        return attrs