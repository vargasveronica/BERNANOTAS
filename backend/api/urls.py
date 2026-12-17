
from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    CursoViewSet,
    EstudianteViewSet,
    AsignaturaViewSet,
    DocenteViewSet,
    CalificacionViewSet,
    HorarioClaseViewSet,
    AsistenciaViewSet,
)

from .ia_views import analisis_institucional

from .ia_asistentes import (
    asistente_estudiantil,
    asistente_docente,
    asistente_representante,
)

from .auth_views import (
    csrf_token,
    iniciar_sesion,
    cerrar_sesion,
    usuario_actual,
)

# Configuracion del router academico
router = DefaultRouter()

router.register("asistencias", AsistenciaViewSet, basename="asistencia")
router.register("cursos", CursoViewSet)
router.register("estudiantes", EstudianteViewSet, basename="estudiante")
router.register("asignaturas", AsignaturaViewSet)
router.register("docentes", DocenteViewSet)
router.register("calificaciones", CalificacionViewSet)
router.register("horarios", HorarioClaseViewSet)

# Rutas principales de la API
urlpatterns = [
    # Autenticacion y seguridad
    path("auth/csrf/", csrf_token, name="csrf-token"),
    path("auth/login/", iniciar_sesion, name="login"),
    path("auth/logout/", cerrar_sesion, name="logout"),
    path("auth/me/", usuario_actual, name="usuario-actual"),

    # Inteligencia artificial
    path("ia/analisis/", analisis_institucional, name="ia-analisis"),
    path("ia/estudiantil/", asistente_estudiantil, name="ia-estudiantil"),
    path("ia/docente/", asistente_docente, name="ia-docente"),
    path(
        "ia/representantes/",
        asistente_representante,
        name="ia-representantes"
    ),

    # Gestion academica
    path("", include(router.urls)),
]
