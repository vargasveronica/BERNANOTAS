from rest_framework.permissions import BasePermission, SAFE_METHODS


def usuario_activo(request):
    return bool(
        request.user
        and request.user.is_authenticated
        and request.user.is_active
    )


def pertenece_a(usuario, grupos):
    return usuario.groups.filter(name__in=grupos).exists()


class EsAdministrador(BasePermission):
    message = "No tienes permisos de administrador."

    def has_permission(self, request, view):
        return usuario_activo(request) and (
            request.user.is_superuser
            or request.user.is_staff
            or pertenece_a(request.user, ["Administradores"])
        )


class EsPersonalAutorizado(BasePermission):
    message = "No tienes autorización para esta operación."

    def has_permission(self, request, view):
        return usuario_activo(request) and (
            request.user.is_superuser
            or request.user.is_staff
            or pertenece_a(
                request.user,
                ["Administradores", "Docentes", "Personal"]
            )
        )


class PuedeConsultarInformacionAcademica(BasePermission):
    message = "No tienes permiso para consultar esta información."

    def has_permission(self, request, view):
        return usuario_activo(request) and (
            request.user.is_superuser
            or request.user.is_staff
            or pertenece_a(
                request.user,
                ["Administradores", "Docentes", "Personal"]
            )
        )


class PermisoAcademico(BasePermission):
    message = "Tu rol no tiene autorización para esta operación."

    MODULOS_DOCENTE = {
        "CalificacionViewSet",
        "AsistenciaViewSet",
    }

    MODULOS_LECTURA = {
        "CursoViewSet",
        "EstudianteViewSet",
        "AsignaturaViewSet",
        "DocenteViewSet",
        "CalificacionViewSet",
        "HorarioClaseViewSet",
        "AsistenciaViewSet",
    }

    def has_permission(self, request, view):
        if not usuario_activo(request):
            return False

        usuario = request.user

        if usuario.is_superuser or usuario.is_staff:
            return True

        grupos = set(
            usuario.groups.values_list("name", flat=True)
        )

        if "Administradores" in grupos:
            return True

        modulo = view.__class__.__name__

        if modulo not in self.MODULOS_LECTURA:
            return False

        if "Docentes" in grupos:
            if request.method in SAFE_METHODS:
                return True

            return (
                modulo in self.MODULOS_DOCENTE
                and request.method in ["POST", "PUT", "PATCH"]
            )

        if "Personal" in grupos:
            return request.method in SAFE_METHODS

        return False
