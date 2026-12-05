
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

from .auth_views import (
    csrf_token,
    iniciar_sesion,
    cerrar_sesion,
    usuario_actual,
)


router = DefaultRouter()

router.register("asistencias", AsistenciaViewSet, basename="asistencia")
router.register("cursos", CursoViewSet)
router.register("estudiantes", EstudianteViewSet, basename="estudiante")
router.register("asignaturas", AsignaturaViewSet)
router.register("docentes", DocenteViewSet)
router.register("calificaciones", CalificacionViewSet)
router.register("horarios", HorarioClaseViewSet)


urlpatterns = [
    # Autenticación
    path("auth/csrf/", csrf_token, name="csrf-token"),
    path("auth/login/", iniciar_sesion, name="login"),
    path("auth/logout/", cerrar_sesion, name="logout"),
    path("auth/me/", usuario_actual, name="usuario-actual"),

    # Inteligencia artificial
    path("ia/analisis/", analisis_institucional, name="ia-analisis"),

    # API académica
    path("", include(router.urls)),
]
