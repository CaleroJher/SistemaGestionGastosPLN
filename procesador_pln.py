import spacy
from spacy.matcher import Matcher

modelo = spacy.load("es_core_news_sm")

buscador_patrones = Matcher(modelo.vocab)

patron_gasto = [
    {"TEXT": {"REGEX": r"^[0-9]+([.,][0-9]{1,2})?$"}},
    {"LOWER": {"IN": ["bs", "bs.", "boliviano", "bolivianos"]}, "OP": "?"},
    {"LOWER": "en"},
    {"POS": "DET", "OP": "?"},
    {"POS": {"IN": ["NOUN", "PROPN"]}}
]

buscador_patrones.add("GASTO", [patron_gasto])


def procesar_texto(texto):
    documento = modelo(texto)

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