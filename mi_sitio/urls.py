from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from destinos import views as destinos_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', destinos_views.dashboard, name='dashboard'),
    path('login/', destinos_views.login_view, name='login'),
    path('logout/', destinos_views.logout_view, name='logout'),

    # Gestión de Usuarios y Perfiles desde Templates propios
    path('usuarios/', destinos_views.lista_usuarios, name='lista_usuarios'),
    path('usuarios/nuevo/', destinos_views.crear_usuario, name='crear_usuario'),
    path('usuarios/<int:user_id>/cambiar-perfil/', destinos_views.cambiar_grupo_usuario, name='cambiar_grupo_usuario'),

    # Flujo completo de Recuperación de Contraseña por Correo con Token
    path('password-reset/', auth_views.PasswordResetView.as_view(
        template_name='usuarios/password_reset_form.html',
        email_template_name='usuarios/password_reset_email.html',
        subject_template_name='usuarios/password_reset_subject.txt',
    ), name='password_reset'),
    path('password-reset/done/', auth_views.PasswordResetDoneView.as_view(
        template_name='usuarios/password_reset_done.html'
    ), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(
        template_name='usuarios/password_reset_confirm.html'
    ), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(
        template_name='usuarios/password_reset_complete.html'
    ), name='password_reset_complete'),

    # Rutas de Mantenedores y Transacciones
    path('destinos/', include('destinos.urls')),
    path('paquetes/', include('paquetes.urls')),
]