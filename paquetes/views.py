import uuid
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from destinos.views import obtener_rol
from .models import Paquete, Reserva
from .forms import PaqueteForm, ReservaForm


# ================= MANTENEDOR 2: PAQUETES TURÍSTICOS (CRUD COMPLETO) =================

@login_required
def lista_paquetes(request):
    rol = obtener_rol(request.user)
    query = request.GET.get('q', '').strip()
    paquetes = Paquete.objects.select_related('destino', 'destino__region').all()

    if query:
        paquetes = paquetes.filter(
            Q(titulo__icontains=query) | Q(destino__nombre__icontains=query) | Q(incluye__icontains=query)
        )

    return render(request, 'paquetes/lista.html', {
        'paquetes': paquetes,
        'query': query,
        'rol': rol
    })


@login_required
def crear_paquete(request):
    rol = obtener_rol(request.user)
    if rol not in ['Administrador', 'Supervisor']:
        messages.error(request, "Restricción de perfil: El perfil Administrativo no puede crear paquetes.")
        return redirect('lista_paquetes')

    if request.method == 'POST':
        form = PaqueteForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Paquete turístico creado exitosamente.")
            return redirect('lista_paquetes')
    else:
        form = PaqueteForm()

    return render(request, 'paquetes/form.html', {'form': form, 'accion': 'Crear Paquete Turístico', 'rol': rol})


@login_required
def editar_paquete(request, pk):
    rol = obtener_rol(request.user)
    if rol not in ['Administrador', 'Supervisor']:
        messages.error(request, "Restricción de perfil: No tienes permisos para modificar paquetes.")
        return redirect('lista_paquetes')

    paquete = get_object_or_404(Paquete, pk=pk)
    if request.method == 'POST':
        form = PaqueteForm(request.POST, instance=paquete)
        if form.is_valid():
            form.save()
            messages.success(request, f"Paquete '{paquete.titulo}' actualizado correctamente.")
            return redirect('lista_paquetes')
    else:
        form = PaqueteForm(instance=paquete)

    return render(request, 'paquetes/form.html', {'form': form, 'accion': f'Modificar Paquete: {paquete.titulo}', 'rol': rol})


@login_required
def eliminar_paquete(request, pk):
    rol = obtener_rol(request.user)
    if rol != 'Administrador':
        messages.error(request, "Operación crítica bloqueada: Solo el Administrador puede eliminar paquetes.")
        return redirect('lista_paquetes')

    paquete = get_object_or_404(Paquete, pk=pk)
    if request.method == 'POST':
        titulo = paquete.titulo
        paquete.delete()
        messages.warning(request, f"El paquete '{titulo}' fue eliminado.")
        return redirect('lista_paquetes')

    return render(request, 'paquetes/eliminar.html', {'objeto': paquete, 'tipo': 'Paquete Turístico', 'rol': rol})


# ================= TRANSACCIÓN OPERACIONAL: RESERVAS DE PAQUETES =================

@login_required
def lista_reservas(request):
    rol = obtener_rol(request.user)
    query = request.GET.get('q', '').strip()
    reservas = Reserva.objects.select_related('paquete', 'paquete__destino', 'registrado_por').order_by('-fecha_creacion')

    if query:
        reservas = reservas.filter(
            Q(codigo_reserva__icontains=query) |
            Q(nombre_cliente__icontains=query) |
            Q(rut_cliente__icontains=query) |
            Q(paquete__titulo__icontains=query)
        )

    return render(request, 'paquetes/reservas_lista.html', {
        'reservas': reservas,
        'query': query,
        'rol': rol
    })


@login_required
def crear_reserva(request):
    rol = obtener_rol(request.user)
    if request.method == 'POST':
        form = ReservaForm(request.POST)
        if form.is_valid():
            reserva = form.save(commit=False)
            reserva.codigo_reserva = f"RES-{uuid.uuid4().hex[:6].upper()}"
            reserva.total_pagar = reserva.paquete.precio * reserva.cantidad_personas
            reserva.registrado_por = request.user
            reserva.save()
            messages.success(
                request,
                f"Transacción exitosa: Reserva {reserva.codigo_reserva} registrada por un total de ${reserva.total_pagar} CLP."
            )
            return redirect('lista_reservas')
    else:
        form = ReservaForm()

    return render(request, 'paquetes/reserva_form.html', {
        'form': form,
        'accion': 'Registrar Nueva Reserva (Transacción)',
        'rol': rol
    })


@login_required
def eliminar_reserva(request, pk):
    rol = obtener_rol(request.user)
    if rol != 'Administrador':
        messages.error(request, "Operación crítica bloqueada: Solo el Administrador puede eliminar transacciones.")
        return redirect('lista_reservas')

    reserva = get_object_or_404(Reserva, pk=pk)
    if request.method == 'POST':
        codigo = reserva.codigo_reserva
        reserva.delete()
        messages.warning(request, f"Reserva {codigo} eliminada del sistema.")
        return redirect('lista_reservas')

    return render(request, 'paquetes/eliminar.html', {'objeto': reserva, 'tipo': 'Reserva', 'rol': rol})