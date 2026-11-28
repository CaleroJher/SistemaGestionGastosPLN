from base_datos import obtener_conexion


def obtener_resumen_financiero():

    consulta = """
        SELECT
            COALESCE(
                SUM(monto) FILTER (
                    WHERE tipo_movimiento = 'ingreso'
                ), 0
            ),
            COALESCE(
                SUM(monto) FILTER (
                    WHERE tipo_movimiento = 'gasto'
                ), 0
            ),
            COUNT(*)
        FROM movimientos
        WHERE tipo_movimiento IN ('ingreso', 'gasto');
    """

    with obtener_conexion() as conexion:

        with conexion.cursor() as cursor:

            cursor.execute(consulta)

            resultado = cursor.fetchone()

    total_ingresos = resultado[0]
    total_gastos = resultado[1]
    cantidad_movimientos = resultado[2]

    saldo_disponible = total_ingresos - total_gastos

    resumen = {
        "Ingresos": total_ingresos,
        "Gastos": total_gastos,
        "Saldo": saldo_disponible,
        "Cantidad": cantidad_movimientos
    }

    return resumen


def obtener_total_movimientos(
    tipo_movimiento,
    categoria=None,
    fecha_inicio=None,
    fecha_fin=None
):

    consulta = """
        SELECT
            COALESCE(SUM(movimientos.monto), 0)
        FROM movimientos
        INNER JOIN categorias
            ON movimientos.id_categoria = categorias.id_categoria
        WHERE movimientos.tipo_movimiento = %s
    """

    parametros = [tipo_movimiento]

    if categoria is not None:

        consulta += " AND categorias.nombre = %s"

        parametros.append(categoria)

    if fecha_inicio is not None:

        consulta += " AND movimientos.fecha >= %s"

        parametros.append(fecha_inicio)

    if fecha_fin is not None:

        consulta += " AND movimientos.fecha <= %s"

        parametros.append(fecha_fin)

    with obtener_conexion() as conexion:

        with conexion.cursor() as cursor:

            cursor.execute(consulta, parametros)

            resultado = cursor.fetchone()

    total = resultado[0]

    return total


def obtener_gastos_por_categoria():

    consulta = """
        SELECT
            categorias.nombre,
            SUM(movimientos.monto)
        FROM movimientos
        INNER JOIN categorias
            ON movimientos.id_categoria = categorias.id_categoria
        WHERE movimientos.tipo_movimiento = 'gasto'
        GROUP BY categorias.nombre
        ORDER BY SUM(movimientos.monto) DESC;
    """

    gastos = []

    with obtener_conexion() as conexion:

        with conexion.cursor() as cursor:

            cursor.execute(consulta)

            resultados = cursor.fetchall()

            for nombre, monto in resultados:

                gasto = {
                    "Categoría": nombre,
                    "Monto": float(monto)
                }

                gastos.append(gasto)

    return gastos