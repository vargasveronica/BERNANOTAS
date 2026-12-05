import csv
import re
from collections import Counter
from django.db import transaction
from academico.models import Estudiante, Curso
from datos_extraidos_revision import DATOS

ANIO = "2026-2027"

def normalizar(texto):
    return " ".join(str(texto or "").strip().upper().split())

creados = 0
existentes = 0
errores = []
incidencias = []
por_curso = Counter()

cursos = {
    (c.nivel, c.paralelo): c
    for c in Curso.objects.filter(anio_lectivo=ANIO)
}

with transaction.atomic():
    for fila in DATOS:
        if len(fila) != 5:
            errores.append(f"Registro incompleto: {fila}")
            continue

        nivel, paralelo, cedula_original, apellidos, nombres = fila

        nivel = str(nivel).strip()
        paralelo = str(paralelo).strip()
        apellidos = str(apellidos).strip()
        nombres = str(nombres).strip()

        curso = cursos.get((nivel, paralelo))

        if not curso:
            errores.append(f"Curso inexistente: {nivel} {paralelo}")
            continue

        if not apellidos or not nombres:
            errores.append(f"Nombre incompleto: {fila}")
            continue

        cedula_texto = str(cedula_original or "").strip()
        digitos = re.sub(r"\D", "", cedula_texto)
        cedula = digitos if len(digitos) == 10 else None

        if cedula_texto and not cedula:
            incidencias.append([
                nivel, paralelo, cedula_texto,
                apellidos, nombres, "CEDULA INVALIDA; REVISAR"
            ])

        # Evitar registrar nuevamente al mismo estudiante.
        mismo = Estudiante.objects.filter(
            curso=curso,
            nombres__iexact=nombres,
            apellidos__iexact=apellidos
        ).first()

        if mismo and (
            mismo.cedula == cedula or
            (mismo.cedula is None and cedula is None)
        ):
            existentes += 1
            por_curso[f"{nivel} {paralelo}"] += 1
            continue

        # Si la cédula pertenece a otra persona, conservar
        # ambos estudiantes sin inventar una cédula.
        if cedula:
            propietario = Estudiante.objects.filter(
                cedula=cedula
            ).first()

            if propietario:
                misma_persona = (
                    normalizar(propietario.nombres) == normalizar(nombres)
                    and normalizar(propietario.apellidos) == normalizar(apellidos)
                )

                if misma_persona:
                    incidencias.append([
                        nivel, paralelo, cedula,
                        apellidos, nombres,
                        "ESTUDIANTE YA EXISTE EN OTRO CURSO"
                    ])
                    errores.append(
                        f"Revisar curso de {nombres} {apellidos}: {cedula}"
                    )
                    continue

                incidencias.append([
                    nivel, paralelo, cedula,
                    apellidos, nombres,
                    "CEDULA REPETIDA; ESTUDIANTE REGISTRADO SIN CEDULA"
                ])
                cedula = None

        estudiante = Estudiante.objects.create(
            curso=curso,
            cedula=cedula,
            apellidos=apellidos,
            nombres=nombres
        )

        creados += 1
        por_curso[f"{nivel} {paralelo}"] += 1

# Guardar incidencias para no perder información.
with open(
    "incidencias_importacion.csv",
    "w",
    newline="",
    encoding="utf-8-sig"
) as archivo:
    escritor = csv.writer(archivo)
    escritor.writerow([
        "Nivel", "Paralelo", "Cedula original",
        "Apellidos", "Nombres", "Observacion"
    ])
    escritor.writerows(incidencias)

print("\n========== BERNANOTAS ==========")
print("REGISTROS EXTRAIDOS:", len(DATOS))
print("ESTUDIANTES NUEVOS:", creados)
print("YA REGISTRADOS:", existentes)
print("ERRORES:", len(errores))
print("INCIDENCIAS:", len(incidencias))

print("\nESTUDIANTES POR PARALELO:")
for clave in [
    "8vo A", "8vo B", "9no A",
    "9no B", "10mo A", "10mo B"
]:
    curso = next(
        (c for c in cursos.values()
         if f"{c.nivel} {c.paralelo}" == clave),
        None
    )
    total = curso.estudiantes.count() if curso else 0
    print(clave, ":", total)

print("\nTOTAL EN BASE DE DATOS:", Estudiante.objects.count())
print("INCIDENCIAS GUARDADAS EN incidencias_importacion.csv")

if errores:
    print("\nPENDIENTES DE REVISION:")
    for error in errores:
        print("-", error)
