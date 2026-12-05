import re
from pathlib import Path
from collections import Counter

archivo = Path("estudiantes_completo.txt")
texto = archivo.read_text(encoding="utf-8-sig")

secciones = {
    "8vo A": [], "8vo B": [],
    "9no A": [], "9no B": [],
    "10mo A": [], "10mo B": []
}

actual = None
pendiente = None
revision = []

def guardar(registro, curso):
    if not registro or not curso:
        return

    coincidencia = re.match(r"^\s*(\d{10})\s*(.*)", registro, re.S)
    if not coincidencia:
        return

    cedula, resto = coincidencia.groups()

    corte = re.search(r"\b\d{9,10}\b|@", resto)
    nombres_completos = resto[:corte.start()] if corte else resto

    palabras = nombres_completos.upper().split()
    palabras = [p.strip(".,;:") for p in palabras if p.strip(".,;:")]

    if len(palabras) < 3:
        revision.append((curso, cedula, registro.replace("\n", " ")))
        return

    apellidos = " ".join(palabras[:2])
    nombres = " ".join(palabras[2:])

    secciones[curso].append(
        (cedula, apellidos, nombres)
    )

def procesar():
    global pendiente
    guardar(pendiente, actual)
    pendiente = None

for linea in texto.splitlines():

    if linea.startswith("ARCHIVO:"):
        procesar()
        nombre = linea.upper()

        actual = None
        if "LIST. GENERAL" not in nombre:
            m = re.search(r"(OCTAVO|NOVENO|DECIMO)\s*([AB])", nombre)
            if m:
                nivel = {
                    "OCTAVO": "8vo",
                    "NOVENO": "9no",
                    "DECIMO": "10mo"
                }[m.group(1)]
                actual = nivel + " " + m.group(2)

        continue

    if not actual:
        continue

    if re.match(r"^\s*\d{10}\b", linea):
        procesar()
        pendiente = linea

    elif pendiente is not None and linea.strip():
        pendiente += " " + linea.strip()
        resto = re.sub(r"^\s*\d{10}\s*", "", pendiente, count=1)
        if re.search(r"\b\d{9,10}\b|@", resto):
            procesar()

procesar()

print("\n===== RESULTADO DE EXTRACCION =====")
total = 0

for curso, estudiantes in secciones.items():
    print(f"{curso}: {len(estudiantes)} estudiantes")
    total += len(estudiantes)

todos = [
    (curso, *dato)
    for curso, lista in secciones.items()
    for dato in lista
]

conteo = Counter(d[1] for d in todos)

print(f"\nTOTAL EXTRAIDO: {total}")
print("\n===== CEDULAS REPETIDAS =====")

for cedula, cantidad in conteo.items():
    if cantidad > 1:
        print(cedula, cantidad, [
            (d[0], d[2], d[3]) for d in todos if d[1] == cedula
        ])

print("\n===== REGISTROS PARA REVISION =====")
for dato in revision:
    print(dato)

salida = ["DATOS = ["]

for curso, lista in secciones.items():
    nivel, paralelo = curso.split()
    salida.append(f"\n    # {curso}")
    for cedula, apellidos, nombres in lista:
        salida.append(
            f"    ({nivel!r}, {paralelo!r}, {cedula!r}, "
            f"{apellidos!r}, {nombres!r}),"
        )

salida.append("]\n")

Path("datos_extraidos_revision.py").write_text(
    "\n".join(salida), encoding="utf-8"
)

print("\nArchivo generado: datos_extraidos_revision.py")
print("Todavia NO se modifico la base de datos.")
