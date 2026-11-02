from django import forms
from .models import Destino, Region

class RegionForm(forms.ModelForm):
    class Meta:
        model = Region
        fields = ['nombre', 'zona']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Coquimbo'}),
            'zona': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Norte Chico'}),
        }

class DestinoForm(forms.ModelForm):
    class Meta:
        model = Destino
        fields = ['nombre', 'region', 'descripcion', 'imagen']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: La Serena'}),
            'region': forms.Select(attrs={'class': 'form-select'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'imagen': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'serena.jpg o vallenar.jpg'}),
        }

    def clean_nombre(self):
        nombre = self.cleaned_data.get('nombre', '').strip()
        if len(nombre) < 3:
            raise forms.ValidationError("El nombre del destino debe tener al menos 3 caracteres.")
        return nombre