# tienda/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout  # Autenticación de usuarios
from django.contrib.auth.forms import AuthenticationForm     # Formulario de login
from django.contrib import messages
from django.contrib.auth.models import Group
from django.urls import reverse_lazy
from .models import Venta  # ¡Asegúrate de importar tu modelo Venta!
from django.utils import timezone
from django.db.models import Sum
from .forms import VentaForm


# Importar modelos
from .models import Producto, Categoria, Proveedor, Cliente, PerfilUsuario

# Importar formularios
from .forms import (
    ProductoForm,
    CategoriaForm,
    ProveedorForm,
    ClienteForm
)

# ============ DECORADOR PERSONALIZADO PARA PERMISOS POR ROL ============
def rol_requerido(*roles_permitidos):
    """
    Decorador personalizado que verifica si el usuario tiene uno de los roles permitidos.
    Ejemplo:
        @rol_requerido('gerente', 'administrador')
    """
    def decorator(view_func):
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                messages.error(request, 'Debes iniciar sesión para acceder.')
                return redirect('login')

            if request.user.is_superuser:
                return view_func(request, *args, **kwargs)

            try:
                perfil = request.user.perfil  # Relación OneToOne con el modelo PerfilUsuario
                if perfil.rol in roles_permitidos:
                    return view_func(request, *args, **kwargs)
                else:
                    roles_texto = ', '.join([r.capitalize() for r in roles_permitidos])
                    messages.error(request, f'⚠️ Acceso denegado. Rol requerido: {roles_texto}')
                    return redirect('home')
            except PerfilUsuario.DoesNotExist:
                messages.error(request, '⚠️ Tu cuenta no tiene un perfil asignado. Contacta al administrador.')
                return redirect('home')

        return _wrapped_view
    return decorator


# ============ LOGIN ============
def login_view(request):
    """Vista para inicio de sesión"""
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Bienvenido {username}!')
                return redirect('home')
            else:
                messages.error(request, 'Usuario o contraseña incorrectos.')
        else:
            messages.error(request, 'Usuario o contraseña incorrectos.')
    else:
        form = AuthenticationForm()

    return render(request, 'tienda/login.html', {'form': form})


# ============ LOGOUT ============
def logout_view(request):
    """Vista para cerrar sesión"""
    logout(request)
    messages.info(request, 'Sesión cerrada correctamente.')
    return redirect('login')


# ============ HOME ============
@login_required
def home(request):
    """Vista principal del dashboard"""
    total_productos = Producto.objects.count()
    total_categorias = Categoria.objects.count()
    total_proveedores = Proveedor.objects.count()
    total_clientes = Cliente.objects.count()

    productos_recientes = Producto.objects.all()[:5]

    today = timezone.now().date()
    ventas_hoy = Venta.objects.filter(fecha_venta__date=today)
    total_ventas_hoy = ventas_hoy.aggregate(total=Sum('total'))['total'] or 0

    context = {
        'total_productos': total_productos,
        'total_categorias': total_categorias,
        'total_proveedores': total_proveedores,
        'total_clientes': total_clientes,
        'productos_recientes': productos_recientes,
        'total_ventas_hoy': total_ventas_hoy,
    }
    return render(request, 'tienda/home.html', context)


# ============ CRUD PRODUCTOS ============

@login_required
def producto_lista(request):
    productos = Producto.objects.all()
    return render(request, 'tienda/producto_lista.html', {'productos': productos})


@login_required
def producto_crear(request):
    user = request.user

    # ✅ Solo administrador (perfil o superuser) y gerente pueden crear
    if user.is_superuser:
        tiene_permiso = True
    else:
        perfil = getattr(user, 'perfil', None)
        tiene_permiso = perfil and perfil.rol in ['gerente', 'administrador']

    if not tiene_permiso:
        messages.error(request, '⚠️ No tienes permisos para crear productos.')
        return redirect('producto_lista')

    if request.method == 'POST':
        form = ProductoForm(request.POST)
        if form.is_valid():
            producto = form.save(commit=False)
            producto.creado_por = user
            producto.save()
            messages.success(request, '✅ Producto creado exitosamente.')
            return redirect('producto_lista')
    else:
        form = ProductoForm()
    return render(request, 'tienda/producto_form.html', {'form': form, 'titulo': 'Crear producto'})


