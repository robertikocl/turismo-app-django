from django import forms
from django.contrib.auth.models import User
from datetime import date
from .models import Paquete, Reserva

class PaqueteForm(forms.ModelForm):
    class Meta:
        model = Paquete
        fields = ['titulo', 'destino', 'noches', 'precio', 'incluye']
        widgets = {
            'titulo': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Escapada Costera'}),
            'destino': forms.Select(attrs={'class': 'form-select'}),
            'noches': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'precio': forms.NumberInput(attrs={'class': 'form-control', 'min': 1000}),
            'incluye': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def clean_precio(self):
        precio = self.cleaned_data.get('precio')
        if precio and precio < 5000:
            raise forms.ValidationError("El precio del paquete debe ser mayor o igual a $5.000 CLP.")
        return precio


class ReservaForm(forms.ModelForm):
    class Meta:
        model = Reserva
        fields = ['nombre_cliente', 'rut_cliente', 'correo_cliente', 'paquete', 'cantidad_personas', 'fecha_viaje', 'estado']
        widgets = {
            'nombre_cliente': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre completo del pasajero'}),
            'rut_cliente': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: 19.123.456-7'}),
            'correo_cliente': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'cliente@correo.cl'}),
            'paquete': forms.Select(attrs={'class': 'form-select'}),
            'cantidad_personas': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 15}),
            'fecha_viaje': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'estado': forms.Select(attrs={'class': 'form-select'}),
        }

    def clean_cantidad_personas(self):
        cantidad = self.cleaned_data.get('cantidad_personas')
        if not cantidad or cantidad < 1:
            raise forms.ValidationError("La reserva debe incluir al menos 1 pasajero.")
        if cantidad > 15:
            raise forms.ValidationError("Por políticas de la agencia, el máximo por reserva es de 15 pasajeros.")
        return cantidad

    def clean_fecha_viaje(self):
        fecha = self.cleaned_data.get('fecha_viaje')
        if fecha and fecha < date.today():
            raise forms.ValidationError("La fecha de viaje no puede ser anterior al día de hoy.")
        return fecha


class CrearUsuarioPerfilForm(forms.Form):
    PERFILES = [
        ('Administrador', 'Administrador (Acceso Total)'),
        ('Supervisor', 'Supervisor (Permisos Intermedios)'),
        ('Administrativo', 'Administrativo (Permisos Mínimos)'),
    ]
    username = forms.CharField(
        label="Nombre de Usuario",
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: supervisor1'})
    )
    email = forms.EmailField(
        label="Correo Electrónico (Para recuperación de clave)",
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'correo@gmail.com'})
    )
    password = forms.CharField(
        label="Contraseña",
        widget=forms.PasswordInput(attrs={'class': 'form-control'})
    )
    perfil = forms.ChoiceField(
        label="Perfil / Grupo de Usuario",
        choices=PERFILES,
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("Este nombre de usuario ya está registrado.")
        return username