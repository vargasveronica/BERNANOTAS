from academico.models import *
from django.contrib.auth import get_user_model
from datetime import date, timedelta, time
from decimal import Decimal

U = get_user_model()

# 1. DOCENTES DE DEMOSTRACIÓN
nombres = [
    ("Carlos", "Mendoza"),
    ("María", "Paredes"),
    ("Luis", "Cevallos"),
    ("Ana", "Vargas"),
    ("Pedro", "Morales"),
    ("Daniela", "Castro"),
    ("José", "Mera"),
    ("Gabriela", "Ruiz"),
    ("Andrés", "López"),
    ("Sofía", "Reyes"),
]

docentes = []
for i, asignatura in enumerate(Asignatura.objects.all().order_by("id")):
    nombre, apellido = nombres[i % len(nombres)]
    correo = f"docente.demo{i+1}@bernanotas.test"
    cedula = f"17990000{i+1:02d}"
    docente, _ = Docente.objects.get_or_create(
        correo=correo,
        defaults={
            "nombres": nombre,
            "apellidos": apellido,
            "cedula": cedula,
            "telefono": f"09900000{i+1:02d}",
            "activo": True,
        }
    )
    docente.asignaturas.add(asignatura)
    docentes.append((asignatura, docente))

docente_por_asignatura = {a.id: d for a, d in docentes}

# 2. CALIFICACIONES DE DEMOSTRACIÓN
estudiantes = list(Estudiante.objects.filter(activo=True).select_related("curso"))
asignaturas = list(Asignatura.objects.all())

for estudiante in estudiantes:
    for asignatura in asignaturas:
        Calificacion.objects.get_or_create(
            estudiante=estudiante,
            asignatura=asignatura,
            periodo="1",
            tipo="Tarea",
            descripcion="Actividad de demostración",
            defaults={
                "nota": Decimal("8.50"),
                "fecha": date(2026, 10, 15),
            }
        )

# 3. ASISTENCIAS DE DEMOSTRACIÓN
for estudiante in estudiantes:
    for dias in range(1, 6):
        fecha = date.today() - timedelta(days=dias)
        Asistencia.objects.get_or_create(
            estudiante=estudiante,
            fecha=fecha,
            defaults={
                "estado": "Presente",
                "observacion": "Registro de demostración",
                "docente": docentes[0][1] if docentes else None,
            }
        )

# 4. HORARIOS DE DEMOSTRACIÓN
dias_semana = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes"]
horas = [
    (time(7, 30), time(8, 10)),
    (time(8, 10), time(8, 50)),
    (time(8, 50), time(9, 30)),
    (time(9, 30), time(10, 10)),
]

for curso in Curso.objects.all():
    for dia in dias_semana:
        for bloque, (inicio, fin) in enumerate(horas):
            asignatura = asignaturas[(bloque + dias_semana.index(dia)) % len(asignaturas)]
            docente = docente_por_asignatura.get(asignatura.id)
            if docente:
                HorarioClase.objects.get_or_create(
                    curso=curso,
                    asignatura=asignatura,
                    docente=docente,
                    dia=dia,
                    hora_inicio=inicio,
                    hora_fin=fin,
                    semana="2026-2027",
                    es_refuerzo=False,
                )

# 5. REPRESENTANTES DE DEMOSTRACIÓN
for curso in Curso.objects.all():
    codigo = f"{curso.nivel}_{curso.paralelo}".lower()
    usuario, creado = U.objects.get_or_create(
        username=f"demo_representante_{codigo}",
        defaults={
            "first_name": "Representante",
            "last_name": f"Demo {curso.nivel} {curso.paralelo}",
            "email": f"representante.{codigo}@bernanotas.test",
        }
    )
    if creado:
        usuario.set_unusable_password()
        usuario.save()

    for estudiante in estudiantes:
        if estudiante.curso_id == curso.id:
            RepresentanteEstudiante.objects.get_or_create(
                usuario=usuario,
                estudiante=estudiante,
                defaults={"relacion": "Representante", "activo": True}
            )

print("\n====== CARGA DE DEMOSTRACIÓN COMPLETADA ======")
print("Estudiantes:", Estudiante.objects.count())
print("Cursos:", Curso.objects.count())
print("Asignaturas:", Asignatura.objects.count())
print("Docentes:", Docente.objects.count())
print("Calificaciones:", Calificacion.objects.count())
print("Asistencias:", Asistencia.objects.count())
print("Horarios:", HorarioClase.objects.count())
print("Relaciones de representantes:", RepresentanteEstudiante.objects.count())
