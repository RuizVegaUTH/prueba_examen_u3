# tienda/urls.py
from django.urls import path
from . import views

urlpatterns = [
    # --- LOGIN / LOGOUT ---
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # --- DASHBOARD ---
    path('', views.home, name='home'),

    # --- PRODUCTOS ---
    path('productos/', views.producto_lista, name='producto_lista'),
    path('productos/crear/', views.producto_crear, name='producto_crear'),
    path('productos/editar/<int:pk>/', views.producto_editar, name='producto_editar'),
    path('productos/eliminar/<int:pk>/', views.producto_eliminar, name='producto_eliminar'),

    # --- CATEGORÍAS ---
    path('categorias/', views.categoria_lista, name='categoria_lista'),
    path('categorias/crear/', views.categoria_crear, name='categoria_crear'),
    path('categorias/editar/<int:pk>/', views.categoria_editar, name='categoria_editar'),
    path('categorias/eliminar/<int:pk>/', views.categoria_eliminar, name='categoria_eliminar'),

    # --- PROVEEDORES ---
    path('proveedores/', views.proveedor_lista, name='proveedor_lista'),
    path('proveedores/crear/', views.proveedor_crear, name='proveedor_crear'),
    path('proveedores/editar/<int:pk>/', views.proveedor_editar, name='proveedor_editar'),
    path('proveedores/eliminar/<int:pk>/', views.proveedor_eliminar, name='proveedor_eliminar'),

    # --- CLIENTES ---
    path('clientes/', views.cliente_lista, name='cliente_lista'),
    path('clientes/crear/', views.cliente_crear, name='cliente_crear'),
    path('clientes/editar/<int:pk>/', views.cliente_editar, name='cliente_editar'),
    path('clientes/eliminar/<int:pk>/', views.cliente_eliminar, name='cliente_eliminar'),

    # --- VENTAS ---
    path('ventas/hoy/', views.ventas_hoy_lista, name='ventas_hoy_lista'),

    path('ventas/crear/', views.venta_crear, name='venta_crear'),  # Registrar venta
    path('ventas/reporte/', views.reporte_ventas, name='reporte_ventas'),  # Reporte de ventas

    # --- VISTAS PARA CLIENTES ---
    path('mis-compras/', views.mis_compras, name='mis_compras'),
    path('mi-perfil/', views.mi_perfil, name='mi_perfil'),
]
