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


def validar_signo_monto(documento):
    if re.search(r"[-−]\s*\d", documento.text):
        raise ValueError("El monto debe ser mayor a cero.")


def validar_montos_extraidos(documento, posiciones_montos, mensaje):
    for palabra in documento:

        if not re.fullmatch(r"\d+(?:[.,]\d+)?", palabra.text):
            continue

        if palabra.i in posiciones_montos:
            continue

        if palabra.i > 0 and palabra.i + 1 < len(documento):
            anterior = documento[palabra.i - 1].lower_
            siguiente = normalizar_texto(documento[palabra.i + 1].text)

            if anterior == "hace" and siguiente in ["dia", "dias"]:
                continue

        raise ValueError(mensaje)


def extraer_gastos(documento):
    validar_signo_monto(documento)

    coincidencias = buscador_patrones(documento)
    gastos = []
    posiciones_montos = []

    for _, inicio, fin in coincidencias:

        if inicio in posiciones_montos:
            continue

        fragmento = documento[inicio:fin]
        monto = float(fragmento[0].text.replace(",", "."))

        if monto <= 0:
            raise ValueError("El monto debe ser mayor a cero.")

        concepto = fragmento[-1].text.lower()

        gastos.append({
            "Concepto": concepto,
            "Monto": monto
        })

        posiciones_montos.append(inicio)

    validar_montos_extraidos(
        documento,
        posiciones_montos,
        "Cada gasto debe incluir un monto válido y un concepto."
    )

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

    if (
        "presupuesto" in lemas
        or "presupuesto" in palabras
        or "presupuestos" in palabras
        or "como maximo" in texto
        or "devolver" in lemas
        or "devolvieron" in palabras
        or "devolucion" in palabras
        or "reembolso" in palabras
        or "reembolsar" in lemas
    ):
        return "fuera_alcance"

    verbos_ingreso = ["recibir", "cobrar"]

    expresiones_ingreso = [
        "recibi", "recibimos", "cobre", "cobramos"
    ]

    expresiones_ingreso_hipotetico = [
        "recibo", "recibimos", "cobro", "cobramos",
        "recibiera", "cobrara"
    ]

    verbos_gasto = ["gastar", "comprar", "pagar"]

    expresiones_gasto = [
        "gaste", "gastamos", "compre",
        "compramos", "pague", "pagamos"
    ]

    if (
        "si" in palabras_originales
        or "simular" in lemas
        or "que pasaria" in texto
        or "cuanto me quedaria" in texto
    ):

        for verbo in verbos_ingreso:
            if verbo in lemas:
                return "fuera_alcance"

        for expresion in expresiones_ingreso_hipotetico + expresiones_ingreso:
            if expresion in palabras:
                return "fuera_alcance"

        return "simular_gastos"

    palabras_consulta = [
        "cuanto", "cuanta", "cuantos",
        "cuantas", "cual", "cuales"
    ]

    for palabra_consulta in palabras_consulta:
        if palabra_consulta in palabras:
            return "consultar_informacion"

    if "consultar" in lemas or "mostrar" in lemas:
        return "consultar_informacion"

    intencion_planificada = "gasto_planificado"

    for verbo in verbos_ingreso:
        if verbo in lemas or verbo in palabras:
            intencion_planificada = "ingreso_planificado"

    for expresion in expresiones_ingreso_hipotetico + expresiones_ingreso + [
        "recibire", "recibiremos", "cobrare", "cobraremos"
    ]:
        if expresion in palabras:
            intencion_planificada = "ingreso_planificado"

    if "mañana" in palabras or "planear" in lemas:
        return intencion_planificada

    if "querer" in lemas or "quiero" in palabras:
        for verbo in verbos_gasto + verbos_ingreso:
            if verbo in lemas or verbo in palabras:
                return intencion_planificada

    for verbo in verbos_gasto + verbos_ingreso:
        if "voy a " + verbo in texto or "vamos a " + verbo in texto:
            return intencion_planificada

    expresiones_futuras = [
        "gastare", "gastaremos", "comprare", "compraremos",
        "pagare", "pagaremos", "recibire", "recibiremos",
        "cobrare", "cobraremos", "ganare", "ganaremos"
    ]

    for expresion in expresiones_futuras:
        if expresion in palabras:
            return intencion_planificada

    for palabra in documento:
        if "Fut" in palabra.morph.get("Tense"):
            return intencion_planificada

    for verbo in verbos_ingreso:
        if verbo in lemas:
            return "registrar_ingreso"

    for expresion in expresiones_ingreso:
        if expresion in palabras:
            return "registrar_ingreso"

    for verbo in verbos_gasto:
        if verbo in lemas:
            return "registrar_gasto"

    for expresion in expresiones_gasto:
        if expresion in palabras:
            return "registrar_gasto"

    return "desconocida"
