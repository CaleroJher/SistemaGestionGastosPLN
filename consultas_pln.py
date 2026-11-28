import re

from datetime import timedelta
from procesador_pln import normalizar_texto
from extractor_fechas import obtener_fecha_actual


categorias_consultas = {
    "alimentacion": "Alimentación",
    "comida": "Alimentación",
    "almuerzo": "Alimentación",
    "desayuno": "Alimentación",
    "cena": "Alimentación",
    "transporte": "Transporte",
    "taxi": "Transporte",
    "trufi": "Transporte",
    "micro": "Transporte",
    "pasaje": "Transporte",
    "pasajes": "Transporte",
    "estudios": "Estudios",
    "fotocopias": "Estudios",
    "libros": "Estudios",
    "vestimenta": "Vestimenta",
    "ropa": "Vestimenta",
    "zapatos": "Vestimenta",
    "entretenimiento": "Entretenimiento",
    "cine": "Entretenimiento",
    "salud": "Salud",
    "medicamentos": "Salud",
    "servicios": "Servicios",
    "internet": "Servicios",
    "agua": "Servicios",
    "electricidad": "Servicios",
    "otros": "Otros"
}


def interpretar_consulta(documento):
    texto = normalizar_texto(documento.text)

    texto = texto.lower().strip(" ¿?¡!.")

    texto = " ".join(texto.split())

    consultas_saldo = [
        "cuanto dinero tengo",
        "cuanto tengo",
        "cuanto me queda",
        "cuanto dinero me queda",
        "cuanto saldo tengo",
        "cual es mi saldo",
        "mi saldo",
        "saldo disponible"
    ]

    if texto in consultas_saldo:

        return {
            "Tipo": "saldo"
        }

    patron_consulta = (
        r"cuanto (?:dinero )?"
        r"(gaste|pague|recibi|cobre|gane|he gastado|he recibido)"
        r"(?:\s+(.*))?"
    )

    coincidencia = re.fullmatch(
        patron_consulta,
        texto
    )

    if coincidencia is None:
        return None

    verbo = coincidencia.group(1)

    complemento = coincidencia.group(2) or ""

    if verbo in ["gaste", "pague", "he gastado"]:
        tipo_movimiento = "gasto"
    else:
        tipo_movimiento = "ingreso"

    fecha_actual = obtener_fecha_actual()

    fecha_inicio = None
    fecha_fin = None

    periodo = "Todo el historial"

    periodos_encontrados = re.findall(
        r"\b(hoy|ayer|anteayer|este mes)\b",
        complemento
    )

    if len(periodos_encontrados) > 1:

        raise ValueError(
            "Indica solamente un periodo por consulta."
        )

    if len(periodos_encontrados) == 1:

        periodo_identificado = periodos_encontrados[0]

        if periodo_identificado == "hoy":

            fecha_inicio = fecha_actual
            fecha_fin = fecha_actual
            periodo = "Hoy"

        elif periodo_identificado == "ayer":

            fecha_inicio = fecha_actual - timedelta(days=1)
            fecha_fin = fecha_inicio
            periodo = "Ayer"

        elif periodo_identificado == "anteayer":

            fecha_inicio = fecha_actual - timedelta(days=2)
            fecha_fin = fecha_inicio
            periodo = "Anteayer"

        elif periodo_identificado == "este mes":

            fecha_inicio = fecha_actual.replace(day=1)
            fecha_fin = fecha_actual
            periodo = "Este mes"

        complemento = re.sub(
            r"\b(hoy|ayer|anteayer|este mes)\b",
            "",
            complemento
        ).strip()

        complemento = " ".join(complemento.split())

    categoria = None

    if complemento != "":

        if complemento.startswith("en "):

            nombre_categoria = complemento[3:].strip()

            if nombre_categoria not in categorias_consultas:

                raise ValueError(
                    "No se reconoció la categoría solicitada."
                )

            if tipo_movimiento == "ingreso":

                raise ValueError(
                    "La consulta por categoría solo se aplica a gastos."
                )

            categoria = categorias_consultas[nombre_categoria]

        else:

            raise ValueError(
                "No se reconocieron los filtros de la consulta."
            )

    consulta = {
        "Tipo": tipo_movimiento,
        "Categoría": categoria,
        "Periodo": periodo,
        "Fecha_inicio": fecha_inicio,
        "Fecha_fin": fecha_fin
    }

    return consulta