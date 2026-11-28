import streamlit as st
import pandas as pd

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
        "Registra tus ingresos y gastos, consulta tus movimientos, "
        "establece presupuestos y simula gastos futuros."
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

        total_movimientos = (
            total_movimientos + movimiento["Monto"]
        )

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

            mostrar_ingresos, mostrar_gastos = st.columns(2)

            with mostrar_ingresos:

                st.metric(
                    "Total de ingresos",
                    f"Bs {resumen['Ingresos']:.2f}"
                )

            with mostrar_gastos:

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
                "El usuario desea establecer un presupuesto. "
                "El módulo de presupuestos aún está pendiente."
            )

        elif intencion == "simular_gastos":

            st.info(
                "Se identificó una situación hipotética. "
                "El módulo de simulaciones aún está pendiente."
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

else:

    st.title(opcion)

    st.info(
        "Esta sección está pendiente de implementación."
    )