@login_required
def producto_editar(request, pk):
    user = request.user

    # ✅ Solo administrador (perfil o superuser) y gerente pueden editar
    if user.is_superuser:
        tiene_permiso = True
    else:
        perfil = getattr(user, 'perfil', None)
        tiene_permiso = perfil and perfil.rol in ['gerente', 'administrador']

    if not tiene_permiso:
        messages.error(request, '⚠️ No tienes permisos para editar productos.')
        return redirect('producto_lista')

    producto = get_object_or_404(Producto, pk=pk)
    if request.method == 'POST':
        form = ProductoForm(request.POST, instance=producto)
        if form.is_valid():
            form.save()
            messages.success(request, '✅ Producto actualizado exitosamente.')
            return redirect('producto_lista')
    else:
        form = ProductoForm(instance=producto)
    return render(request, 'tienda/producto_form.html', {'form': form, 'titulo': 'Editar producto'})


@login_required
def producto_eliminar(request, pk):
    user = request.user

    # ✅ Solo administrador (perfil o superuser) puede eliminar
    if user.is_superuser:
        tiene_permiso = True
    else:
        perfil = getattr(user, 'perfil', None)
        tiene_permiso = perfil and perfil.rol == 'administrador'

    if not tiene_permiso:
        messages.error(request, '⚠️ No tienes permisos para eliminar productos.')
        return redirect('producto_lista')

    producto = get_object_or_404(Producto, pk=pk)
    if request.method == 'POST':
        producto.delete()
        messages.success(request, '🗑️ Producto eliminado exitosamente.')
        return redirect('producto_lista')
    return render(request, 'tienda/producto_confirm_delete.html', {'producto': producto})

# ============ CRUD CATEGORÍAS ============
@login_required
def categoria_lista(request):
    """Vista de categorías - Todos pueden ver, solo gerente/admin pueden editar"""
    categorias = Categoria.objects.all()
    
    # Verificar si el usuario puede editar/eliminar
    user = request.user
    puede_editar = False
    
    if user.is_superuser:
        puede_editar = True
    else:
        perfil = getattr(user, 'perfil', None)
        if perfil and perfil.rol in ['gerente', 'administrador']:
            puede_editar = True
    
    context = {
        'categorias': categorias,
        'puede_editar': puede_editar,
    }
    
    return render(request, 'tienda/categoria_lista.html', context)


@login_required
@rol_requerido('gerente', 'administrador')
def categoria_crear(request):
    if request.method == 'POST':
        form = CategoriaForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, '✅ Categoría creada exitosamente.')
            return redirect('categoria_lista')
    else:
        form = CategoriaForm()
    return render(request, 'tienda/categoria_form.html', {'form': form, 'accion': 'Crear'})


@login_required
@rol_requerido('gerente', 'administrador')
def categoria_editar(request, pk):
    categoria = get_object_or_404(Categoria, pk=pk)
    if request.method == 'POST':
        form = CategoriaForm(request.POST, instance=categoria)
        if form.is_valid():
            form.save()
            messages.success(request, '✅ Categoría actualizada exitosamente.')
            return redirect('categoria_lista')
    else:
        form = CategoriaForm(instance=categoria)
    return render(request, 'tienda/categoria_form.html', {'form': form, 'accion': 'Editar'})


@login_required
@rol_requerido('administrador')
def categoria_eliminar(request, pk):
    categoria = get_object_or_404(Categoria, pk=pk)
    if request.method == 'POST':
        categoria.delete()
        messages.success(request, '🗑️ Categoría eliminada exitosamente.')
        return redirect('categoria_lista')
    return render(request, 'tienda/categoria_eliminar.html', {'categoria': categoria})


# ============ CRUD PROVEEDORES ============
@login_required
@rol_requerido('gerente', 'administrador','vendedor')
def proveedor_lista(request):
    proveedores = Proveedor.objects.all()
    return render(request, 'tienda/proveedor_lista.html', {'proveedores': proveedores})

    
