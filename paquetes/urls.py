from django.urls import path
from . import views

urlpatterns = [
    path('lista/', views.lista_paquetes, name='lista_paquetes'),
    path('nuevo/', views.crear_paquete, name='crear_paquete'),
    path('editar/<int:pk>/', views.editar_paquete, name='editar_paquete'),
    path('eliminar/<int:pk>/', views.eliminar_paquete, name='eliminar_paquete'),

    # Transacciones (Reservas)
    path('reservas/', views.lista_reservas, name='lista_reservas'),
    path('reservas/nueva/', views.crear_reserva, name='crear_reserva'),
    path('reservas/eliminar/<int:pk>/', views.eliminar_reserva, name='eliminar_reserva'),
]