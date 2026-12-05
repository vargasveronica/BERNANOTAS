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


class CursoViewSet(viewsets.ModelViewSet):
    queryset = Curso.objects.all()
    serializer_class = CursoSerializer


class EstudianteViewSet(viewsets.ModelViewSet):
    queryset = Estudiante.objects.all()
    serializer_class = EstudianteSerializer


class AsignaturaViewSet(viewsets.ModelViewSet):
    queryset = Asignatura.objects.all()
    serializer_class = AsignaturaSerializer


class DocenteViewSet(viewsets.ModelViewSet):
    queryset = Docente.objects.all()
    serializer_class = DocenteSerializer


class CalificacionViewSet(viewsets.ModelViewSet):
    queryset = Calificacion.objects.all()
    serializer_class = CalificacionSerializer


class HorarioClaseViewSet(viewsets.ModelViewSet):
    queryset = HorarioClase.objects.all()
    serializer_class = HorarioClaseSerializer

class AsistenciaViewSet(viewsets.ModelViewSet):
    queryset = Asistencia.objects.select_related('estudiante', 'docente').all()
    serializer_class = AsistenciaSerializer