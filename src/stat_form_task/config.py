from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
DATA_DIR = ROOT_DIR / "data"
SRC_DIR = ROOT_DIR / "src/stat_form_task"
PROCESSED_FORM_FILEPATH = DATA_DIR / "processed_form"

EXCEL_FORM_FILEPATH = "data/form.xlsx"
# CSV_FORM_FILEPATH = "data/form.csv"
# JSON_FORM_FILEPATH = "data/form.json"
COLUMN_MAPPING = {
    "Marca temporal": ("timestamp", "datetime"),
    "¿Cuál es tu situación actual? (Selecciona la que más se ajuste)": (
        "current_situation",
        "categorical_nominal",
    ),
    "¿Cuántos años de experiencia tienes en el desarrollo software?": (
        "software_dev_experience",
        "categorical_ordinal",
    ),
    "¿En qué ámbito tienes más experiencia?": (
        "main_experience_domain",
        "categorical_nominal",
    ),
    "¿Cuál es tu nivel de experiencia gestionando contenedores (Docker, Podman, Kubernetes)?": (
        "container_experience_level",
        "numeric_likert",
    ),
    "¿Qué herramientas conoces o usas habitualmente?": (
        "tools_used",
        "categorical_multiselect",
    ),
    '"Una interfaz gráfica (UI) ayuda a entender mejor cómo se relacionan los contenedores, redes y volúmenes que la línea de comandos"': (
        "ui_helps_understanding",
        "numeric_likert",
    ),
    '"El uso de comandos en la terminal aumenta el riesgo de cometer errores destructivos accidentales (ej. borrar volúmenes o imágenes equivocadas) en comparación con una UI"': (
        "cli_risk_destructive_errors",
        "numeric_likert",
    ),
    "Cuando olvidas cómo hacer una operación (ej. limpiar volúmenes huérfanos o escalar un servicio), ¿qué te resulta más rápido?": (
        "faster_when_forgotten",
        "categorical_nominal",
    ),
    "¿Cuáles son los principales motivos de frustración o bloqueo que has experimentado al trabajar exclusivamente por línea de comandos (CLI)?": (
        "cli_frustrations",
        "categorical_multiselect",
    ),
    "¿Cuáles son los principales motivos de frustración o bloqueo que has experimentado al trabajar exclusivamente con interfaces gráficas(UI)?": (
        "ui_frustrations",
        "categorical_multiselect",
    ),
    "A la hora de escalar servicios (aumentar réplicas, gestionar recursos CPU/RAM o actualizar versiones sin caída), ¿qué enfoque consideras más útil y fiable?": (
        "best_approach_scaling",
        "categorical_nominal",
    ),
    "Valora del la dificultad de encontrar el origen de un fallo (revisar logs y variables de entorno de un despliegue, un crash inesperado...) en un sistema con varios contenedores usando tanto la CLI y la UI. [Muy Fácil]": (
        "troubleshooting_very_easy",
        "categorical_grid",
    ),
    "Valora del la dificultad de encontrar el origen de un fallo (revisar logs y variables de entorno de un despliegue, un crash inesperado...) en un sistema con varios contenedores usando tanto la CLI y la UI. [Fácil]": (
        "troubleshooting_easy",
        "categorical_grid",
    ),
    "Valora del la dificultad de encontrar el origen de un fallo (revisar logs y variables de entorno de un despliegue, un crash inesperado...) en un sistema con varios contenedores usando tanto la CLI y la UI. [Media]": (
        "troubleshooting_medium",
        "categorical_grid",
    ),
    "Valora del la dificultad de encontrar el origen de un fallo (revisar logs y variables de entorno de un despliegue, un crash inesperado...) en un sistema con varios contenedores usando tanto la CLI y la UI. [Difícil]": (
        "troubleshooting_hard",
        "categorical_grid",
    ),
    "Valora del la dificultad de encontrar el origen de un fallo (revisar logs y variables de entorno de un despliegue, un crash inesperado...) en un sistema con varios contenedores usando tanto la CLI y la UI. [Muy Difícil]": (
        "troubleshooting_very_hard",
        "categorical_grid",
    ),
    "¿Qué funcionalidad echas más en falta cuando trabajas únicamente con una UI? ": (
        "missing_ui_functionality",
        "categorical_multiselect",
    ),
    "Para tareas repetitivas del día a día (levantar, reiniciar, reconstruir imágenes), ¿cuál te permite trabajar más rápido una vez conoces la herramienta?": (
        "faster_for_repetitive_tasks",
        "categorical_nominal",
    ),
    "Indica qué herramienta usas más  (CLI o UI) \n\nSi se diera el caso ¿En qué escenario te verías cambiando tu herramienta de preferencia por la alternativa?": (
        "most_used_tool_and_change_scenario",
        "free_text",
    ),
}

