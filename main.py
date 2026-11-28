import streamlit as st
import pandas as pd
import altair as alt

from procesador_pln import procesar_texto
from procesador_pln import analizar_texto
from procesador_pln import extraer_gastos
from procesador_pln import reconocer_intencion

from clasificador_gastos import clasificar_gastos
from extractor_fechas import extraer_fecha
from extractor_ingresos import extraer_ingreso

from base_datos import obtener_categorias
from base_datos import guardar_movimientos
from base_datos import obtener_movimientos

from consultas_pln import interpretar_consulta
from consultas_datos import obtener_resumen_financiero
from consultas_datos import obtener_total_movimientos
from consultas_datos import obtener_gastos_por_categoria

from simulador_gastos import preparar_simulacion
from simulador_gastos import calcular_simulacion


st.set_page_config(
    page_title="Gestión inteligente de gastos",
    layout="wide"
)


nombres_intenciones = {
    "registrar_gasto": "Registrar gasto",
    "registrar_ingreso": "Registrar ingreso",
    "consultar_informacion": "Consultar información",
    "establecer_presupuesto": "Establecer presupuesto",
    "simular_gastos": "Simular gastos futuros",
    "gasto_planificado": "Movimiento planificado",
    "negacion": "Negación",
    "desconocida": "Intención desconocida"
}


tipos_movimientos = {
    "registrar_gasto": "gasto",
    "registrar_ingreso": "ingreso"
}


nombres_movimientos = {
    "gasto": "Gasto",
    "ingreso": "Ingreso"
}


if "resultado_mensaje" not in st.session_state:
    st.session_state.resultado_mensaje = None

if "aviso_registro" not in st.session_state:
    st.session_state.aviso_registro = ""


def limpiar_resultado():

    st.session_state.resultado_mensaje = None
    st.session_state.aviso_registro = ""


def preparar_movimientos(documento, intencion):

    fecha = extraer_fecha(documento)

    tipo_movimiento = tipos_movimientos[intencion]

    if tipo_movimiento == "gasto":

        gastos = extraer_gastos(documento)

        if len(gastos) == 0:

            raise ValueError(
                "No se encontraron montos y conceptos."
            )

        movimientos = clasificar_gastos(gastos)

    else:

        ingreso = extraer_ingreso(documento)

        movimientos = [ingreso]

    for movimiento in movimientos:

        if movimiento["Monto"] <= 0:

            raise ValueError(
                "El monto debe ser mayor a cero."
            )

        movimiento["Fecha"] = fecha.strftime(
            "%d/%m/%Y"
        )

    return movimientos


def mostrar_resumen_financiero():

    resumen = obtener_resumen_financiero()

    columna_ingresos, columna_gastos, columna_saldo = st.columns(3)

    with columna_ingresos:

        st.metric(
            "Total de ingresos",
            f"Bs {resumen['Ingresos']:.2f}"
        )

    with columna_gastos:

        st.metric(
            "Total de gastos",
            f"Bs {resumen['Gastos']:.2f}"
        )

    with columna_saldo:

        st.metric(
            "Saldo disponible",
            f"Bs {resumen['Saldo']:.2f}"
        )

    st.write(
        f"Movimientos registrados: {resumen['Cantidad']}"
    )


def mostrar_inicio():

    st.title("Gestión inteligente de gastos")

    st.write(
        "Sistema de gestión, análisis y planificación "
        "de gastos mediante lenguaje natural."
    )

    st.subheader("Bienvenido")

    st.write(
        "Registra tus ingresos y gastos, consulta tus "
        "movimientos y simula gastos futuros."
    )

    st.divider()

    st.subheader("Resumen financiero")

    try:

        mostrar_resumen_financiero()

    except Exception:

        st.error(
            "No se pudo recuperar el resumen financiero."
        )

    st.divider()

    with st.expander("Conexión con la base de datos"):

        if st.button("Verificar conexión"):

            try:

                categorias = obtener_categorias()

                st.success(
                    "Conexión con PostgreSQL exitosa."
                )

                tabla_categorias = pd.DataFrame(
                    categorias,
                    columns=[
                        "Identificador",
                        "Nombre",
                        "Descripción"
                    ]
                )

                st.dataframe(
                    tabla_categorias,
                    hide_index=True
                )

            except Exception:

                st.error(
                    "No se pudo conectar con la base de datos."
                )


