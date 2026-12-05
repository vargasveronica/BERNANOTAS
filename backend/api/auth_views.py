
import json

from django.contrib.auth import authenticate, login, logout
from django.http import JsonResponse
from django.views.decorators.csrf import ensure_csrf_cookie, csrf_protect
from django.views.decorators.http import require_GET, require_POST


@ensure_csrf_cookie
@require_GET
def csrf_token(request):
    return JsonResponse({"ok": True})


@csrf_protect
@require_POST
def iniciar_sesion(request):
    try:
        datos = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse(
            {"ok": False, "mensaje": "Solicitud no válida."},
            status=400
        )

    usuario = datos.get("username", "").strip()
    clave = datos.get("password", "")

    if not usuario or not clave:
        return JsonResponse(
            {"ok": False, "mensaje": "Ingresa usuario y contraseña."},
            status=400
        )

    persona = authenticate(
        request,
        username=usuario,
        password=clave
    )

    if persona is None or not persona.is_active:
        return JsonResponse(
            {"ok": False, "mensaje": "Usuario o contraseña incorrectos."},
            status=401
        )

    login(request, persona)

    return JsonResponse({
        "ok": True,
        "usuario": persona.username,
        "es_administrador": persona.is_superuser or persona.is_staff,
    })


@csrf_protect
@require_POST
def cerrar_sesion(request):
    logout(request)
    return JsonResponse({"ok": True})


@require_GET
def usuario_actual(request):
    if not request.user.is_authenticated:
        return JsonResponse(
            {"autenticado": False},
            status=401
        )

    return JsonResponse({
        "autenticado": True,
        "usuario": request.user.username,
        "es_administrador": (
            request.user.is_superuser or request.user.is_staff
        ),
        "grupos": list(
            request.user.groups.values_list("name", flat=True)
        ),
    })
