import os
import django

# ================= CONFIGURAR DJANGO =================
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "sistema_tienda.settings")
django.setup()

from django.contrib.auth.models import User
from tienda.models import PerfilUsuario

print("=" * 70)
print("🧾 CREANDO USUARIOs CON ROLES")
print("=" * 70)
print()

# =================== USUARIO: CLIENTE ===================
username_cliente = 'cliente'
password = 'cliente123'

print(f"👤 Creando usuario: {username_cliente}...")
user_cliente, created = User.objects.get_or_create(
    username=username_cliente,
    defaults={
        'email': 'cliente1@tienda.com',
        'first_name': 'Luis',
        'last_name': 'Cliente'
    }
)

if created:
    user_cliente.set_password(password)
    user_cliente.is_staff = False
    user_cliente.is_superuser = False
    user_cliente.save()
    print(f"   ✅ Usuario '{username_cliente}' creado")
else:
    user_cliente.set_password(password)
    user_cliente.save()
    print(f"   ⚠️ Usuario '{username_cliente}' ya existía, contraseña actualizada")

perfil_cliente, created = PerfilUsuario.objects.get_or_create(
    user=user_cliente,
    defaults={
        'rol': 'cliente',
        'telefono': '555-0004',
        'departamento': 'Clientes',
        'activo': True
    }
)

if not created:
    perfil_cliente.rol = 'cliente'
    perfil_cliente.telefono = '555-0004'
    perfil_cliente.departamento = 'Clientes'
    perfil_cliente.activo = True
    perfil_cliente.save()

print(f"   🎭 Rol asignado: CLIENTE")
print(f"   📧 Email: cliente1@tienda.com")
print(f"   🔑 Contraseña: {password}")
print()
print("=" * 70)
print("✅ USUARIO CLIENTE CREADO EXITOSAMENTE")
print("=" * 70)

# ============ USUARIO 1: VENDEDOR ============
username_vendedor = 'vendedor'
password = 'vendedor123'

print(f"👤 Creando usuario: {username_vendedor}...")
# Crear o obtener usuario
user_vendedor, created = User.objects.get_or_create(
    username=username_vendedor,
    defaults={
        'email': 'vendedor@tienda.com',
        'first_name': 'Carlos',
        'last_name': 'Vendedor'
    }
)

if created:
    user_vendedor.set_password(password)
    user_vendedor.is_staff = False  # No puede acceder a /admin/
    user_vendedor.is_superuser = False
    user_vendedor.save()
    print(f"   ✅ Usuario '{username_vendedor}' creado")
else:
    user_vendedor.set_password(password)
    user_vendedor.save()
    print(f"   ⚠️  Usuario '{username_vendedor}' ya existía, contraseña actualizada")

# Crear o actualizar perfil de vendedor
perfil_vendedor, created = PerfilUsuario.objects.get_or_create(
    user=user_vendedor,
    defaults={
        'rol': 'vendedor',
        'telefono': '555-0001',
        'departamento': 'Ventas',
        'activo': True
    }
)

if not created:
    perfil_vendedor.rol = 'vendedor'
    perfil_vendedor.telefono = '555-0001'
    perfil_vendedor.departamento = 'Ventas'
    perfil_vendedor.activo = True
    perfil_vendedor.save()

print(f"   🎭 Rol asignado: VENDEDOR")
print(f"   📧 Email: vendedor@tienda.com")
print(f"   🔑 Contraseña: {password}")
print()


# ============ USUARIO 2: GERENTE ============
username_gerente = 'gerente'
password = 'gerente123'

print(f"👤 Creando usuario: {username_gerente}...")
user_gerente, created = User.objects.get_or_create(
    username=username_gerente,
    defaults={
        'email': 'gerente@tienda.com',
        'first_name': 'María',
        'last_name': 'Gerente'
    }
)

if created:
    user_gerente.set_password(password)
    user_gerente.is_staff = False  # No puede acceder a /admin/
    user_gerente.is_superuser = False
    user_gerente.save()
    print(f"   ✅ Usuario '{username_gerente}' creado")
else:
    user_gerente.set_password(password)
    user_gerente.save()
    print(f"   ⚠️  Usuario '{username_gerente}' ya existía, contraseña actualizada")

