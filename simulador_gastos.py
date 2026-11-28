from decimal import Decimal
from procesador_pln import extraer_gastos
from clasificador_gastos import clasificar_gastos
from consultas_datos import obtener_resumen_financiero


def preparar_simulacion(documento):

    gastos = extraer_gastos(documento)

    if len(gastos) == 0:
        raise ValueError(
            "No se encontraron montos y conceptos para simular."
        )

    gastos_clasificados = clasificar_gastos(gastos)

    return gastos_clasificados


def calcular_simulacion(gastos):

    resumen = obtener_resumen_financiero()

    saldo_actual = resumen["Saldo"]

    total_gastos = Decimal("0")

    for gasto in gastos:

        monto = Decimal(str(gasto["Monto"]))

        total_gastos = total_gastos + monto

    saldo_resultante = saldo_actual - total_gastos

    resultado = {
        "Saldo_actual": saldo_actual,
        "Total_gastos": total_gastos,
        "Saldo_resultante": saldo_resultante,
        "Saldo_suficiente": saldo_resultante >= 0
    }

    return resultado