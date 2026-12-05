
from collections import defaultdict

from django.http import JsonResponse
from django.views.decorators.http import require_GET

from academico.models import (
    Estudiante,
    Curso,
    Calificacion,
    Asistencia,
)


@require_GET
def analisis_institucional(request):

    # PROTECCIÓN: exigir inicio de sesión
    if not request.user.is_authenticated:
        return JsonResponse(
            {"error": "Debes iniciar sesión para acceder."},
            status=401
        )

    estudiantes = list(
        Estudiante.objects.filter(activo=True).select_related("curso")
    )

    cursos = list(Curso.objects.all())

    calificaciones = list(
        Calificacion.objects.select_related(
            "estudiante", "asignatura"
        )
    )

    asistencias = list(
        Asistencia.objects.select_related("estudiante")
    )

    # Rendimiento por estudiante
    notas_estudiantes = defaultdict(list)

    # Rendimiento por curso
    notas_cursos = defaultdict(list)

    # Rendimiento por asignatura
    notas_asignaturas = defaultdict(list)

    for registro in calificaciones:
        nota = float(registro.nota)
        estudiante_id = registro.estudiante_id
        curso = registro.estudiante.curso

        notas_estudiantes[estudiante_id].append(nota)

        if curso:
            nombre_curso = f"{curso.nivel} {curso.paralelo}"
            notas_cursos[nombre_curso].append(nota)

        notas_asignaturas[registro.asignatura.nombre].append(nota)

    promedios_estudiantes = []

    for estudiante_id, notas in notas_estudiantes.items():
        promedio = sum(notas) / len(notas)

        promedios_estudiantes.append({
            "promedio": round(promedio, 2),
            "cantidad_notas": len(notas),
        })

    promedio_general = (
        sum(float(registro.nota) for registro in calificaciones)
        / len(calificaciones)
        if calificaciones else 0
    )

    # Rendimiento por curso
    rendimiento_cursos = []

    for nombre, notas in notas_cursos.items():
        rendimiento_cursos.append({
            "curso": nombre,
            "promedio": round(sum(notas) / len(notas), 2),
            "cantidad_notas": len(notas),
        })

    rendimiento_cursos.sort(
        key=lambda item: item["promedio"],
        reverse=True
    )

    # Rendimiento por asignatura
    rendimiento_asignaturas = []

    for nombre, notas in notas_asignaturas.items():
        rendimiento_asignaturas.append({
            "asignatura": nombre,
            "promedio": round(sum(notas) / len(notas), 2),
            "cantidad_notas": len(notas),
        })

    rendimiento_asignaturas.sort(
        key=lambda item: item["promedio"]
    )

    # Estadísticas de asistencia
    estados = {
        "Presente": 0,
        "Ausente": 0,
        "Atrasado": 0,
        "Justificado": 0,
    }

    for registro in asistencias:
        estado = str(registro.estado).capitalize()

        if estado in estados:
            estados[estado] += 1

    total_asistencias = len(asistencias)

    porcentaje_presentes = (
        estados["Presente"] / total_asistencias * 100
        if total_asistencias else 0
    )

    # Indicadores y recomendaciones
    estudiantes_revision = sum(
        1 for item in promedios_estudiantes
        if item["promedio"] < 7
    )

    recomendaciones = []

    if not calificaciones:
        recomendaciones.append(
            "Todavía no existen calificaciones suficientes "
            "para analizar el rendimiento académico."
        )

    elif estudiantes_revision:
        recomendaciones.append(
            f"Se identificaron {estudiantes_revision} estudiantes "
            "con promedio inferior a 7. Se recomienda revisar "
            "sus resultados y considerar actividades de refuerzo."
        )

    else:
        recomendaciones.append(
            "Los promedios registrados no muestran estudiantes "
            "con resultados inferiores a 7."
        )

    if not asistencias:
        recomendaciones.append(
            "No existen registros de asistencia para evaluar "
            "la participación escolar."
        )

    elif estados["Ausente"] > 0:
        recomendaciones.append(
            f"Se registraron {estados['Ausente']} ausencias. "
            "Conviene revisar su frecuencia y realizar seguimiento."
        )

    if rendimiento_asignaturas:
        asignatura_menor = rendimiento_asignaturas[0]

        recomendaciones.append(
            f"La asignatura con menor promedio registrado es "
            f"{asignatura_menor['asignatura']} "
            f"({asignatura_menor['promedio']}/10). "
            "Se recomienda revisar sus resultados."
        )

    # Respuesta del análisis institucional
    respuesta = {
        "estado": "correcto",
        "indicadores": {
            "estudiantes_activos": len(estudiantes),
            "cursos": len(cursos),
            "calificaciones": len(calificaciones),
            "asistencias": total_asistencias,
            "promedio_general": round(promedio_general, 2),
            "estudiantes_para_revision": estudiantes_revision,
            "porcentaje_presentes": round(porcentaje_presentes, 2),
        },
        "asistencia": estados,
        "rendimiento_cursos": rendimiento_cursos,
        "rendimiento_asignaturas": rendimiento_asignaturas,
        "recomendaciones": recomendaciones,
        "mensaje": (
            "Análisis institucional generado con los registros "
            "disponibles en BERNANOTAS."
        ),
    }

    return JsonResponse(
        respuesta,
        json_dumps_params={"ensure_ascii": False}
    )
