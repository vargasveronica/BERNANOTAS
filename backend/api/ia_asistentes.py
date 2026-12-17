
import json

from django.http import JsonResponse
from django.views.decorators.http import require_POST, require_GET

from academico.models import (
    RepresentanteEstudiante,
    Calificacion,
    Asistencia,
)


def usuario_activo(request):
    usuario = request.user
    return usuario.is_authenticated and usuario.is_active


def autorizado(request, docente=False):
    if not usuario_activo(request):
        return False

    if not docente:
        return True

    usuario = request.user

    return (
        usuario.is_superuser
        or usuario.is_staff
        or usuario.groups.filter(
            name__in=[
                "Administradores",
                "Administrador",
                "Docentes",
                "Docente",
            ]
        ).exists()
    )


def leer_datos(request):
    try:
        datos = json.loads(request.body)
        return datos if isinstance(datos, dict) else None
    except (json.JSONDecodeError, UnicodeDecodeError):
        return None


@require_POST
def asistente_estudiantil(request):
    if not autorizado(request):
        return JsonResponse(
            {"error": "Debes iniciar sesión."},
            status=401
        )

    datos = leer_datos(request)

    if datos is None:
        return JsonResponse(
            {"error": "La solicitud no es válida."},
            status=400
        )

    pregunta = str(datos.get("pregunta", "")).strip()

    if not pregunta or len(pregunta) > 2000:
        return JsonResponse(
            {"error": "Escribe una pregunta de hasta 2000 caracteres."},
            status=400
        )

    respuesta = (
        "¡Vamos a aprender paso a paso!\n\n"
        f"Tema de consulta: {pregunta}\n\n"
        "1. IDENTIFICA: reconoce las palabras y conceptos principales "
        "de tu pregunta.\n\n"
        "2. COMPRENDE: divide el tema en partes pequeñas y busca "
        "qué significa cada concepto.\n\n"
        "3. PRACTICA: intenta explicar el tema con tus propias palabras "
        "y utiliza un ejemplo.\n\n"
        "4. COMPRUEBA: revisa si puedes explicar el tema sin consultar "
        "tus apuntes.\n\n"
        "Esta es una guía de estudio inicial. Para generar respuestas "
        "personalizadas mediante un modelo externo de IA se requiere "
        "configurar un proveedor de inteligencia artificial."
    )

    return JsonResponse({
        "ok": True,
        "asistente": "BERNANOTAS Estudiantil",
        "respuesta": respuesta
    })


@require_POST
def asistente_docente(request):
    if not autorizado(request, docente=True):
        return JsonResponse(
            {"error": "No tienes permisos para acceder al asistente docente."},
            status=403
        )

    datos = leer_datos(request)

    if datos is None:
        return JsonResponse(
            {"error": "La solicitud no es válida."},
            status=400
        )

    herramienta = str(datos.get("herramienta", "")).strip()
    asignatura = str(datos.get("asignatura", "")).strip()
    detalles = str(datos.get("detalles", "")).strip()

    if herramienta not in [
        "planificacion",
        "actividad",
        "evaluacion"
    ]:
        return JsonResponse(
            {"error": "Selecciona una herramienta válida."},
            status=400
        )

    if not asignatura or len(asignatura) > 200:
        return JsonResponse(
            {"error": "Escribe una asignatura válida."},
            status=400
        )

    if len(detalles) > 2000:
        return JsonResponse(
            {"error": "Las indicaciones no pueden superar 2000 caracteres."},
            status=400
        )

    if herramienta == "planificacion":
        respuesta = (
            "PLANIFICACIÓN DE CLASE\n\n"
            f"Asignatura: {asignatura}\n"
            f"Indicaciones: {detalles or 'Sin indicaciones adicionales'}\n\n"
            "1. Objetivo de aprendizaje:\n"
            "Definir el conocimiento o destreza que se espera desarrollar.\n\n"
            "2. Inicio:\n"
            "Activar conocimientos previos mediante preguntas motivadoras.\n\n"
            "3. Desarrollo:\n"
            "Explicar el contenido y realizar actividades guiadas.\n\n"
            "4. Consolidación:\n"
            "Resolver ejercicios y aplicar lo aprendido.\n\n"
            "5. Evaluación:\n"
            "Comprobar el aprendizaje mediante una actividad práctica."
        )

    elif herramienta == "actividad":
        respuesta = (
            "PROPUESTA DE ACTIVIDAD EDUCATIVA\n\n"
            f"Asignatura: {asignatura}\n"
            f"Indicaciones: {detalles or 'Sin indicaciones adicionales'}\n\n"
            "Actividad 1: Exploración de conocimientos previos.\n"
            "Actividad 2: Investigación y comprensión del contenido.\n"
            "Actividad 3: Resolución de ejercicios prácticos.\n"
            "Actividad 4: Trabajo colaborativo.\n"
            "Actividad 5: Socialización de resultados.\n\n"
            "Evaluación: participación, comprensión y aplicación."
        )

    else:
        respuesta = (
            "PROPUESTA DE EVALUACIÓN\n\n"
            f"Asignatura: {asignatura}\n"
            f"Indicaciones: {detalles or 'Sin indicaciones adicionales'}\n\n"
            "1. Preguntas de selección múltiple.\n"
            "2. Preguntas de verdadero o falso.\n"
            "3. Ejercicios de aplicación.\n"
            "4. Preguntas de respuesta corta.\n"
            "5. Actividad de reflexión.\n\n"
            "Criterios de evaluación:\n"
            "- Comprensión del contenido.\n"
            "- Aplicación de conocimientos.\n"
            "- Claridad de las respuestas.\n"
            "- Resolución de problemas."
        )

    return JsonResponse({
        "ok": True,
        "asistente": "BERNANOTAS Docente",
        "respuesta": respuesta
    })