def mostrar_confirmacion(movimientos, tipo_movimiento):

    st.success(
        "Posibles movimientos identificados."
    )

    tabla_movimientos = pd.DataFrame(movimientos)

    st.dataframe(
        tabla_movimientos,
        hide_index=True
    )

    total_movimientos = 0

    for movimiento in movimientos:

        total_movimientos += movimiento["Monto"]

    st.metric(
        "Monto total identificado",
        f"Bs {total_movimientos:.2f}"
    )

    st.info(
        "Revisa los datos antes de confirmar el registro."
    )

    columna_confirmar, columna_cancelar = st.columns(2)

    with columna_confirmar:

        confirmar = st.button("Confirmar registro")

    with columna_cancelar:

        cancelar = st.button("Cancelar")

    if confirmar:

        try:

            cantidad_movimientos = guardar_movimientos(
                movimientos,
                tipo_movimiento
            )

        except ValueError as error:

            st.warning(str(error))

        except Exception:

            st.error(
                "No se pudo completar el registro. "
                "Revisa el historial antes de reintentar."
            )

        else:

            st.session_state.resultado_mensaje = None

            st.session_state.aviso_registro = (
                f"Se registraron correctamente "
                f"{cantidad_movimientos} movimiento(s)."
            )

            st.rerun()

    elif cancelar:

        st.session_state.resultado_mensaje = None

        st.session_state.aviso_registro = (
            "Registro cancelado. "
            "No se guardó ningún movimiento."
        )

        st.rerun()


def mostrar_consulta(consulta):

    if consulta is None:

        st.warning(
            "No se pudo interpretar la consulta solicitada."
        )

        return

    try:

        if consulta["Tipo"] == "saldo":

            resumen = obtener_resumen_financiero()

            st.subheader("Saldo disponible")

            columna_ingresos, columna_gastos = st.columns(2)

            with columna_ingresos:

                st.metric(
                    "Total de ingresos",
                    f"Bs {resumen['Ingresos']:.2f}"
                )

            with columna_gastos:

                st.metric(
                    "Total de gastos",
                    f"Bs {resumen['Gastos']:.2f}"
                )

            st.metric(
                "Saldo disponible",
                f"Bs {resumen['Saldo']:.2f}"
            )

            st.write(
                f"Tu saldo disponible es de "
                f"Bs {resumen['Saldo']:.2f}."
            )

            return

        tipo_movimiento = consulta["Tipo"]
        categoria = consulta["Categoría"]
        periodo = consulta["Periodo"]
        fecha_inicio = consulta["Fecha_inicio"]
        fecha_fin = consulta["Fecha_fin"]

        total = obtener_total_movimientos(
            tipo_movimiento,
            categoria,
            fecha_inicio,
            fecha_fin
        )

        if categoria is None:

            nombre_categoria = "Todas las categorías"

        else:

            nombre_categoria = categoria

        filtros_consulta = [
            {
                "Información": "Tipo de movimiento",
                "Resultado": nombres_movimientos[tipo_movimiento]
            },
            {
                "Información": "Categoría",
                "Resultado": nombre_categoria
            },
            {
                "Información": "Periodo",
                "Resultado": periodo
            }
        ]

        st.table(
            pd.DataFrame(filtros_consulta).set_index(
                "Información"
            )
        )

        st.subheader("Resultado de la consulta")

        st.metric(
            "Monto total",
            f"Bs {total:.2f}"
        )

        if periodo == "Todo el historial":

            texto_periodo = "En todo el historial"

        else:

            texto_periodo = periodo

        if tipo_movimiento == "gasto":

            mensaje = (
                f"{texto_periodo} gastaste "
                f"Bs {total:.2f}"
            )

            if categoria is not None:

                mensaje += f" en {categoria}"

        else:

            mensaje = (
                f"{texto_periodo} recibiste "
                f"Bs {total:.2f}"
            )

        st.write(mensaje + ".")

    except Exception:

        st.error(
            "No se pudo recuperar la información solicitada."
        )


