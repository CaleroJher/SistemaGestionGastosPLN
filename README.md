# Sistema inteligente de gestión de gastos mediante PLN

Proyecto académico de la materia Inteligencia Artificial II.

## Descripción

Sistema que permite registrar, consultar, analizar y simular gastos personales
mediante instrucciones en lenguaje natural en español. Utiliza spaCy para interpretar
los mensajes, PostgreSQL para almacenar los movimientos y Streamlit para presentar
los resultados.

## Objetivo

Aplicar técnicas de procesamiento del lenguaje natural (PLN) para transformar
instrucciones escritas por el usuario en operaciones concretas de gestión financiera.

## Funcionalidades implementadas

- Registro de uno o varios gastos por mensaje, con una fecha común.
- Registro de un ingreso por mensaje.
- Extracción de montos, conceptos y fechas.
- Clasificación automática de gastos por categoría.
- Confirmación o cancelación antes de guardar los movimientos.
- Historial de los últimos 100 movimientos registrados.
- Resumen de ingresos, gastos y saldo disponible.
- Consultas de saldo, ingresos y gastos mediante lenguaje natural.
- Consultas de gastos por categoría y consultas por periodos compatibles.
- Simulación de gastos hipotéticos y aviso de saldo insuficiente, sin guardar movimientos.
- Estadísticas de todo el historial: montos y porcentajes por categoría, gráficos
  de barras y circular, y categoría con mayor gasto.
- Reconocimiento de negaciones y movimientos futuros para evitar registros incorrectos.
- Visualización del análisis lingüístico de las instrucciones.

## Tecnologías utilizadas

| Tecnología | Uso |
| --- | --- |
| Python | Lógica de la aplicación |
| spaCy (`es_core_news_sm`) | Análisis lingüístico y patrones |
| Streamlit | Interfaz web |
| Pandas | Tablas y cálculo de porcentajes |
| Altair | Gráficos de estadísticas |
| Psycopg | Conexión a PostgreSQL |
| PostgreSQL y Supabase | Almacenamiento de datos |
| Git y GitHub | Control de versiones |
| Streamlit Community Cloud | Despliegue |

## Técnicas de procesamiento del lenguaje natural

El sistema utiliza el modelo preentrenado de español `es_core_news_sm` y reglas
definidas en el proyecto:

- Preparación y normalización de texto: espacios, mayúsculas, tildes y montos unidos a la moneda.
- Tokenización: separación del mensaje en unidades lingüísticas.
- Lematización: obtención de la forma base de las palabras.
- Etiquetado gramatical y análisis de dependencias: información lingüística mostrada al usuario.
- Rasgos morfológicos: apoyo al reconocimiento de expresiones futuras.
- `Matcher` de spaCy: extracción de gastos e ingresos mediante patrones de tokens.
- Expresiones regulares: apoyo al reconocimiento de montos, fechas y consultas.
- Reconocimiento de intenciones y clasificación de gastos mediante reglas y palabras clave.

No se entrena un modelo personalizado. El saldo simulado se calcula restando
los gastos hipotéticos del saldo disponible; no es una predicción financiera.

## Estructura del proyecto

```text
GestionGastosPLN/
├── .gitignore
├── base_datos.py
├── clasificador_gastos.py
├── consultas_datos.py
├── consultas_pln.py
├── esquema.sql
├── extractor_fechas.py
├── extractor_ingresos.py
├── main.py
├── procesador_pln.py
├── simulador_gastos.py
├── README.md
└── requirements.txt
```

| Archivo | Responsabilidad |
| --- | --- |
| `main.py` | Interfaz, navegación, presentación y confirmación de operaciones |
| `procesador_pln.py` | Preparación del texto, análisis, intenciones y extracción de gastos |
| `clasificador_gastos.py` | Clasificación de gastos mediante palabras y lemas |
| `extractor_fechas.py` | Interpretación y validación de fechas |
| `extractor_ingresos.py` | Extracción y validación de ingresos |
| `consultas_pln.py` | Interpretación de consultas en lenguaje natural |
| `simulador_gastos.py` | Preparación y cálculo de simulaciones |
| `base_datos.py` | Conexión, almacenamiento e historial |
| `consultas_datos.py` | Consultas de saldo, totales y estadísticas |
| `esquema.sql` | Creación de tablas y categorías iniciales |
| `requirements.txt` | Dependencias del proyecto |

