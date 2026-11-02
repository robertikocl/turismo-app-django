from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User, Group
from django.contrib import messages
from django.db.models import Q, Sum
from .models import Destino, Region
from .forms import DestinoForm, RegionForm
from paquetes.models import Paquete, Reserva
from paquetes.forms import CrearUsuarioPerfilForm


def inicializar_perfiles():
    """Crea automáticamente los 3 perfiles y usuarios de demostración si no existen."""
    for nombre_grupo in ['Administrador', 'Supervisor', 'Administrativo']:
        Group.objects.get_or_create(name=nombre_grupo)

    grupo_admin = Group.objects.get(name='Administrador')
    for su in User.objects.filter(is_superuser=True):
        su.groups.add(grupo_admin)
        if not su.email:
            su.email = 'robertofajardomarin19@gmail.com'
            su.save()

    # Crear usuario Supervisor de prueba si no existe
    if not User.objects.filter(username='supervisor1').exists():
        u_sup = User.objects.create_user('supervisor1', 'supervisor@turismoapp.cl', 'qwerty12345')
        u_sup.groups.add(Group.objects.get(name='Supervisor'))

    # Crear usuario Administrativo de prueba si no existe
    if not User.objects.filter(username='administrativo1').exists():
        u_adm = User.objects.create_user('administrativo1', 'administrativo@turismoapp.cl', 'qwerty12345')
        u_adm.groups.add(Group.objects.get(name='Administrativo'))


def obtener_rol(user):
    if not user.is_authenticated:
        return None
    if user.is_superuser or user.groups.filter(name='Administrador').exists():
        return 'Administrador'
    if user.groups.filter(name='Supervisor').exists():
        return 'Supervisor'
    return 'Administrativo'


def login_view(request):
    inicializar_perfiles()
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        u = request.POST.get('username')
        p = request.POST.get('password')
        user = authenticate(request, username=u, password=p)
        if user is not None:
            login(request, user)
            rol = obtener_rol(user)
            messages.success(request, f"Bienvenido(a) {user.username}. Has ingresado con el perfil: {rol}.")
            return redirect('dashboard')
        else:
            messages.error(request, "Usuario o contraseña incorrectos.")
    return render(request, 'usuarios/login.html')


def logout_view(request):
    logout(request)
    messages.info(request, "Has cerrado sesión correctamente.")
    return redirect('login')


@login_required
def dashboard(request):
    inicializar_perfiles()
    rol = obtener_rol(request.user)
    vista_simulada = request.GET.get('vista')
    rol_activo = vista_simulada if (rol == 'Administrador' and vista_simulada in ['Administrador', 'Supervisor', 'Administrativo']) else rol

    total_recaudado = Reserva.objects.filter(estado='Confirmada').aggregate(total=Sum('total_pagar'))['total'] or 0

    context = {
        'rol': rol,
        'rol_activo': rol_activo,
        'total_destinos': Destino.objects.count(),
        'total_regiones': Region.objects.count(),
        'total_paquetes': Paquete.objects.count(),
        'total_reservas': Reserva.objects.count(),
        'total_usuarios': User.objects.count(),
        'total_recaudado': total_recaudado,
        'ultimas_reservas': Reserva.objects.select_related('paquete', 'paquete__destino').order_by('-fecha_creacion')[:5],
    }
    return render(request, 'usuarios/dashboard.html', context)


# ================= GESTIÓN DE USUARIOS Y PERFILES (SOLO ADMINISTRADOR) =================

@login_required
def lista_usuarios(request):
    rol = obtener_rol(request.user)
    if rol != 'Administrador':
        messages.error(request, "Acceso restringido: Solo el perfil Administrador puede gestionar usuarios.")
        return redirect('dashboard')

    usuarios = User.objects.prefetch_related('groups').all().order_by('id')
    return render(request, 'usuarios/lista_usuarios.html', {'usuarios': usuarios, 'rol': rol})


