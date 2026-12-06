from rest_framework import viewsets

from academico.models import (
    Curso,
    Estudiante,
    Asignatura,
    Docente,
    Calificacion,
    HorarioClase,
    Asistencia,
)

from .serializers import (
    CursoSerializer,
    EstudianteSerializer,
    AsignaturaSerializer,
    DocenteSerializer,
    CalificacionSerializer,
    HorarioClaseSerializer,
    AsistenciaSerializer,
)

from .permissions import PermisoAcademico


class CursoViewSet(viewsets.ModelViewSet):
    queryset = Curso.objects.all()
    serializer_class = CursoSerializer
    permission_classes = [PermisoAcademico]


class EstudianteViewSet(viewsets.ModelViewSet):
    queryset = Estudiante.objects.all()
    serializer_class = EstudianteSerializer
    permission_classes = [PermisoAcademico]


class AsignaturaViewSet(viewsets.ModelViewSet):
    queryset = Asignatura.objects.all()
    serializer_class = AsignaturaSerializer
    permission_classes = [PermisoAcademico]


class DocenteViewSet(viewsets.ModelViewSet):
    queryset = Docente.objects.all()
    serializer_class = DocenteSerializer
    permission_classes = [PermisoAcademico]


class CalificacionViewSet(viewsets.ModelViewSet):
    queryset = Calificacion.objects.all()
    serializer_class = CalificacionSerializer
    permission_classes = [PermisoAcademico]


class HorarioClaseViewSet(viewsets.ModelViewSet):
    queryset = HorarioClase.objects.all()
    serializer_class = HorarioClaseSerializer
    permission_classes = [PermisoAcademico]


class AsistenciaViewSet(viewsets.ModelViewSet):
    queryset = Asistencia.objects.select_related(
        "estudiante", "docente"
    ).all()
    serializer_class = AsistenciaSerializer
    permission_classes = [PermisoAcademico]