## Instalación y configuración

Clonar el repositorio:

```bash
git clone https://github.com/CaleroJher/SistemaGestionGastosPLN.git
cd SistemaGestionGastosPLN
```

Crear un entorno virtual:

```bash
python -m venv .venv
```

Activarlo en Git Bash (Windows):

```bash
source .venv/Scripts/activate
```

Instalar las dependencias:

```bash
python -m pip install -r requirements.txt
```

El modelo de español de spaCy se instala mediante la dependencia incluida en
`requirements.txt`.

### Base de datos

Para una base de datos nueva, ejecutar `esquema.sql` una sola vez en el SQL Editor
de Supabase. Si las tablas ya existen, no volver a ejecutar el esquema sobre ellas.

Crear localmente el archivo `.streamlit/secrets.toml` con los datos reales de la
conexión PostgreSQL proporcionados por Supabase:

```toml
[base_datos]
servidor = "SERVIDOR"
puerto = 5432
nombre = "NOMBRE_BASE_DE_DATOS"
usuario = "USUARIO"
contrasena = "CONTRASENA"
```

El servidor, puerto y usuario dependen de la modalidad de conexión configurada.
No publicar este archivo ni las credenciales. En Streamlit Community Cloud,
configurar los mismos valores en la sección de Secrets de la aplicación.

## Ejecución local

```bash
python -m streamlit run main.py
```

## Ejemplos de instrucciones

| Instrucción | Operación |
| --- | --- |
| `gaste 50bs en comida` | Registrar un gasto |
| `gaste 25bs en taxi y 40 en almuerzo` | Registrar varios gastos |
| `gaste 30bs en fotocopias ayer` | Registrar un gasto con fecha relativa |
| `gaste 50bs en comida el 27/11/2026` | Registrar un gasto con fecha explícita válida |
| `recibi 500bs por mi trabajo` | Registrar un ingreso |
| `cuanto dinero tengo` | Consultar el saldo |
| `cuanto gaste en transporte` | Consultar gastos por categoría |
| `cuanto gaste en comida este mes` | Consultar gastos por categoría y periodo |
| `cuanto recibi ayer` | Consultar ingresos por periodo |
| `si gasto 200bs en zapatos` | Simular un gasto |
| `no gaste 50bs en comida` | Reconocer una negación sin registrar |
| `mañana gastare 100bs en transporte` | Reconocer un movimiento futuro sin registrar |

En la sección Simulaciones también se puede ingresar directamente
`200bs en zapatos y 50bs en comida`.

Los registros requieren confirmación del usuario. Las consultas, estadísticas y
simulaciones no insertan movimientos.

## Aplicación desplegada

https://sistemagestiongastospln.streamlit.app

## Limitaciones

- El sistema interpreta instrucciones en español compatibles con los patrones
  definidos; no comprende cualquier frase ni mantiene una conversación contextual.
- Los montos se expresan en bolivianos, sin separadores de miles y con hasta dos decimales.
- Los gastos se extraen con el patrón monto, moneda opcional, `en` y concepto
  de una palabra significativa. Los ingresos requieren la moneda.
- Los registros admiten una fecha por mensaje: hoy, ayer, anteayer, hace N días
  o una fecha numérica en formato día/mes/año. No se permiten fechas futuras.
- Las consultas admiten todo el historial, hoy, ayer, anteayer y este mes.
  El filtro por categoría se aplica a gastos.
- La clasificación depende de un vocabulario definido; si no hay una categoría
  única reconocida, se utiliza Otros.
- Las simulaciones evalúan gastos hipotéticos sobre el saldo actual.
- La aplicación es una demostración académica con datos compartidos y no
  dispone de autenticación individual. No introducir información financiera sensible.

## Propuestas de implementación futura

- Gestión de presupuestos por categoría y alertas de límites.
- Gestión de devoluciones.
- Ampliación de patrones lingüísticos y categorías.
- Autenticación y separación de movimientos por usuario.

Estas propuestas no forman parte de las funcionalidades implementadas actualmente.
