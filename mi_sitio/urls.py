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
# ================= EVALUACIÓN SUMATIVA 4: RUTAS API RESTFUL, JWT Y SWAGGER =================
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from destinos.api_views import RegionViewSet, DestinoViewSet, UsuarioViewSet
from paquetes.api_views import PaqueteViewSet, ReservaViewSet

router = DefaultRouter()
router.register(r'regiones', RegionViewSet, basename='api-regiones')
router.register(r'destinos', DestinoViewSet, basename='api-destinos')
router.register(r'paquetes', PaqueteViewSet, basename='api-paquetes')
router.register(r'reservas', ReservaViewSet, basename='api-reservas')
router.register(r'usuarios', UsuarioViewSet, basename='api-usuarios')

urlpatterns += [
    # Endpoints RESTful (Regiones, Destinos, Paquetes, Reservas, Usuarios)
    path('api/', include(router.urls)),

    # Autenticación JWT (SimpleJWT)
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    # Documentación interactiva Swagger / OpenAPI
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
]