
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Q, Avg, Count
from django.views.decorators.http import require_POST

from .models import (
    Curso,
    Estudiante,
    Asignatura,
    Docente,
    Calificacion,
    HorarioClase,
)

from .forms import EstudianteForm


# ==========================================
# 1. INICIO - PANEL PRINCIPAL
# ==========================================

def inicio(request):

    contexto = {
        'total_cursos': Curso.objects.count(),
        'total_estudiantes': Estudiante.objects.count(),
        'total_asignaturas': Asignatura.objects.count(),
        'total_docentes': Docente.objects.count(),
        'total_calificaciones': Calificacion.objects.count(),
        'total_horarios': HorarioClase.objects.count(),
        'estudiantes_activos': Estudiante.objects.filter(
            activo=True
        ).count(),
    }

    return render(request, 'dashboard.html', contexto)


# ==========================================
# 2. LISTA DE ESTUDIANTES
# ==========================================

def lista_estudiantes(request):

    cursos = Curso.objects.all().order_by(
        'nivel', 'paralelo'
    )

    curso_id = request.GET.get('curso', '').strip()
    busqueda = request.GET.get('buscar', '').strip()

    estudiantes = Estudiante.objects.select_related(
        'curso'
    ).all()

    if curso_id:
        estudiantes = estudiantes.filter(
            curso_id=curso_id
        )

    if busqueda:
        estudiantes = estudiantes.filter(
            Q(nombres__icontains=busqueda) |
            Q(apellidos__icontains=busqueda) |
            Q(cedula__icontains=busqueda)
        )

    estudiantes = estudiantes.order_by(
        'apellidos', 'nombres'
    )

    contexto = {
        'estudiantes': estudiantes,
        'cursos': cursos,
        'curso_seleccionado': curso_id,
        'busqueda': busqueda,
        'total_estudiantes': estudiantes.count(),
    }

    return render(
        request,
        'estudiantes.html',
        contexto
    )


# ==========================================
# 3. CREAR ESTUDIANTE
# ==========================================

def crear_estudiante(request):

    if request.method == 'POST':

        formulario = EstudianteForm(request.POST)

        if formulario.is_valid():

            estudiante = formulario.save()

            messages.success(
                request,
                f'Estudiante {estudiante.apellidos} '
                f'{estudiante.nombres} registrado correctamente.'
            )

            return redirect(
                f'/estudiantes/?curso={estudiante.curso_id}'
            )

        messages.error(
            request,
            'Revisa los datos ingresados.'
        )

    else:
        formulario = EstudianteForm()

    return render(
        request,
        'formulario_estudiante.html',
        {
            'formulario': formulario,
            'titulo': 'Registrar estudiante',
        }
    )


# ==========================================
# 4. EDITAR ESTUDIANTE
# ==========================================

def editar_estudiante(request, id):

    estudiante = get_object_or_404(
        Estudiante,
        pk=id
    )

    if request.method == 'POST':

        formulario = EstudianteForm(
            request.POST,
            instance=estudiante
        )

        if formulario.is_valid():

            estudiante = formulario.save()

            messages.success(
                request,
                'Estudiante actualizado correctamente.'
            )

            return redirect(
                f'/estudiantes/?curso={estudiante.curso_id}'
            )

        messages.error(
            request,
            'No se pudieron guardar los cambios.'
        )

    else:

        formulario = EstudianteForm(
            instance=estudiante
        )

    return render(
        request,
        'formulario_estudiante.html',
        {
            'formulario': formulario,
            'titulo': 'Editar estudiante',
        }
    )


# ==========================================
# 5. ELIMINAR ESTUDIANTE
# ==========================================

@require_POST
def eliminar_estudiante(request, id):

    estudiante = get_object_or_404(
        Estudiante,
        pk=id
    )

    curso_id = estudiante.curso_id

    nombre = f'{estudiante.apellidos} {estudiante.nombres}'

    estudiante.delete()

    messages.success(
        request,
        f'El estudiante {nombre} fue eliminado correctamente.'
    )

    return redirect(
        f'/estudiantes/?curso={curso_id}'
    )


# ==========================================
# 6. LISTA DE CURSOS
# ==========================================

def lista_cursos(request):

    cursos = Curso.objects.prefetch_related(
        'asignaturas'
    ).annotate(
        cantidad_estudiantes=Count('estudiantes')
    ).order_by(
        'nivel', 'paralelo'
    )

    contexto = {
        'cursos': cursos,
        'total_cursos': cursos.count(),
    }

    return render(
        request,
        'cursos.html',
        contexto
    )


# ==========================================
# 7. LISTA DE ASIGNATURAS
# ==========================================

def lista_asignaturas(request):

    asignaturas = Asignatura.objects.prefetch_related(
        'cursos',
        'docentes'
    ).all()

    return render(
        request,
        'asignaturas.html',
        {
            'asignaturas': asignaturas,
            'total_asignaturas': asignaturas.count(),
        }
    )


# ==========================================
# 8. LISTA DE DOCENTES
# ==========================================

def lista_docentes(request):

    docentes = Docente.objects.prefetch_related(
        'asignaturas'
    ).filter(
        activo=True
    )

    return render(
        request,
        'docentes.html',
        {
            'docentes': docentes,
            'total_docentes': docentes.count(),
        }
    )


# ==========================================
# 9. CALIFICACIONES
# ==========================================

def lista_calificaciones(request):

    calificaciones = Calificacion.objects.select_related(
        'estudiante',
        'estudiante__curso',
        'asignatura'
    ).all()

    curso_id = request.GET.get('curso', '').strip()
    estudiante_id = request.GET.get('estudiante', '').strip()
    periodo = request.GET.get('periodo', '').strip()

    if curso_id:
        calificaciones = calificaciones.filter(
            estudiante__curso_id=curso_id
        )

    if estudiante_id:
        calificaciones = calificaciones.filter(
            estudiante_id=estudiante_id
        )

    if periodo:
        calificaciones = calificaciones.filter(
            periodo=periodo
        )

    contexto = {
        'calificaciones': calificaciones,
        'cursos': Curso.objects.all(),
        'estudiantes': Estudiante.objects.all(),
        'curso_seleccionado': curso_id,
        'estudiante_seleccionado': estudiante_id,
        'periodo_seleccionado': periodo,
    }

    return render(
        request,
        'calificaciones.html',
        contexto
    )


# ==========================================
# 10. ESTADÍSTICAS
# ==========================================

def estadisticas(request):

    promedio_general = Calificacion.objects.aggregate(
        promedio=Avg('nota')
    )['promedio']

    promedios = Estudiante.objects.annotate(
        promedio=Avg('calificaciones__nota')
    ).select_related(
        'curso'
    ).order_by(
        '-promedio'
    )

    cursos = Curso.objects.annotate(
        cantidad_estudiantes=Count('estudiantes')
    )

    contexto = {
        'promedio_general': promedio_general or 0,
        'promedios': promedios,
        'cursos': cursos,
        'total_estudiantes': Estudiante.objects.count(),
    }

    return render(
        request,
        'estadisticas.html',
        contexto
    )


# ==========================================
# 11. HORARIOS
# ==========================================

def lista_horarios(request):

    horarios = HorarioClase.objects.select_related(
        'curso',
        'asignatura',
        'docente'
    ).all()

    curso_id = request.GET.get('curso', '').strip()

    if curso_id:
        horarios = horarios.filter(
            curso_id=curso_id
        )

    contexto = {
        'horarios': horarios,
        'cursos': Curso.objects.all(),
        'curso_seleccionado': curso_id,
    }

    return render(
        request,
        'horarios.html',
        contexto
    )
