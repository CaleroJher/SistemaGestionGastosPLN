import psycopg
import streamlit as st

from datetime import datetime
from decimal import Decimal


def obtener_conexion():
    configuracion = st.secrets["base_datos"]

    conexion = psycopg.connect(
        host=configuracion["servidor"],
        port=configuracion["puerto"],
        dbname=configuracion["nombre"],
        user=configuracion["usuario"],
        password=configuracion["contrasena"],
        sslmode="require",
        connect_timeout=10
    )

    return conexion


def obtener_categorias():
    consulta = """
        SELECT id_categoria, nombre, descripcion
        FROM public.categorias
        ORDER BY id_categoria;
    """

    with obtener_conexion() as conexion:
        with conexion.cursor() as cursor:

            cursor.execute(consulta)

            categorias = cursor.fetchall()

    return categorias


def guardar_movimientos(movimientos, tipo_movimiento):
    tipos_validos = ["gasto", "ingreso"]

    if tipo_movimiento not in tipos_validos:
        raise ValueError(
            "Tipo de movimiento no válido."
        )

    consulta_categoria = """
        SELECT id_categoria
        FROM public.categorias
        WHERE nombre = %s;
    """

    consulta_registro = """
        INSERT INTO public.movimientos (
            id_categoria,
            concepto,
            tipo_movimiento,
            monto,
            fecha
        )
        VALUES (%s, %s, %s, %s, %s);
    """

    with obtener_conexion() as conexion:
        with conexion.cursor() as cursor:

            for movimiento in movimientos:

                categoria = movimiento["Categoría"]
                concepto = movimiento["Concepto"]
                monto = Decimal(str(movimiento["Monto"]))

                fecha = datetime.strptime(
                    movimiento["Fecha"],
                    "%d/%m/%Y"
                ).date()

                if not monto.is_finite() or monto <= 0:
                    raise ValueError(
                        "El monto debe ser mayor a cero."
                    )

                cursor.execute(
                    consulta_categoria,
                    (categoria,)
                )

                resultado = cursor.fetchone()

                if resultado is None:
                    raise ValueError(
                        "No se encontró la categoría del movimiento."
                    )

                id_categoria = resultado[0]

                cursor.execute(
                    consulta_registro,
                    (
                        id_categoria,
                        concepto,
                        tipo_movimiento,
                        monto,
                        fecha
                    )
                )

    return len(movimientos)


def obtener_movimientos():
    consulta = """
        SELECT
            movimientos.id_movimiento,
            movimientos.concepto,
            categorias.nombre,
            movimientos.tipo_movimiento,
            movimientos.monto,
            movimientos.fecha
        FROM public.movimientos
        INNER JOIN public.categorias
            ON movimientos.id_categoria =
               categorias.id_categoria
        WHERE movimientos.tipo_movimiento IN ('gasto', 'ingreso')
        ORDER BY movimientos.fecha DESC,
                 movimientos.id_movimiento DESC
        LIMIT 100;
    """

    with obtener_conexion() as conexion:
        with conexion.cursor() as cursor:

            cursor.execute(consulta)

            movimientos = cursor.fetchall()

    return movimientos