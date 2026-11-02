from django.urls import path
from . import views

urlpatterns = [
    path('lista/', views.lista_destinos, name='lista_destinos'),
    path('nuevo/', views.crear_destino, name='crear_destino'),
    path('editar/<int:pk>/', views.editar_destino, name='editar_destino'),
    path('eliminar/<int:pk>/', views.eliminar_destino, name='eliminar_destino'),
    path('region/nueva/', views.crear_region, name='crear_region'),
]