# Crear o actualizar perfil de gerente
perfil_gerente, created = PerfilUsuario.objects.get_or_create(
    user=user_gerente,
    defaults={
        'rol': 'gerente',
        'telefono': '555-0002',
        'departamento': 'Gerencia',
        'activo': True
    }
)

if not created:
    perfil_gerente.rol = 'gerente'
    perfil_gerente.telefono = '555-0002'
    perfil_gerente.departamento = 'Gerencia'
    perfil_gerente.activo = True
    perfil_gerente.save()

print(f"   🎭 Rol asignado: GERENTE")
print(f"   📧 Email: gerente@tienda.com")
print(f"   🔑 Contraseña: {password}")
print()


# ============ USUARIO 3: ADMINISTRADOR ============
username_administrador = 'administrador'
password = 'admin123'

print(f"👤 Creando usuario: {username_administrador}...")
user_admin, created = User.objects.get_or_create(
    username=username_administrador,
    defaults={
        'email': 'administrador@tienda.com',
        'first_name': 'Juan',
        'last_name': 'Administrador'
    }
)

if created:
    user_admin.set_password(password)
    user_admin.is_staff = True  # Puede acceder a /admin/
    user_admin.is_superuser = False  # No es superusuario total
    user_admin.save()
    print(f"   ✅ Usuario '{username_administrador}' creado")
else:
    user_admin.set_password(password)
    user_admin.is_staff = True
    user_admin.save()
    print(f"   ⚠️  Usuario '{username_administrador}' ya existía, contraseña actualizada")

# Crear o actualizar perfil de administrador
perfil_admin, created = PerfilUsuario.objects.get_or_create(
    user=user_admin,
    defaults={
        'rol': 'administrador',
        'telefono': '555-0003',
        'departamento': 'Administración',
        'activo': True
    }
)

if not created:
    perfil_admin.rol = 'administrador'
    perfil_admin.telefono = '555-0003'
    perfil_admin.departamento = 'Administración'
    perfil_admin.activo = True
    perfil_admin.save()

print(f"   🎭 Rol asignado: ADMINISTRADOR")
print(f"   📧 Email: administrador@tienda.com")
print(f"   🔑 Contraseña: {password}")
print()


# ============ MANTENER SUPERUSUARIO ADMIN ============
print("👤 Verificando superusuario 'admin'...")
try:
    user_super = User.objects.get(username='admin')
    print(f"   ✅ Superusuario 'admin' ya existe")
    print(f"   🔑 Contraseña: admin123")
    print(f"   ⭐ Nota: El superusuario tiene acceso total sin restricciones")
except User.DoesNotExist:
    print("   ⚠️  Superusuario 'admin' no existe")
    print("   💡 Créalo con: python manage.py createsuperuser")

print()
print("=" * 70)
print("✅ USUARIOS CON ROLES CREADOS EXITOSAMENTE")
print("=" * 70)
print()
print("📊 RESUMEN DE PERMISOS:")
print()
print("┌────────────────┬─────────┬─────────┬──────────┬──────────────┐")
print("│ USUARIO        │ VER     │ CREAR   │ EDITAR   │ ELIMINAR     │")
print("├────────────────┼─────────┼─────────┼──────────┼──────────────┤")
print("│ vendedor       │ ✅ SÍ   │ ❌ NO   │ ❌ NO    │ ❌ NO        │")
print("│ gerente        │ ✅ SÍ   │ ✅ SÍ   │ ✅ SÍ    │ ❌ NO        │")
print("│ administrador  │ ✅ SÍ   │ ✅ SÍ   │ ✅ SÍ    │ ✅ SÍ        │")
print("│ admin (super)  │ ✅ SÍ   │ ✅ SÍ   │ ✅ SÍ    │ ✅ SÍ        │")
print("└────────────────┴─────────┴─────────┴──────────┴──────────────┘")
print()
print("🔐 CREDENCIALES:")
print("   • Vendedor:      vendedor / vendedor123")
print("   • Gerente:       gerente / gerente123")
print("   • Administrador: administrador / admin123")
print("   • Superusuario:  admin / admin123")
print()
print("💡 PRUEBA EL SISTEMA:")
print("   1. Login con 'vendedor' → Solo puede VER")
print("   2. Login con 'gerente' → Puede VER, CREAR y EDITAR")
print("   3. Login con 'administrador' → Puede hacer TODO")
print()
