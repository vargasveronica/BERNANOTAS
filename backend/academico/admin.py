
from django.contrib import admin
from .models import (
    Curso,
    Estudiante,
    Asignatura,
    Calificacion,
    Docente,
    HorarioClase
)


# ==========================================
# 1. ADMINISTRAR CURSOS
# ==========================================

@admin.register(Curso)
class CursoAdmin(admin.ModelAdmin):

    list_display = (
        'nivel',
        'paralelo',
        'anio_lectivo',
        'mostrar_asignaturas',
        'total_estudiantes'
    )

    list_filter = (
        'nivel',
        'paralelo',
        'anio_lectivo'
    )

    search_fields = ('nivel', 'paralelo')

    filter_horizontal = ('asignaturas',)

    def mostrar_asignaturas(self, obj):
        return obj.asignaturas.count()

    mostrar_asignaturas.short_description = 'Total asignaturas'

    def total_estudiantes(self, obj):
        return obj.estudiantes.count()

    total_estudiantes.short_description = 'Total estudiantes'


# ==========================================
# 2. ADMINISTRAR ESTUDIANTES
# ==========================================

@admin.register(Estudiante)
class EstudianteAdmin(admin.ModelAdmin):

    list_display = (
        'nombres',
        'apellidos',
        'cedula',
        'curso',
        'correo',
        'activo'
    )

    search_fields = (
        'nombres',
        'apellidos',
        'cedula',
        'correo'
    )

    list_filter = (
        'curso',
        'activo'
    )

    list_per_page = 25


# ==========================================
# 3. ADMINISTRAR ASIGNATURAS
# ==========================================

@admin.register(Asignatura)
class AsignaturaAdmin(admin.ModelAdmin):

    list_display = (
        'nombre',
        'mostrar_cursos',
        'mostrar_docentes'
    )

    search_fields = ('nombre',)

    def mostrar_cursos(self, obj):
        return ', '.join(
            str(curso) for curso in obj.cursos.all()
        )

    mostrar_cursos.short_description = 'Cursos asignados'

    def mostrar_docentes(self, obj):
        return ', '.join(
            str(docente) for docente in obj.docentes.all()
        )

    mostrar_docentes.short_description = 'Docentes asignados'


# ==========================================
# 4. ADMINISTRAR CALIFICACIONES
# ==========================================

@admin.register(Calificacion)
class CalificacionAdmin(admin.ModelAdmin):

    list_display = (
        'estudiante',
        'asignatura',
        'periodo',
        'tipo',
        'nota',
        'fecha'
    )

    list_filter = (
        'periodo',
        'tipo',
        'asignatura',
        'fecha'
    )

    search_fields = (
        'estudiante__nombres',
        'estudiante__apellidos',
        'estudiante__cedula',
        'asignatura__nombre'
    )

    list_per_page = 25


# ==========================================
# 5. ADMINISTRAR DOCENTES
# ==========================================

@admin.register(Docente)
class DocenteAdmin(admin.ModelAdmin):

    list_display = (
        'nombres',
        'apellidos',
        'cedula',
        'correo',
        'telefono',
        'activo'
    )

    search_fields = (
        'nombres',
        'apellidos',
        'cedula',
        'correo'
    )

    list_filter = ('activo',)

    filter_horizontal = ('asignaturas',)


# ==========================================
# 6. ADMINISTRAR HORARIOS
# ==========================================

@admin.register(HorarioClase)
class HorarioClaseAdmin(admin.ModelAdmin):

    list_display = (
        'curso',
        'dia',
        'hora_inicio',
        'hora_fin',
        'asignatura',
        'docente',
        'semana',
        'es_refuerzo'
    )

    list_filter = (
        'curso',
        'dia',
        'asignatura',
        'docente',
        'semana',
        'es_refuerzo'
    )

    search_fields = (
        'curso__nivel',
        'asignatura__nombre',
        'docente__nombres',
        'docente__apellidos'
    )

    list_per_page = 25