@require_GET
def asistente_representante(request):
    if not usuario_activo(request):
        return JsonResponse(
            {"error": "Debes iniciar sesión."},
            status=401
        )

    usuario = request.user

    tiene_permiso = (
        usuario.is_superuser
        or usuario.groups.filter(
            name__in=["Representantes", "Representante"]
        ).exists()
    )

    if not tiene_permiso:
        return JsonResponse(
            {"error": "No tienes permisos para acceder al asistente de representantes."},
            status=403
        )

    relaciones = (
        RepresentanteEstudiante.objects
        .filter(usuario=usuario, activo=True)
        .select_related("estudiante", "estudiante__curso")
    )

    estudiantes = []

    for relacion in relaciones:
        estudiante = relacion.estudiante

        calificaciones = list(
            Calificacion.objects
            .filter(estudiante=estudiante)
            .select_related("asignatura")
            .order_by("-fecha")[:30]
        )

        asistencias = list(
            Asistencia.objects
            .filter(estudiante=estudiante)
            .order_by("-fecha")[:30]
        )

        todas_las_notas = Calificacion.objects.filter(
            estudiante=estudiante
        )

        cantidad_notas = todas_las_notas.count()

        promedio = None

        if cantidad_notas:
            suma = sum(
                float(nota)
                for nota in todas_las_notas.values_list(
                    "nota",
                    flat=True
                )
            )
            promedio = round(suma / cantidad_notas, 2)

        registros_asistencia = Asistencia.objects.filter(
            estudiante=estudiante
        )

        total_asistencias = registros_asistencia.count()

        presentes = registros_asistencia.filter(
            estado="Presente"
        ).count()

        ausentes = registros_asistencia.filter(
            estado="Ausente"
        ).count()

        atrasados = registros_asistencia.filter(
            estado="Atrasado"
        ).count()

        justificados = registros_asistencia.filter(
            estado="Justificado"
        ).count()

        porcentaje_presente = 0

        if total_asistencias:
            porcentaje_presente = round(
                (presentes / total_asistencias) * 100,
                2
            )

        lista_calificaciones = []

        for nota in calificaciones:
            lista_calificaciones.append({
                "asignatura": str(nota.asignatura),
                "periodo": nota.get_periodo_display(),
                "tipo": nota.get_tipo_display(),
                "descripcion": nota.descripcion,
                "nota": float(nota.nota),
                "fecha": nota.fecha.isoformat(),
            })

        lista_asistencias = []

        for registro in asistencias:
            lista_asistencias.append({
                "fecha": registro.fecha.isoformat(),
                "estado": registro.estado,
                "observacion": registro.observacion,
            })

        estudiantes.append({
            "id": estudiante.id,
            "nombres": estudiante.nombres,
            "apellidos": estudiante.apellidos,
            "nombre_completo": (
                f"{estudiante.nombres} {estudiante.apellidos}"
            ),
            "curso": str(estudiante.curso),
            "relacion": relacion.relacion,
            "promedio_general": promedio,
            "cantidad_calificaciones": cantidad_notas,
            "asistencia": {
                "total": total_asistencias,
                "presentes": presentes,
                "ausentes": ausentes,
                "atrasados": atrasados,
                "justificados": justificados,
                "porcentaje_presente": porcentaje_presente,
            },
            "calificaciones": lista_calificaciones,
            "registros_asistencia": lista_asistencias,
        })

    return JsonResponse({
        "ok": True,
        "asistente": "BERNANOTAS Representantes",
        "total_estudiantes": len(estudiantes),
        "estudiantes": estudiantes,
        "mensaje": (
            "Consulta el progreso académico y la asistencia "
            "de los estudiantes asociados a tu cuenta."
        )
    })
