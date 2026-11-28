import psycopg
import streamlit as st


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