@login_required
@rol_requerido('gerente', 'administrador')
def proveedor_crear(request):
    if request.method == 'POST':
        form = ProveedorForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Proveedor creado exitosamente.')
            return redirect('proveedor_lista')
    else:
        form = ProveedorForm()
    return render(request, 'tienda/proveedor_form.html', {'form': form, 'accion': 'Crear'})


@login_required
@rol_requerido('gerente', 'administrador')
def proveedor_editar(request, pk):
    proveedor = get_object_or_404(Proveedor, pk=pk)
    if request.method == 'POST':
        form = ProveedorForm(request.POST, instance=proveedor)
        if form.is_valid():
            form.save()
            messages.success(request, 'Proveedor actualizado exitosamente.')
            return redirect('proveedor_lista')
    else:
        form = ProveedorForm(instance=proveedor)
    return render(request, 'tienda/proveedor_form.html', {'form': form, 'accion': 'Editar'})


@login_required
@rol_requerido('administrador')
def proveedor_eliminar(request, pk):
    proveedor = get_object_or_404(Proveedor, pk=pk)
    if request.method == 'POST':
        proveedor.delete()
        messages.success(request, 'Proveedor eliminado exitosamente.')
        return redirect('proveedor_lista')
    return render(request, 'tienda/proveedor_eliminar.html', {'proveedor': proveedor})


# ============ CRUD CLIENTES ============
@login_required
def cliente_lista(request):
    clientes = Cliente.objects.all()
    return render(request, 'tienda/cliente_lista.html', {'clientes': clientes})


@login_required
def cliente_crear(request):
    if request.method == 'POST':
        form = ClienteForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cliente creado exitosamente.')
            return redirect('cliente_lista')
    else:
        form = ClienteForm()
    return render(request, 'tienda/cliente_form.html', {'form': form, 'accion': 'Crear'})


@login_required
@rol_requerido('gerente', 'administrador')
def cliente_editar(request, pk):
    cliente = get_object_or_404(Cliente, pk=pk)
    if request.method == 'POST':
        form = ClienteForm(request.POST, instance=cliente)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cliente actualizado exitosamente.')
            return redirect('cliente_lista')
    else:
        form = ClienteForm(instance=cliente)
    return render(request, 'tienda/cliente_form.html', {'form': form, 'accion': 'Editar'})


@login_required
@rol_requerido('administrador')
def cliente_eliminar(request, pk):
    cliente = get_object_or_404(Cliente, pk=pk)
    if request.method == 'POST':
        cliente.delete()
        messages.success(request, 'Cliente eliminado exitosamente.')
        return redirect('cliente_lista')
    return render(request, 'tienda/cliente_eliminar.html', {'cliente': cliente})

# ============ CRUD VENTAS ============
@login_required
def ventas_hoy_lista(request):
    today = timezone.now().date()
    
    # --- CORRECCIÓN AQUÍ ---
    # Usamos 'fecha_venta' en lugar de 'fecha_creacion'
    ventas_hoy = Venta.objects.filter(fecha_venta__date=today).order_by('-fecha_venta')
    # --- FIN DE LA CORRECCIÓN ---

    total_hoy = ventas_hoy.aggregate(total=Sum('total'))['total'] or 0
    
    context = {
        'ventas_hoy': ventas_hoy,
        'total_hoy': total_hoy,
        'fecha_reporte': today,
    }
    return render(request, 'tienda/ventas_hoy_lista.html', context)

# ============ VISTAS PARA VENTAS ============
@login_required
def venta_crear(request):
    if request.method == 'POST':
        form = VentaForm(request.POST)
        if form.is_valid():
            try:
                venta = form.save(commit=False)
                venta.vendedor = request.user
                
                # Verificar stock antes de guardar
                if venta.producto and venta.producto.stock < venta.cantidad:
                    messages.error(
                        request, 
                        f'⚠ Stock insuficiente. Disponible: {venta.producto.stock}, Solicitado: {venta.cantidad}'
                    )
                    return render(request, 'tienda/venta_form.html', {'form': form})
                
                venta.save()
                messages.success(
                    request, 
                    f'✅ Venta registrada exitosamente - Total: ${venta.total} - Stock actualizado: {venta.producto.stock} unidades restantes'
                )
                return redirect('reporte_ventas')
                
            except Exception as e:
                messages.error(request, f'❌ Error al registrar la venta: {str(e)}')
                return render(request, 'tienda/venta_form.html', {'form': form})
    else:
        form = VentaForm()
    return render(request, 'tienda/venta_form.html', {'form': form})

