from procesador_pln import procesar_texto
from procesador_pln import normalizar_texto


categorias_gastos = {
    "Alimentación": [
        "alimentacion", "comida", "almuerzo", "desayuno",
        "cena", "merienda", "hamburguesa", "pizza",
        "pollo", "carne", "pan", "leche", "cafe",
        "refresco", "bebida", "fruta", "verdura",
        "mercado", "supermercado", "restaurante", "salteña"
    ],

    "Transporte": [
        "transporte", "taxi", "minibus", "micro",
        "trufi", "pasaje", "gasolina", "combustible",
        "uber", "indrive", "bus", "parqueo"
    ],

    "Estudios": [
        "estudio", "estudios", "fotocopia", "fotocopias",
        "cuaderno", "libro", "lapiz", "boligrafo",
        "material", "matricula", "inscripcion",
        "impresion", "universidad", "curso"
    ],

    "Vestimenta": [
        "vestimenta", "ropa", "zapato", "zapatos",
        "zapatilla", "pantalon", "polera", "camisa",
        "chamarra", "short", "media", "calzado"
    ],

    "Entretenimiento": [
        "entretenimiento", "cine", "pelicula",
        "juego", "videojuego", "netflix", "spotify",
        "concierto", "fiesta", "discoteca", "evento"
    ],

    "Salud": [
        "salud", "medicamento", "medicina", "farmacia",
        "doctor", "medico", "hospital", "clinica",
        "consulta", "tratamiento", "vitamina"
    ],

    "Servicios": [
        "servicio", "servicios", "internet",
        "agua", "electricidad", "luz", "gas",
        "telefono", "telefonia", "recarga", "alquiler"
    ]
}


def clasificar_gasto(concepto):
    documento = procesar_texto(concepto)

    palabras_concepto = []

    for palabra in documento:

        texto = normalizar_texto(palabra.text)
        lema = normalizar_texto(palabra.lemma_)

        palabras_concepto.append(texto)
        palabras_concepto.append(lema)

    categorias_encontradas = []

    for categoria in categorias_gastos:

        palabras_categoria = categorias_gastos[categoria]

        for palabra_concepto in palabras_concepto:

            if palabra_concepto in palabras_categoria:

                categorias_encontradas.append(categoria)
                break

    if len(categorias_encontradas) == 1:

        return categorias_encontradas[0]

    return "Otros"


def clasificar_gastos(gastos):
    gastos_clasificados = []

    for gasto in gastos:

        concepto = gasto["Concepto"]
        monto = gasto["Monto"]

        categoria = clasificar_gasto(concepto)

        gasto_clasificado = {
            "Concepto": concepto,
            "Categoría": categoria,
            "Monto": monto
        }

        gastos_clasificados.append(gasto_clasificado)

    return gastos_clasificados