@login_required
def crear_usuario(request):
    rol = obtener_rol(request.user)
    if rol != 'Administrador':
        messages.error(request, "Acceso restringido: Solo el perfil Administrador puede crear usuarios.")
        return redirect('dashboard')

    if request.method == 'POST':
        form = CrearUsuarioPerfilForm(request.POST)
        if form.is_valid():
            nuevo_user = User.objects.create_user(
                username=form.cleaned_data['username'],
                email=form.cleaned_data['email'],
                password=form.cleaned_data['password']
            )
            grupo = Group.objects.get(name=form.cleaned_data['perfil'])
            nuevo_user.groups.add(grupo)
            messages.success(request, f"Usuario '{nuevo_user.username}' creado y asignado al perfil '{grupo.name}'.")
            return redirect('lista_usuarios')
    else:
        form = CrearUsuarioPerfilForm()

    return render(request, 'usuarios/form_usuario.html', {'form': form, 'rol': rol})


@login_required
def cambiar_grupo_usuario(request, user_id):
    rol = obtener_rol(request.user)
    if rol != 'Administrador':
        messages.error(request, "No tienes permisos para modificar perfiles.")
        return redirect('dashboard')

    usuario = get_object_or_404(User, id=user_id)
    if request.method == 'POST':
        nuevo_perfil = request.POST.get('perfil')
        if nuevo_perfil in ['Administrador', 'Supervisor', 'Administrativo']:
            usuario.groups.clear()
            grupo = Group.objects.get(name=nuevo_perfil)
            usuario.groups.add(grupo)
            usuario.is_superuser = (nuevo_perfil == 'Administrador')
            usuario.save()
            messages.success(request, f"Perfil de '{usuario.username}' actualizado a {nuevo_perfil}.")
    return redirect('lista_usuarios')


# ================= MANTENEDOR 1: DESTINOS Y REGIONES (CRUD COMPLETO) =================

@login_required
def lista_destinos(request):
    rol = obtener_rol(request.user)
    query = request.GET.get('q', '').strip()
    destinos = Destino.objects.select_related('region').all()

    if query:
        destinos = destinos.filter(
            Q(nombre__icontains=query) | Q(region__nombre__icontains=query) | Q(descripcion__icontains=query)
        )

    return render(request, 'destinos/lista.html', {
        'destinos': destinos,
        'query': query,
        'rol': rol
    })


@login_required
def crear_destino(request):
    rol = obtener_rol(request.user)
    if rol not in ['Administrador', 'Supervisor']:
        messages.error(request, "Restricción de perfil: El perfil Administrativo no tiene permisos para crear destinos.")
        return redirect('lista_destinos')

    if request.method == 'POST':
        form = DestinoForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Destino turístico creado exitosamente.")
            return redirect('lista_destinos')
    else:
        form = DestinoForm()

    return render(request, 'destinos/form.html', {'form': form, 'accion': 'Crear Destino', 'rol': rol})


@login_required
def editar_destino(request, pk):
    rol = obtener_rol(request.user)
    if rol not in ['Administrador', 'Supervisor']:
        messages.error(request, "Restricción de perfil: No tienes permisos para modificar destinos.")
        return redirect('lista_destinos')

    destino = get_object_or_404(Destino, pk=pk)
    if request.method == 'POST':
        form = DestinoForm(request.POST, instance=destino)
        if form.is_valid():
            form.save()
            messages.success(request, f"Destino '{destino.nombre}' actualizado correctamente.")
            return redirect('lista_destinos')
    else:
        form = DestinoForm(instance=destino)

    return render(request, 'destinos/form.html', {'form': form, 'accion': f'Modificar Destino: {destino.nombre}', 'rol': rol})


@login_required
def eliminar_destino(request, pk):
    rol = obtener_rol(request.user)
    if rol != 'Administrador':
        messages.error(request, "Operación crítica bloqueada: Solo el Administrador puede eliminar destinos.")
        return redirect('lista_destinos')

    destino = get_object_or_404(Destino, pk=pk)
    if request.method == 'POST':
        nombre = destino.nombre
        destino.delete()
        messages.warning(request, f"El destino '{nombre}' fue eliminado de la base de datos.")
        return redirect('lista_destinos')

    return render(request, 'destinos/eliminar.html', {'objeto': destino, 'tipo': 'Destino', 'rol': rol})


@login_required
def crear_region(request):
    rol = obtener_rol(request.user)
    if rol not in ['Administrador', 'Supervisor']:
        messages.error(request, "No tienes permisos para agregar regiones.")
        return redirect('lista_destinos')

    if request.method == 'POST':
        form = RegionForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Nueva Región registrada correctamente.")
            return redirect('crear_destino')
    else:
        form = RegionForm()

    return render(request, 'destinos/form.html', {'form': form, 'accion': 'Crear Nueva Región', 'rol': rol})