import re

from spacy.matcher import Matcher
from procesador_pln import modelo


buscador_ingresos = Matcher(modelo.vocab)

patron_ingreso = [
    {"TEXT": {"REGEX": r"^[0-9]+([.,][0-9]{1,2})?$"}},
    {"LOWER": {"IN": ["bs", "bs.", "boliviano", "bolivianos"]}}
]

buscador_ingresos.add("INGRESO", [patron_ingreso])


def extraer_ingreso(documento):
    coincidencias = buscador_ingresos(documento)

    if len(coincidencias) == 0:
        raise ValueError(
            "No se encontró un monto. Indica la cantidad en bolivianos."
        )

    if len(coincidencias) > 1:
        raise ValueError(
            "Ingresa solamente un ingreso por mensaje."
        )

    identificador, inicio, fin = coincidencias[0]

    fragmento = documento[inicio:fin]

    if inicio > 0:
        if documento[inicio - 1].text in ["-", "−"]:
            raise ValueError(
                "El monto debe ser mayor a cero."
            )

    monto = float(fragmento[0].text.replace(",", "."))

    if monto <= 0:
        raise ValueError(
            "El monto debe ser mayor a cero."
        )

    concepto = documento[fin:].text.lower()

    concepto = concepto.strip(" .,;:¿?¡!")

    concepto = re.sub(
        r"(?:^|\s)(?:hoy|ayer|anteayer|hace\s+\d+\s+d[ií]as?|(?:el\s+)?\d{1,2}/\d{1,2}/\d{4})$",
        "",
        concepto,
        flags=re.IGNORECASE
    ).strip()

    palabras_concepto = concepto.split()

    if len(palabras_concepto) > 0:

        preposiciones = ["por", "de", "del", "en"]

        if palabras_concepto[0] in preposiciones:

            concepto = " ".join(palabras_concepto[1:])

        else:

            raise ValueError(
                "Indica el concepto utilizando por, de o en."
            )

    if re.search(r"\d", concepto):
        raise ValueError(
            "Ingresa solamente un ingreso por mensaje."
        )

    if concepto == "":
        concepto = "ingreso"

    ingreso = {
        "Concepto": concepto,
        "Categoría": "Ingresos",
        "Monto": monto
    }

    return ingreso