def mostrar_simulacion(gastos):

    try:

        resultado = calcular_simulacion(gastos)

        st.subheader("Gastos simulados")

        tabla_gastos = pd.DataFrame(gastos)

        st.dataframe(
            tabla_gastos,
            hide_index=True
        )

        st.subheader("Resultado de la simulación")

        columna_actual, columna_gasto, columna_resultante = st.columns(3)

        with columna_actual:

            st.metric(
                "Saldo actual",
                f"Bs {resultado['Saldo_actual']:.2f}"
            )

        with columna_gasto:

            st.metric(
                "Gasto simulado",
                f"Bs {resultado['Total_gastos']:.2f}"
            )

        with columna_resultante:

            st.metric(
                "Saldo resultante",
                f"Bs {resultado['Saldo_resultante']:.2f}"
            )

        if resultado["Saldo_suficiente"]:

            st.success(
                "El saldo disponible es suficiente "
                "para realizar este gasto."
            )

        else:

            monto_faltante = abs(
                resultado["Saldo_resultante"]
            )

            st.warning(
                f"El saldo es insuficiente. "
                f"Te faltarían Bs {monto_faltante:.2f}."
            )

        st.info(
            "Esta simulación no modifica la base de datos."
        )

    except Exception:

        st.error(
            "No se pudo realizar la simulación."
        )


def mostrar_asistente():

    st.title("Asistente de lenguaje natural")

    texto = st.text_area(
        "Escribe una instrucción",
        placeholder="gaste 25bs en taxi y 40 en almuerzo",
        key="texto_asistente",
        on_change=limpiar_resultado
    )

    if st.button("Procesar mensaje"):

        limpiar_resultado()

        if texto.strip() == "":

            st.warning(
                "Debes ingresar una instrucción."
            )

        else:

            documento = procesar_texto(texto)

            intencion = reconocer_intencion(documento)

            if intencion not in nombres_intenciones:

                intencion = "desconocida"

            resultado = {
                "Texto": texto,
                "Intencion": intencion,
                "Movimientos": [],
                "Consulta": None,
                "Simulacion": [],
                "Analisis": analizar_texto(documento),
                "Error": ""
            }

            if intencion in [
                "consultar_informacion",
                "desconocida"
            ]:

                try:

                    consulta = interpretar_consulta(
                        documento
                    )

                    if consulta is not None:

                        resultado["Intencion"] = (
                            "consultar_informacion"
                        )

                        resultado["Consulta"] = consulta

                except ValueError as error:

                    resultado["Intencion"] = (
                        "consultar_informacion"
                    )

                    resultado["Error"] = str(error)

            elif intencion in tipos_movimientos:

                try:

                    movimientos = preparar_movimientos(
                        documento,
                        intencion
                    )

                    resultado["Movimientos"] = movimientos

                except ValueError as error:

                    resultado["Error"] = str(error)

            elif intencion == "simular_gastos":

                try:

                    gastos = preparar_simulacion(
                        documento
                    )

                    resultado["Simulacion"] = gastos

                except ValueError as error:

                    resultado["Error"] = str(error)

            st.session_state.resultado_mensaje = resultado

    if st.session_state.aviso_registro != "":

        st.success(
            st.session_state.aviso_registro
        )

    resultado = st.session_state.resultado_mensaje

    if resultado is not None and resultado["Texto"] == texto:

        intencion = resultado["Intencion"]

        st.subheader("Interpretación del mensaje")

        st.write(
            "Intención identificada:",
            nombres_intenciones[intencion]
        )

        if resultado["Error"] != "":

            st.warning(resultado["Error"])

        elif intencion in tipos_movimientos:

            tipo_movimiento = tipos_movimientos[intencion]

            mostrar_confirmacion(
                resultado["Movimientos"],
                tipo_movimiento
            )

        elif intencion == "consultar_informacion":

            mostrar_consulta(
                resultado["Consulta"]
            )

        elif intencion == "establecer_presupuesto":

            st.info(
                "La gestión de presupuestos se considera "
                "una propuesta de implementación futura."
            )

        elif intencion == "simular_gastos":

            mostrar_simulacion(
                resultado["Simulacion"]
            )

        elif intencion == "gasto_planificado":

            st.info(
                "Se identificó un posible movimiento futuro. "
                "No se registrará como un movimiento realizado."
            )

        elif intencion == "negacion":

            st.warning(
                "Se identificó una negación. "
                "No se registrará ningún movimiento."
            )

        else:

            st.warning(
                "No se pudo reconocer una intención válida."
            )

        with st.expander("Ver análisis lingüístico"):

            tabla_analisis = pd.DataFrame(
                resultado["Analisis"]
            )

            st.dataframe(
                tabla_analisis,
                hide_index=True
            )


