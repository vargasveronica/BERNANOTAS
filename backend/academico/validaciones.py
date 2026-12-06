
def validar_cedula_ecuatoriana(cedula):
    """
    Comprueba la estructura y el dígito verificador
    de una cédula ecuatoriana de persona natural.
    """

    if cedula is None or str(cedula).strip() == "":
        return True

    cedula = str(cedula).strip()

    # Debe contener exactamente 10 dígitos.
    if len(cedula) != 10 or not cedula.isdigit():
        return False

    # Código provincial: 01 a 24.
    provincia = int(cedula[:2])

    if not 1 <= provincia <= 24:
        return False

    # Tercer dígito: de 0 a 5 para persona natural.
    if int(cedula[2]) > 5:
        return False

    # Algoritmo de validación del dígito verificador.
    suma = 0

    for posicion in range(9):
        digito = int(cedula[posicion])

        if posicion % 2 == 0:
            resultado = digito * 2

            if resultado > 9:
                resultado -= 9
        else:
            resultado = digito

        suma += resultado

    verificador = (10 - (suma % 10)) % 10

    return verificador == int(cedula[9])
