
import json

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from django.views.decorators.http import require_GET, require_POST


@require_GET
@ensure_csrf_cookie
def verificar_sesion(request):
    usuario = request.user

    return JsonResponse({
        "autenticado": usuario.is_authenticated,
        "usuario": usuario.username if usuario.is_authenticated else None,
        "es_administrador": usuario.is_staff if usuario.is_authenticated else False
    })


@require_POST
@csrf_protect
def iniciar_sesion(request):
    try:
        datos = json.loads(request.body or "{}")

        usuario = datos.get("usuario", "").strip()
        contrasena = datos.get("contrasena", "")

        if not usuario or not contrasena:
            return JsonResponse({
                "error": "Completa el usuario y la contraseña."
            }, status=400)

        user = authenticate(
            request,
            username=usuario,
            password=contrasena
        )

        if user is None:
            return JsonResponse({
                "error": "Usuario o contraseña incorrectos."
            }, status=401)

        if not user.is_active:
            return JsonResponse({
                "error": "La cuenta está desactivada."
            }, status=403)

        login(request, user)

        return JsonResponse({
            "mensaje": "Inicio de sesión exitoso.",
            "usuario": user.username,
            "es_administrador": user.is_staff
        })

    except (json.JSONDecodeError, TypeError):
        return JsonResponse({
            "error": "Los datos enviados no son válidos."
        }, status=400)


@require_POST
@csrf_protect
@login_required
def cerrar_sesion(request):
    logout(request)

    return JsonResponse({
        "mensaje": "Sesión cerrada correctamente."
    })