ORDINAL_ORDERS = {
    "software_dev_experience": [
        "Entre 1 y 2 años",
        "Entre 3 y 5 años",
        "Entre 6 y 10 años",
        "Más de 10 años",
    ]
}

# Exact option strings (needed because several options contain commas inside their text)
CLI_OPTIONS = [
    "Memorizar flags, parámetros largos o sintaxis poco intuitiva",
    "Falta de una visión panorámica rápida de qué contenedores están activos, pausados o con errores.",
    "Dificultad para leer logs extensos o seguir múltiples flujos de salida a la vez.",
    "Miedo a ejecutar comandos irreversibles o destructivos (prune, rm -f, etc.).",
    "Tener que escribir comandos repetitivos constantemente.",
    "Ninguna, me siento completamente cómodo en la terminal",
    "Nunca uso CLI para la gestión de contenedores",
    "Antes no existian los llm, las documentaciones eran tediosas",
]

UI_OPTIONS = [
    "Lentitud al abrirse o consumo excesivo de memoria RAM / batería.",
    "Imposibilidad de automatizar o guardar una secuencia de clics para repetirla después.",
    "Menús sobrecargados donde cuesta encontrar opciones específicas.",
    "Limitaciones o falta de soporte cuando necesito escalar servicios o usar configuraciones avanzadas.",
    "Sensación de que oculta lo que realmente ocurre por debajo (falta de transparencia).",
    "Ninguna, prefiero la UI para casi todo",
    "falta de flexibilidad y libertad, los entornos gráficos tienen limitaciones de programación",
]

SHORT_CLI_LABELS = [
    "Otras (sin LLM/docs)",
    "Nunca uso CLI",
    "Ninguna",
    "Comandos repetitivos",
    "Miedo a errores destructivos",
    "Dificultad con logs extensos",
    "Falta visión panorámica",
    "Memorizar flags / sintaxis",
]

SHORT_UI_LABELS = [
    "Falta de flexibilidad (texto libre)",
    "Ninguna",
    "Falta de transparencia",
    "Limitaciones al escalar / config.",
    "Menús sobrecargados",
    "No permite automatizar",
    "Lentitud / alto consumo RAM",
]

LIKERT_COLS = [
    "container_experience_level",
    "ui_helps_understanding",
    "cli_risk_destructive_errors",
]

SINGLE_CHOICE_COLS = [
    "current_situation",
    "software_dev_experience",
    "main_experience_domain",
    "faster_when_forgotten",
    "best_approach_scaling",
    "faster_for_repetitive_tasks",
]

TROUBLESHOOTING_GRID = {
    "troubleshooting_very_easy": "Muy Fácil",
    "troubleshooting_easy": "Fácil",
    "troubleshooting_medium": "Media",
    "troubleshooting_hard": "Difícil",
    "troubleshooting_very_hard": "Muy Difícil",
}

TOOLS_NORMALIZE_MAP = {
    "podían": "Podman",
    "podman": "Podman",
}

DEMOGRAPHIC_COLS = [
    "current_situation",
    "software_dev_experience",
    "main_experience_domain",
]

OUTCOME_CAT_COLS = [
    "faster_when_forgotten",
    "best_approach_scaling",
    "faster_for_repetitive_tasks",
]

DEMOGRAPHIC_NORMALIZE_MAP = {
    "main_experience_domain": {
        "Desaarrollo Backend": "Desarrollo Backend",
    },
    "current_situation": {
        "cursando y trabajando en algo relacionado al desarrollo de software": (
            "Cursando y trabajando en algo relacionado con desarrollo software"
        ),
    },
}

EXPERIENCE_ORDINAL_MAP = {
    "Entre 1 y 2 años": 1,
    "Entre 3 y 5 años": 2,
    "Entre 6 y 10 años": 3,
    "Más de 10 años": 4,
}