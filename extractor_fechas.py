import re

from datetime import datetime, timedelta, timezone
from procesador_pln import normalizar_texto


def obtener_fecha_actual():
    zona_horaria_bolivia = timezone(timedelta(hours=-4))

    fecha_actual = datetime.now(zona_horaria_bolivia).date()

    return fecha_actual


def extraer_fecha(documento):
    texto = normalizar_texto(documento.text)

    fecha_actual = obtener_fecha_actual()

    fechas_encontradas = []

    fechas_numericas = re.findall(
        r"\b\d{1,2}/\d{1,2}/\d{4}\b",
        texto
    )

    for fecha_numerica in fechas_numericas:

        try:
            fecha = datetime.strptime(
                fecha_numerica,
                "%d/%m/%Y"
            ).date()

            fechas_encontradas.append(fecha)

        except ValueError:
            raise ValueError("La fecha ingresada no es válida.")

    dias_transcurridos = re.findall(
        r"\bhace\s+(\d+)\s+dias?\b",
        texto
    )

    for cantidad_dias in dias_transcurridos:

        cantidad_dias = int(cantidad_dias)

        try:
            fecha = fecha_actual - timedelta(days=cantidad_dias)

            fechas_encontradas.append(fecha)

        except OverflowError:
            raise ValueError("La cantidad de días no es válida.")

    palabras = texto.split()

    for palabra in palabras:

        palabra = palabra.strip(".,;:¿?¡!")

        if palabra == "hoy":

            fechas_encontradas.append(fecha_actual)

        elif palabra == "ayer":

            fecha = fecha_actual - timedelta(days=1)

            fechas_encontradas.append(fecha)

        elif palabra == "anteayer":

            fecha = fecha_actual - timedelta(days=2)

            fechas_encontradas.append(fecha)

    if len(fechas_encontradas) > 1:

        raise ValueError(
            "Ingresa solamente una fecha por mensaje."
        )

    if len(fechas_encontradas) == 0:

        return fecha_actual

    fecha_identificada = fechas_encontradas[0]

    if fecha_identificada > fecha_actual:

        raise ValueError(
            "No puedes registrar un movimiento realizado "
            "con una fecha futura."
        )

    return fecha_identificada