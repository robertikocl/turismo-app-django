from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Region, Destino


class RegionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Region
        fields = ['id', 'nombre', 'zona']

    def validate_nombre(self, value):
        valor = value.strip()
        if len(valor) < 3:
            raise serializers.ValidationError("El nombre de la región debe tener al menos 3 caracteres.")
        return valor

    def validate_zona(self, value):
        valor = value.strip()
        if len(valor) < 3:
            raise serializers.ValidationError("La zona geográfica debe tener al menos 3 caracteres.")
        return valor


class DestinoSerializer(serializers.ModelSerializer):
    region_nombre = serializers.CharField(source='region.nombre', read_only=True)

    class Meta:
        model = Destino
        fields = ['id', 'nombre', 'region', 'region_nombre', 'descripcion', 'imagen']

    def validate_nombre(self, value):
        valor = value.strip()
        if len(valor) < 3:
            raise serializers.ValidationError("El nombre del destino debe tener al menos 3 caracteres.")
        return valor

    def validate_descripcion(self, value):
        valor = value.strip()
        if len(valor) < 10:
            raise serializers.ValidationError("La descripción turística debe tener al menos 10 caracteres.")
        return valor


class UsuarioAdminSerializer(serializers.ModelSerializer):
    """Perfil Administrador: visualiza todos los campos administrativos (nunca expone password)."""
    perfiles = serializers.SlugRelatedField(source='groups', many=True, read_only=True, slug_field='name')

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'is_active', 'is_superuser', 'perfiles', 'date_joined']


class UsuarioPublicoSerializer(serializers.ModelSerializer):
    """Perfil Supervisor / Administrativo: solo muestra campos públicos, ocultando correos y datos internos."""
    perfiles = serializers.SlugRelatedField(source='groups', many=True, read_only=True, slug_field='name')

    class Meta:
        model = User
        fields = ['id', 'username', 'perfiles']