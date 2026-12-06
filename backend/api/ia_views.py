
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
    """
    Motor de inteligencia académica de BERNANOTAS.
    Analiza el rendimiento y la asistencia institucional.
    """

    # 1. SEGURIDAD: VERIFICAR SESIÓN
    if not request.user.is_authenticated or not request.user.is_active:
        return JsonResponse(
            {"error": "Debes iniciar sesión para acceder."},
            status=401
        )

    # 2. SEGURIDAD: VERIFICAR ROL AUTORIZADO
    autorizado = (
        request.user.is_superuser
        or request.user.is_staff
        or request.user.groups.filter(
            name__in=["Administradores", "Docentes"]
        ).exists()
    )

    if not autorizado:
        return JsonResponse(
            {
                "error": (
                    "No tienes autorización para acceder "
                    "al análisis institucional."
                )
            },
            status=403
        )

    # 3. OBTENER INFORMACIÓN
    estudiantes = list(
        Estudiante.objects.filter(activo=True).select_related("curso")
    )

    cursos = list(Curso.objects.all())

    calificaciones = list(
        Calificacion.objects.filter(
            estudiante__activo=True
        ).select_related(
            "estudiante",
            "estudiante__curso",
            "asignatura"
        )
    )

    asistencias = list(
        Asistencia.objects.filter(
            estudiante__activo=True
        ).select_related(
            "estudiante",
            "estudiante__curso"
        )
    )

    # 4. ORGANIZAR CALIFICACIONES
    notas_estudiantes = defaultdict(list)
    notas_cursos = defaultdict(list)
    notas_asignaturas = defaultdict(list)
    notas_periodos = defaultdict(list)

    for registro in calificaciones:
        nota = float(registro.nota)
        estudiante_id = registro.estudiante_id
        curso = registro.estudiante.curso
        asignatura = registro.asignatura.nombre
        periodo = str(registro.periodo)

        notas_estudiantes[estudiante_id].append(nota)
        notas_asignaturas[asignatura].append(nota)
        notas_periodos[periodo].append(nota)

        if curso:
            nombre_curso = f"{curso.nivel} {curso.paralelo}"
            notas_cursos[nombre_curso].append(nota)

    # 5. PROMEDIO GENERAL
    total_calificaciones = len(calificaciones)

    promedio_general = (
        sum(float(item.nota) for item in calificaciones)
        / total_calificaciones
        if total_calificaciones else 0
    )

    estudiantes_con_notas = len(notas_estudiantes)

    estudiantes_para_revision = sum(
        1
        for notas in notas_estudiantes.values()
        if sum(notas) / len(notas) < 7
    )

    estudiantes_sin_calificaciones = max(
        0,
        len(estudiantes) - estudiantes_con_notas
    )

    # 6. RENDIMIENTO POR CURSO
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

    # 7. RENDIMIENTO POR ASIGNATURA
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

    # 8. COMPARACIÓN DE PERÍODOS
    nombres_periodos = {
        "1": "Primer trimestre",
        "2": "Segundo trimestre",
        "3": "Tercer trimestre",
    }

    comparacion_periodos = []

    for numero, nombre in nombres_periodos.items():
        notas = notas_periodos.get(numero, [])

        comparacion_periodos.append({
            "periodo": numero,
            "nombre": nombre,
            "promedio": round(
                sum(notas) / len(notas), 2
            ) if notas else 0,
            "cantidad_notas": len(notas),
        })

    # 9. ANÁLISIS DE ASISTENCIA
    estados = {
        "Presente": 0,
        "Ausente": 0,
        "Atrasado": 0,
        "Justificado": 0,
    }

    asistencias_por_estudiante = defaultdict(
        lambda: {
            "Presente": 0,
            "Ausente": 0,
            "Atrasado": 0,
            "Justificado": 0,
        }
    )

    for registro in asistencias:
        estado = str(registro.estado).strip().capitalize()

        if estado in estados:
            estados[estado] += 1
            asistencias_por_estudiante[
                registro.estudiante_id
            ][estado] += 1

    total_asistencias = len(asistencias)

    porcentaje_presentes = (
        estados["Presente"] / total_asistencias * 100
        if total_asistencias else 0
    )

    estudiantes_con_ausencias_recurrentes = sum(
        1
        for datos in asistencias_por_estudiante.values()
        if datos["Ausente"] >= 3
    )

    estudiantes_con_atrasos_recurrentes = sum(
        1
        for datos in asistencias_por_estudiante.values()
        if datos["Atrasado"] >= 3
    )

    estudiantes_sin_asistencia = max(
        0,
        len(estudiantes) - len(asistencias_por_estudiante)
    )

    # 10. GENERAR ALERTAS
    alertas_academicas = []

    if estudiantes_para_revision > 0:
        alertas_academicas.append({
            "tipo": "rendimiento",
            "nivel": "advertencia",
            "cantidad": estudiantes_para_revision,
            "mensaje": (
                "Existen estudiantes con promedio inferior a 7. "
                "Se recomienda revisar sus resultados y "
                "organizar actividades de refuerzo."
            ),
        })

    if estudiantes_sin_calificaciones > 0:
        alertas_academicas.append({
            "tipo": "calificaciones",
            "nivel": "informacion",
            "cantidad": estudiantes_sin_calificaciones,
            "mensaje": (
                "Existen estudiantes activos sin "
                "calificaciones registradas."
            ),
        })

    if estudiantes_con_ausencias_recurrentes > 0:
        alertas_academicas.append({
            "tipo": "asistencia",
            "nivel": "advertencia",
            "cantidad": estudiantes_con_ausencias_recurrentes,
            "mensaje": (
                "Se detectaron estudiantes con tres o más "
                "ausencias registradas."
            ),
        })

    if estudiantes_con_atrasos_recurrentes > 0:
        alertas_academicas.append({
            "tipo": "atrasos",
            "nivel": "informacion",
            "cantidad": estudiantes_con_atrasos_recurrentes,
            "mensaje": (
                "Se detectaron estudiantes con tres o más "
                "atrasos registrados."
            ),
        })

    # 11. RECOMENDACIONES
    recomendaciones = []

    if not calificaciones:
        recomendaciones.append(
            "Todavía no existen calificaciones suficientes "
            "para analizar el rendimiento académico."
        )
    elif estudiantes_para_revision > 0:
        recomendaciones.append(
            "Planificar actividades de refuerzo académico "
            "para los estudiantes que presentan promedios "
            "inferiores a 7."
        )
    else:
        recomendaciones.append(
            "Los promedios registrados no muestran estudiantes "
            "con resultados inferiores a 7."
        )

    if estudiantes_sin_calificaciones > 0:
        recomendaciones.append(
            "Verificar que todos los estudiantes activos "
            "tengan sus evaluaciones registradas."
        )

    if not asistencias:
        recomendaciones.append(
            "Comenzar el registro de asistencia para disponer "
            "de información sobre la participación escolar."
        )
    elif estudiantes_con_ausencias_recurrentes > 0:
        recomendaciones.append(
            "Realizar seguimiento a las ausencias recurrentes "
            "y revisar sus justificaciones."
        )

    if rendimiento_asignaturas:
        asignatura_menor = rendimiento_asignaturas[0]

        recomendaciones.append(
            f"Revisar las estrategias de enseñanza de "
            f"{asignatura_menor['asignatura']}, que presenta "
            f"el promedio más bajo: "
            f"{asignatura_menor['promedio']}/10."
        )

    if rendimiento_cursos:
        mejor_curso = rendimiento_cursos[0]

        recomendaciones.append(
            f"El curso con mayor promedio registrado es "
            f"{mejor_curso['curso']}, con "
            f"{mejor_curso['promedio']}/10."
        )

    # 12. INDICADORES
    indicadores = {
        "estudiantes_activos": len(estudiantes),
        "cursos": len(cursos),
        "calificaciones": total_calificaciones,
        "asistencias": total_asistencias,
        "promedio_general": round(promedio_general, 2),
        "estudiantes_para_revision": estudiantes_para_revision,
        "estudiantes_sin_calificaciones": estudiantes_sin_calificaciones,
        "porcentaje_presentes": round(porcentaje_presentes, 2),
        "estudiantes_con_ausencias_recurrentes": (
            estudiantes_con_ausencias_recurrentes
        ),
        "estudiantes_con_atrasos_recurrentes": (
            estudiantes_con_atrasos_recurrentes
        ),
        "estudiantes_sin_asistencia": estudiantes_sin_asistencia,
    }

    # 13. RESPUESTA FINAL
    respuesta = {
        "estado": "correcto",
        "motor": "BERNANOTAS Inteligencia Académica",
        "version": "2.0",
        "indicadores": indicadores,
        "asistencia": estados,
        "rendimiento_cursos": rendimiento_cursos,
        "rendimiento_asignaturas": rendimiento_asignaturas,
        "comparacion_periodos": comparacion_periodos,
        "alertas_academicas": alertas_academicas,
        "recomendaciones": recomendaciones,
        "mensaje": (
            "Análisis institucional generado correctamente "
            "con los registros disponibles en BERNANOTAS."
        ),
    }

    return JsonResponse(
        respuesta,
        json_dumps_params={"ensure_ascii": False}
    )
