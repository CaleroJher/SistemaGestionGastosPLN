import re
import unicodedata
import spacy

from spacy.matcher import Matcher


modelo = spacy.load("es_core_news_sm")

buscador_patrones = Matcher(modelo.vocab)

patron_gasto = [
    {"TEXT": {"REGEX": r"^[0-9]+([.,][0-9]{1,2})?$"}},
    {"LOWER": {"IN": ["bs", "bs.", "boliviano", "bolivianos"]}, "OP": "?"},
    {"LOWER": "en"},
    {"LOWER": {"IN": ["el", "la", "los", "las", "un", "una", "mi", "mis"]}, "OP": "?"},
    {"IS_ALPHA": True, "IS_STOP": False}
]

buscador_patrones.add("GASTO", [patron_gasto])


def preparar_texto(texto):
    texto = unicodedata.normalize("NFC", texto)

    texto = re.sub(
        r"(?<=\d)(?=bs\b|bolivianos?\b)",
        " ",
        texto,
        flags=re.IGNORECASE
    )

    texto = " ".join(texto.split())

    return texto


def normalizar_texto(texto):
    texto = texto.lower()

    texto = texto.replace("á", "a")
    texto = texto.replace("é", "e")
    texto = texto.replace("í", "i")
    texto = texto.replace("ó", "o")
    texto = texto.replace("ú", "u")

    return texto


def procesar_texto(texto):
    texto_preparado = preparar_texto(texto)

    documento = modelo(texto_preparado)

    return documento


def analizar_texto(documento):
    palabras_analizadas = []

    for palabra in documento:

        informacion_palabra = {
            "Palabra": palabra.text,
            "Lema": palabra.lemma_,
            "Categoria gramatical": palabra.pos_,
            "Dependencia": palabra.dep_
        }

        palabras_analizadas.append(informacion_palabra)

    return palabras_analizadas


def extraer_gastos(documento):
    coincidencias = buscador_patrones(documento)

    gastos = []

    for identificador_patron, inicio, fin in coincidencias:

        fragmento = documento[inicio:fin]

        monto = float(fragmento[0].text.replace(",", "."))

        concepto = fragmento[-1].text.lower()

        gasto = {
            "Concepto": concepto,
            "Monto": monto
        }

        gastos.append(gasto)

    return gastos


def reconocer_intencion(documento):
    palabras_originales = []
    palabras = []
    lemas = []

    for palabra in documento:

        palabras_originales.append(palabra.text.lower())

        palabras.append(
            normalizar_texto(palabra.text)
        )

        lemas.append(
            normalizar_texto(palabra.lemma_)
        )

    texto = normalizar_texto(documento.text)

    if "no" in palabras or "nunca" in palabras:
        return "negacion"

    if "si" in palabras_originales or "simular" in lemas:
        return "simular_gastos"

    if "que pasaria" in texto or "cuanto me quedaria" in texto:
        return "simular_gastos"

    if "como maximo" in texto:
        return "establecer_presupuesto"

    if "presupuesto" in lemas:

        if "establecer" in lemas or "definir" in lemas:
            return "establecer_presupuesto"

    palabras_consulta = [
        "cuanto",
        "cuanta",
        "cuantos",
        "cuantas",
        "cual",
        "cuales"
    ]

    for palabra_consulta in palabras_consulta:

        if palabra_consulta in palabras:
            return "consultar_informacion"

    if "consultar" in lemas or "mostrar" in lemas:
        return "consultar_informacion"

    if "mañana" in palabras or "planear" in lemas:
        return "gasto_planificado"

    if "querer" in lemas or "quiero" in palabras:

        if "gastar" in lemas or "comprar" in lemas:
            return "gasto_planificado"

    if "voy a gastar" in texto or "voy a comprar" in texto:
        return "gasto_planificado"

    expresiones_futuras = [
        "gastare",
        "gastaremos",
        "comprare",
        "compraremos",
        "pagare",
        "pagaremos"
    ]

    for expresion in expresiones_futuras:

        if expresion in palabras:
            return "gasto_planificado"

    for palabra in documento:

        if "Fut" in palabra.morph.get("Tense"):
            return "gasto_planificado"

    if "devolver" in lemas or "devolvieron" in palabras:
        return "registrar_devolucion"

    if "recibir" in lemas or "cobrar" in lemas:
        return "registrar_ingreso"

    expresiones_ingreso = [
        "recibi",
        "recibimos",
        "cobre",
        "cobramos"
    ]

    for expresion in expresiones_ingreso:

        if expresion in palabras:
            return "registrar_ingreso"

    verbos_gasto = [
        "gastar",
        "comprar",
        "pagar"
    ]

    expresiones_gasto = [
        "gaste",
        "gastamos",
        "compre",
        "compramos",
        "pague",
        "pagamos"
    ]

    for verbo in verbos_gasto:

        if verbo in lemas:
            return "registrar_gasto"

    for expresion in expresiones_gasto:

        if expresion in palabras:
            return "registrar_gasto"

    return "desconocida"