@login_required
def reporte_ventas(request):
    """Vista del reporte de ventas del día"""
    # Obtener fecha del día
    hoy = timezone.now().date()  # Fecha actual
    
    # Filtrar ventas del día de hoy usando fecha_venta__date
    ventas_hoy = Venta.objects.filter(fecha_venta__date=hoy).select_related('producto', 'cliente', 'vendedor')
    
    # Calcular total de ventas del día
    total_ventas_dia = ventas_hoy.aggregate(total=Sum('total'))['total'] or 0  # Suma de totales
    
    # Contar cantidad de ventas
    cantidad_ventas = ventas_hoy.count()  # Número de ventas
    
    context = {
        'ventas_hoy': ventas_hoy,
        'total_ventas_dia': total_ventas_dia,
        'cantidad_ventas': cantidad_ventas,
        'fecha': hoy,
    }
    
    return render(request, 'tienda/reporte_ventas.html', context)

# ============ VISTAS PARA CLIENTES ============

@login_required
@rol_requerido('cliente')
def mis_compras(request):
    """Vista para que los clientes vean sus compras"""
    user = request.user
    
    # Buscar el cliente asociado al usuario actual
    try:
        # Intentamos encontrar un cliente con el mismo email del usuario
        cliente = Cliente.objects.get(email=user.email)
        
        # Obtener todas las ventas de este cliente
        compras = Venta.objects.filter(cliente=cliente).select_related('producto', 'vendedor').order_by('-fecha_venta')
        
        # Calcular totales
        total_compras = compras.aggregate(total=Sum('total'))['total'] or 0
        cantidad_compras = compras.count()
        
        context = {
            'compras': compras,
            'total_compras': total_compras,
            'cantidad_compras': cantidad_compras,
            'cliente': cliente,
        }
        
    except Cliente.DoesNotExist:
        # Si no existe un cliente asociado, mostrar mensaje
        messages.warning(request, 'No se encontró un perfil de cliente asociado a tu cuenta.')
        context = {
            'compras': [],
            'total_compras': 0,
            'cantidad_compras': 0,
            'cliente': None,
        }
    
    return render(request, 'tienda/mis_compras.html', context)


@login_required
@rol_requerido('cliente')
def mi_perfil(request):
    """Vista para que los clientes vean y editen su perfil"""
    user = request.user
    perfil = user.perfil
    
    # Intentar obtener el cliente asociado
    try:
        cliente = Cliente.objects.get(email=user.email)
    except Cliente.DoesNotExist:
        cliente = None
    
    if request.method == 'POST':
        # Actualizar datos del usuario
        user.first_name = request.POST.get('first_name', '')
        user.last_name = request.POST.get('last_name', '')
        user.email = request.POST.get('email', '')
        user.save()
        
        # Actualizar teléfono del perfil
        perfil.telefono = request.POST.get('telefono', '')
        perfil.save()
        
        # Si existe cliente, actualizar sus datos también
        if cliente:
            cliente.nombre = request.POST.get('first_name', '')
            cliente.apellido = request.POST.get('last_name', '')
            cliente.email = request.POST.get('email', '')
            cliente.telefono = request.POST.get('telefono', '')
            cliente.direccion = request.POST.get('direccion', '')
            cliente.save()
        else:
            # Si no existe cliente, crear uno nuevo
            Cliente.objects.create(
                nombre=request.POST.get('first_name', ''),
                apellido=request.POST.get('last_name', ''),
                email=request.POST.get('email', ''),
                telefono=request.POST.get('telefono', ''),
                direccion=request.POST.get('direccion', '')
            )
        
        messages.success(request, '✅ Perfil actualizado exitosamente.')
        return redirect('mi_perfil')
    
    context = {
        'perfil': perfil,
        'cliente': cliente,
    }
    
    return render(request, 'tienda/mi_perfil.html', context)