from django.db import models
from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone

class Proveedor(models.Model):
    nombre = models.CharField(max_length=100)
    telefono = models.CharField(max_length=20)
    fecha_registro = models.DateTimeField(default=timezone.now)  # <- aquí


class PerfilUsuario(models.Model):
    ROLES = (
        ('vendedor', 'Vendedor'),
        ('cliente', 'Cliente'),
        ('gerente', 'Gerente'),
        ('administrador', 'Administrador'),
    )
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='perfil')
    rol = models.CharField(max_length=20, choices=ROLES, default='vendedor')
    telefono = models.CharField(max_length=15, blank=True, null=True)
    departamento = models.CharField(max_length=100, blank=True, null=True)
    fecha_contratacion = models.DateField(auto_now_add=True)
    activo = models.BooleanField(default=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.get_rol_display()}"
    
    # Métodos para verificar roles
    def es_vendedor(self):
        return self.rol == 'vendedor'
    
    def es_cliente(self):
        return self.rol == 'cliente'
    
    def es_gerente(self):
        return self.rol == 'gerente'
    
    def es_administrador(self):
        return self.rol == 'administrador'
    
    def tiene_permiso_lectura(self):
        return True
    
    def tiene_permiso_escritura(self):
        return self.rol in ['gerente', 'administrador']
    
    def tiene_permiso_eliminacion(self):
        return self.rol == 'administrador'

    class Meta:
        verbose_name = "Perfil de Usuario"
        verbose_name_plural = "Perfiles de Usuario"



# ============ MODELO CATEGORÍA ============
class Categoria(models.Model):
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField(blank=True, null=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nombre
    
    class Meta:
        verbose_name = "Categoría"
        verbose_name_plural = "Categorías"
        ordering = ['nombre']

# Modelo 2: Proveedor
class Proveedor(models.Model):
    nombre = models.CharField(max_length=150)  # Nombre del proveedor
    contacto = models.CharField(max_length=100, blank=True)  # Nombre del contacto, opcional
    telefono = models.CharField(max_length=15, blank=True)  # Teléfono, opcional
    direccion = models.CharField(max_length=255, blank=True)  # Dirección del proveedor
    email = models.EmailField(blank=True)  # Correo electrónico
    empresa = models.CharField(max_length=150, blank=True)  # Nombre de la empresa
    fecha_registro = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.nombre

# Modelo 3: Producto
class Producto(models.Model):
    nombre = models.CharField(max_length=200)
    descripcion = models.TextField()
    precio = models.DecimalField(max_digits=10, decimal_places=2) # Campo decimal para el precio (máx. 10 dígitos, 2 decimales).
    stock = models.IntegerField(default=0) # Cantidad en inventario, valor predeterminado 0.
    categoria = models.ForeignKey(Categoria, on_delete=models.CASCADE) # Relación uno a muchos con Categoria (si se borra la categoría, se borran los productos).
    proveedor = models.ForeignKey(Proveedor, on_delete=models.SET_NULL, null=True, blank=True) # Relación con Proveedor (opcional, si se borra el proveedor, se establece a NULL).
    creado_por = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='productos_creados') # Usuario que creó el producto (opcional, si se borra el usuario, se establece a NULL).
    fecha_creacion = models.DateTimeField(auto_now_add=True) # Fecha y hora de creación (se establece automáticamente al crear).
    activo = models.BooleanField(default=True) # Campo booleano para eliminación lógica (determina si está activo o desactivado).

    def __str__(self):
        return self.nombre # Representación en string del objeto.

# Modelo 4: Cliente
class Cliente(models.Model):
    nombre = models.CharField(max_length=200)  # Nombre del cliente
    apellido = models.CharField(max_length=200)  # Apellido del cliente
    email = models.EmailField(max_length=191, unique=True)  # Email único (no puede repetirse) - max 191 para MySQL utf8mb4
    telefono = models.CharField(max_length=20)  # Teléfono del cliente
    direccion = models.TextField()  # Dirección 
    fecha_registro = models.DateTimeField(auto_now_add=True)  # Fecha de registro automática
    
    def __str__(self):
        return f"{self.nombre} {self.apellido}"  # Muestra nombre completo
    
    # Propiedad que concatena nombre completo
    @property
    def nombre_completo(self):
        return f"{self.nombre} {self.apellido}"
    
    class Meta:
        verbose_name = "Cliente"
        verbose_name_plural = "Clientes"
        ordering = ['apellido', 'nombre']  # Ordena por apellido y luego por nombre


# Modelo 5: Venta (Transacción)
class Venta(models.Model):
    fecha_venta = models.DateTimeField(auto_now_add=True)
    cliente = models.ForeignKey(Cliente, on_delete=models.SET_NULL, null=True, blank=True)
    producto = models.ForeignKey(Producto, on_delete=models.SET_NULL, null=True, blank=True)
    cantidad = models.PositiveIntegerField(default=1)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    vendedor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)

    def save(self, *args, **kwargs):
        # Calcular el total basado en precio del producto y cantidad
        if self.producto and self.cantidad:
            self.total = self.producto.precio * self.cantidad
        
        # Si es una nueva venta (no existe pk), descontar stock
        if not self.pk and self.producto:
            # Verificar que hay stock suficiente
            if self.producto.stock >= self.cantidad:
                # Descontar el stock
                self.producto.stock -= self.cantidad
                self.producto.save()
            else:
                # Si no hay stock suficiente, lanzar un error
                from django.core.exceptions import ValidationError
                raise ValidationError(
                    f'Stock insuficiente. Disponible: {self.producto.stock}, Solicitado: {self.cantidad}'
                )
        
        super().save(*args, **kwargs)

    def _str_(self):
        return f"Venta #{self.id} - Total: ${self.total}"