def mostrar_movimientos():

    st.title("Historial de movimientos")

    st.write(
        "Consulta los últimos 100 movimientos registrados "
        "en la base de datos."
    )

    try:

        movimientos = obtener_movimientos()

        if len(movimientos) == 0:

            st.info(
                "Todavía no existen movimientos registrados."
            )

        else:

            tabla_movimientos = pd.DataFrame(
                movimientos,
                columns=[
                    "Identificador",
                    "Concepto",
                    "Categoría",
                    "Tipo",
                    "Monto",
                    "Fecha"
                ]
            )

            tabla_movimientos["Fecha"] = pd.to_datetime(
                tabla_movimientos["Fecha"]
            ).dt.strftime("%d/%m/%Y")

            tabla_movimientos["Monto"] = (
                tabla_movimientos["Monto"].astype(float)
            )

            tabla_movimientos["Tipo"] = (
                tabla_movimientos["Tipo"].replace(
                    nombres_movimientos
                )
            )

            st.dataframe(
                tabla_movimientos,
                hide_index=True
            )

            st.write(
                f"Movimientos mostrados: {len(movimientos)}"
            )

    except Exception:

        st.error(
            "No se pudieron recuperar los movimientos."
        )


def mostrar_simulaciones():

    st.title("Simulación de gastos futuros")

    st.write(
        "Simula posibles gastos para conocer cómo "
        "afectarían a tu saldo disponible."
    )

    texto = st.text_area(
        "Describe los gastos que deseas simular",
        placeholder="200bs en zapatos y 50bs en comida",
        key="texto_simulacion"
    )

    if st.button("Realizar simulación"):

        if texto.strip() == "":

            st.warning(
                "Debes ingresar los gastos que deseas simular."
            )

        else:

            documento = procesar_texto(texto)

            intencion = reconocer_intencion(documento)

            if intencion in [
                "negacion",
                "registrar_ingreso"
            ]:

                st.warning(
                    "Ingresa solamente gastos hipotéticos."
                )

                return

            try:

                gastos = preparar_simulacion(documento)

                mostrar_simulacion(gastos)

                with st.expander("Ver análisis lingüístico"):

                    tabla_analisis = pd.DataFrame(
                        analizar_texto(documento)
                    )

                    st.dataframe(
                        tabla_analisis,
                        hide_index=True
                    )

            except ValueError as error:

                st.warning(str(error))


