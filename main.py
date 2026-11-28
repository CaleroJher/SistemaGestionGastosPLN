import streamlit as st
import pandas as pd

from procesador_pln import procesar_texto
from procesador_pln import analizar_texto
from procesador_pln import extraer_gastos

st.set_page_config(
    page_title="Gestion inteligente de gastos",
    page_icon="💰",
    layout="wide"
)

st.sidebar.title("Menú principal")

opcion = st.sidebar.radio(
    "Seleccionar sección",
    [
        "Inicio",
        "Asistente",
        "Movimientos",
        "Presupuestos",
        "Simulaciones",
        "Estadísticas"
    ]
)

if opcion == "Inicio":

    st.title("Gestión inteligente de gastos")

    st.write(
        "Sistema de gestión, análisis y planificación "
        "de gastos mediante lenguaje natural."
    )

    st.subheader("Bienvenido")

    st.write(
        "Registra tus gastos, consulta tus movimientos, "
        "establece presupuestos y simula gastos futuros."
    )

elif opcion == "Asistente":

    st.title("Asistente de lenguaje natural")

    texto = st.text_area(
        "Escribe una instrucción",
        placeholder="Hoy gasté 25 Bs en transporte y 40 en almuerzo"
    )

    if st.button("Procesar mensaje"):

        if texto.strip() == "":

            st.warning("Debes ingresar una instrucción.")

        else:

            documento = procesar_texto(texto)

            gastos = extraer_gastos(documento)

            if len(gastos) > 0:

                st.success("Posibles gastos identificados.")

                tabla_gastos = pd.DataFrame(gastos)

                st.dataframe(
                    tabla_gastos,
                    hide_index=True
                )

                total_gastos = 0

                for gasto in gastos:
                    total_gastos = total_gastos + gasto["Monto"]

                st.metric(
                    "Monto total identificado",
                    f"Bs {total_gastos:.2f}"
                )

                st.info(
                    "Vista preliminar. Los gastos todavía "
                    "no se guardan en la base de datos."
                )

            else:

                st.warning(
                    "No se encontraron patrones de gastos."
                )

            with st.expander("Ver análisis lingüístico"):

                palabras_analizadas = analizar_texto(documento)

                tabla_analisis = pd.DataFrame(palabras_analizadas)

                st.dataframe(
                    tabla_analisis,
                    hide_index=True
                )

else:

    st.title(opcion)

    st.info("Esta sección está pendiente de implementación.")