def mostrar_estadisticas():

    st.title("Estadísticas financieras")

    st.write(
        "Consulta la distribución de tus gastos "
        "y el estado de tus finanzas."
    )

    try:

        st.subheader("Resumen financiero")

        mostrar_resumen_financiero()

        st.divider()

        gastos = obtener_gastos_por_categoria()

        if len(gastos) == 0:

            st.info(
                "Todavía no existen gastos registrados."
            )

            return

        tabla_gastos = pd.DataFrame(gastos)

        total_gastos = tabla_gastos["Monto"].sum()

        tabla_gastos["Porcentaje"] = (
            tabla_gastos["Monto"] / total_gastos * 100
        ).round(2)

        st.subheader("Gastos por categoría")

        st.dataframe(
            tabla_gastos,
            hide_index=True,
            column_config={
                "Monto": st.column_config.NumberColumn(
                    "Monto (Bs)",
                    format="%.2f"
                ),
                "Porcentaje": st.column_config.NumberColumn(
                    "Porcentaje (%)",
                    format="%.2f"
                )
            }
        )

        st.divider()

        st.subheader("Distribución de gastos")

        orden_categorias = tabla_gastos["Categoría"].tolist()

        escala_colores = alt.Scale(
            domain=orden_categorias,
            scheme="tableau10"
        )

        informacion_grafico = [
            alt.Tooltip(
                "Categoría:N",
                title="Categoría"
            ),
            alt.Tooltip(
                "Monto:Q",
                title="Monto (Bs)",
                format=".2f"
            ),
            alt.Tooltip(
                "Porcentaje:Q",
                title="Porcentaje (%)",
                format=".2f"
            )
        ]

        columna_barras, columna_circular = st.columns(2)

        with columna_barras:

            st.write("Gastos por categoría")

            monto_maximo = tabla_gastos["Monto"].max()

            grafico_base = alt.Chart(tabla_gastos).encode(
                x=alt.X(
                    "Categoría:N",
                    title="Categoría",
                    sort=orden_categorias,
                    axis=alt.Axis(labelAngle=0)
                ),
                y=alt.Y(
                    "Monto:Q",
                    title="Monto (Bs)",
                    scale=alt.Scale(
                        zero=True,
                        domain=[0, float(monto_maximo) * 1.15]
                    )
                )
            )

            barras = grafico_base.mark_bar().encode(
                color=alt.Color(
                    "Categoría:N",
                    scale=escala_colores,
                    legend=None
                ),
                tooltip=informacion_grafico
            )

            etiquetas = grafico_base.mark_text(
                dy=-10,
                fontSize=14,
                fontWeight="bold",
                color="#FFFFFF",
                stroke="#202020",
                strokeWidth=0.8
            ).encode(
                text=alt.Text(
                    "Monto:Q",
                    format=".2f"
                )
            )

            grafico_barras = (
                barras + etiquetas
            ).properties(
                height=300
            )

            st.altair_chart(
                grafico_barras,
                use_container_width=True
            )

        with columna_circular:

            st.write("Distribución porcentual")

            grafico_circular = alt.Chart(
                tabla_gastos
            ).mark_arc().encode(
                theta=alt.Theta("Monto:Q"),
                color=alt.Color(
                    "Categoría:N",
                    scale=escala_colores,
                    sort=orden_categorias,
                    title="Categoría"
                ),
                order=alt.Order(
                    "Monto:Q",
                    sort="descending"
                ),
                tooltip=informacion_grafico
            ).properties(
                height=300
            )

            st.altair_chart(
                grafico_circular,
                use_container_width=True
            )

        st.divider()

        st.subheader("Categoría con mayor gasto")

        mayor_gasto = gastos[0]

        st.metric(
            mayor_gasto["Categoría"],
            f"Bs {mayor_gasto['Monto']:.2f}"
        )

    except Exception:

        st.error(
            "No se pudieron recuperar las estadísticas financieras."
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

    mostrar_inicio()

elif opcion == "Asistente":

    mostrar_asistente()

elif opcion == "Movimientos":

    mostrar_movimientos()

elif opcion == "Simulaciones":

    mostrar_simulaciones()

elif opcion == "Estadísticas":

    mostrar_estadisticas()

elif opcion == "Presupuestos":

    st.title("Presupuestos")

    st.info(
        "Propuesta de implementación futura."
    )

else:

    st.title(opcion)

    st.info(
        "Esta sección está pendiente de implementación."
    )