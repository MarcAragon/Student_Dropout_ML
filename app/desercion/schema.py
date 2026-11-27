"""Feature metadata and label maps shared by the app, pipeline and dashboard."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

FeatureKind = Literal["category", "ordinal", "binary", "integer", "decimal"]
ModelRole = Literal["target_encoded", "numeric"]

MODEL_FEATURES: tuple[str, ...] = (
    "Marital status",
    "Application mode",
    "Course",
    "Mother's occupation",
    "Father's occupation",
    "Gender",
    "Age at enrollment",
    "International",
    "Displaced",
    "Educational special needs",
    "Application order",
    "Previous qualification",
    "Previous qualification (grade)",
    "Admission grade",
    "Daytime/evening attendance",
    "Mother's qualification",
    "Father's qualification",
    "Scholarship holder",
    "Debtor",
    "Tuition fees up to date",
    "S1 (credited)",
    "S1 (enrolled)",
    "S1 (evaluations)",
    "S1 (approved)",
    "S1 (grade)",
    "S1 (without evaluations)",
    "S2 (credited)",
    "S2 (without evaluations)",
)

CATEGORICAL_MODEL_FEATURES: tuple[str, ...] = MODEL_FEATURES[:5]
NUMERIC_MODEL_FEATURES: tuple[str, ...] = MODEL_FEATURES[5:]
TARGET_ENCODED_COLUMNS: tuple[str, ...] = tuple(
    f"{name}_te" for name in CATEGORICAL_MODEL_FEATURES
)
MODEL_INPUT_COLUMNS: tuple[str, ...] = TARGET_ENCODED_COLUMNS + NUMERIC_MODEL_FEATURES

MARITAL_LABELS: dict[int, str] = {
    1: "Soltero",
    2: "Casado",
    3: "Viudo",
    4: "Divorciado",
    5: "Unión de hecho",
    6: "Separado legalmente",
}

APPLICATION_LABELS: dict[int, str] = {
    1: "1ª fase - contingente general",
    2: "Ordenanza 612/93",
    5: "1ª fase - contingente especial (Azores)",
    7: "Titulares de otros cursos superiores",
    10: "Ordenanza 854-B/99",
    15: "Estudiante internacional",
    16: "1ª fase - contingente especial (Madeira)",
    17: "2ª fase - contingente general",
    18: "3ª fase - contingente general",
    26: "Ordenanza 533-A/99 (b2)",
    27: "Ordenanza 533-A/99 (b3)",
    39: "Mayor de 23 años",
    42: "Transferencia",
    43: "Cambio de curso",
    44: "Diploma de especialización tecnológica",
    51: "Cambio de institución/curso",
    53: "Diploma de ciclo corto",
    57: "Cambio de institución/curso (internacional)",
}

APPLICATION_SHORT: dict[str, str] = {
    "1ª fase - contingente general": "1.ª fase general",
    "Ordenanza 612/93": "Ordenanza 612/93",
    "1ª fase - contingente especial (Azores)": "1.ª fase Azores",
    "Titulares de otros cursos superiores": "Otros cursos superiores",
    "Ordenanza 854-B/99": "Ordenanza 854-B/99",
    "Estudiante internacional": "Internacional",
    "1ª fase - contingente especial (Madeira)": "1.ª fase Madeira",
    "2ª fase - contingente general": "2.ª fase general",
    "3ª fase - contingente general": "3.ª fase general",
    "Ordenanza 533-A/99 (b2)": "Ordenanza 533-A/99 (b2)",
    "Ordenanza 533-A/99 (b3)": "Ordenanza 533-A/99 (b3)",
    "Mayor de 23 años": "Mayor de 23",
    "Transferencia": "Transferencia",
    "Cambio de curso": "Cambio de curso",
    "Diploma de especialización tecnológica": "Especialización tecnológica",
    "Cambio de institución/curso": "Cambio de institución",
    "Diploma de ciclo corto": "Ciclo corto",
    "Cambio de institución/curso (internacional)": "Cambio internacional",
}

COURSE_LABELS: dict[int, str] = {
    33: "Tecnologías de biocombustibles",
    171: "Animación y diseño multimedia",
    8014: "Servicio social (nocturno)",
    9003: "Agronomía",
    9070: "Diseño de comunicación",
    9085: "Enfermería veterinaria",
    9119: "Ing. Informática",
    9130: "Equinocultura",
    9147: "Gestión",
    9238: "Servicio social",
    9254: "Turismo",
    9500: "Enfermería",
    9556: "Higiene oral",
    9670: "Gestión de publicidad y marketing",
    9773: "Periodismo y comunicación",
    9853: "Educación básica",
    9991: "Gestión (nocturno)",
}

COURSE_SHORT: dict[str, str] = {
    "Tecnologías de biocombustibles": "Biocombustibles",
    "Animación y diseño multimedia": "Animación y multimedia",
    "Servicio social (nocturno)": "Servicio social (nocturno)",
    "Agronomía": "Agronomía",
    "Diseño de comunicación": "Diseño de comunicación",
    "Enfermería veterinaria": "Enfermería veterinaria",
    "Ing. Informática": "Ing. Informática",
    "Equinocultura": "Equinocultura",
    "Gestión": "Gestión",
    "Servicio social": "Servicio social",
    "Turismo": "Turismo",
    "Enfermería": "Enfermería",
    "Higiene oral": "Higiene oral",
    "Gestión de publicidad y marketing": "Publicidad y marketing",
    "Periodismo y comunicación": "Periodismo y comunicación",
    "Educación básica": "Educación básica",
    "Gestión (nocturno)": "Gestión (nocturno)",
}

OCCUPATION_LABELS: dict[int, str] = {
    0: "Estudiante",
    1: "Representantes del Poder Legislativo y de Órganos Ejecutivos, Directores y Gerentes Ejecutivos",
    2: "Especialistas en Actividades Intelectuales y Científicas",
    3: "Técnicos y Profesiones de Nivel Intermedio",
    4: "Personal Administrativo",
    5: "Trabajadores de Servicios Personales, de Seguridad y Vendedores",
    6: "Agricultores y Trabajadores Calificados de la Agricultura, Pesca y Silvicultura",
    7: "Trabajadores Calificados de la Industria, Construcción y Artesanos",
    8: "Operadores de Instalaciones y Máquinas y Trabajadores de Ensamblaje",
    9: "Trabajadores No Calificados",
    10: "Profesiones de las Fuerzas Armadas",
    90: "Otra Situación",
    99: "En blanco",
    122: "Profesionales de la salud",
    123: "Profesores",
    125: "Especialistas en tecnologías de la información y la comunicación (TIC)",
    131: "Técnicos y profesiones de nivel intermedio de ciencias e ingeniería",
    132: "Técnicos y profesionales de nivel intermedio de la salud",
    134: "Técnicos de nivel intermedio de servicios jurídicos, sociales, deportivos, culturales y similares",
    141: "Empleados de oficina, secretarios en general y operadores de procesamiento de datos",
    143: "Operadores de datos, contabilidad, estadística, servicios financieros y registros",
    144: "Otro personal de apoyo administrativo",
    151: "Trabajadores de servicios personales",
    152: "Vendedores",
    153: "Trabajadores de cuidado personal y similares",
    171: "Trabajadores calificados de la construcción y similares, excepto electricistas",
    173: "Trabajadores calificados de la impresión, fabricación de instrumentos de precisión, joyeros, artesanos y similares",
    175: "Trabajadores de la transformación de alimentos, carpintería, confección y otras industrias y oficios",
    191: "Trabajadores de limpieza",
    192: "Trabajadores no calificados de la agricultura, producción animal, pesca y silvicultura",
    193: "Trabajadores no calificados de la industria extractiva, construcción, manufactura y transporte",
    194: "Asistentes de preparación de comidas",
}

OCCUPATION_SHORT: dict[str, str] = {
    "Estudiante": "Estudiante",
    "Representantes del Poder Legislativo y de Órganos Ejecutivos, Directores y Gerentes Ejecutivos": "Directivos y gerentes",
    "Especialistas en Actividades Intelectuales y Científicas": "Especialistas científicos",
    "Técnicos y Profesiones de Nivel Intermedio": "Técnicos de nivel intermedio",
    "Personal Administrativo": "Personal administrativo",
    "Trabajadores de Servicios Personales, de Seguridad y Vendedores": "Servicios y ventas",
    "Agricultores y Trabajadores Calificados de la Agricultura, Pesca y Silvicultura": "Agricultura y pesca",
    "Trabajadores Calificados de la Industria, Construcción y Artesanos": "Industria y construcción",
    "Operadores de Instalaciones y Máquinas y Trabajadores de Ensamblaje": "Operadores de máquinas",
    "Trabajadores No Calificados": "Trabajadores no calificados",
    "Profesiones de las Fuerzas Armadas": "Fuerzas armadas",
    "Otra Situación": "Otra situación",
    "En blanco": "En blanco",
    "Profesionales de la salud": "Profesionales de salud",
    "Profesores": "Profesores",
    "Especialistas en tecnologías de la información y la comunicación (TIC)": "Especialistas TIC",
    "Técnicos y profesiones de nivel intermedio de ciencias e ingeniería": "Técnicos de ciencias e ingeniería",
    "Técnicos y profesionales de nivel intermedio de la salud": "Técnicos de salud",
    "Técnicos de nivel intermedio de servicios jurídicos, sociales, deportivos, culturales y similares": "Técnicos de servicios",
    "Empleados de oficina, secretarios en general y operadores de procesamiento de datos": "Oficina y secretaría",
    "Operadores de datos, contabilidad, estadística, servicios financieros y registros": "Datos y contabilidad",
    "Otro personal de apoyo administrativo": "Apoyo administrativo",
    "Trabajadores de servicios personales": "Servicios personales",
    "Vendedores": "Vendedores",
    "Trabajadores de cuidado personal y similares": "Cuidado personal",
    "Trabajadores calificados de la construcción y similares, excepto electricistas": "Construcción",
    "Trabajadores calificados de la impresión, fabricación de instrumentos de precisión, joyeros, artesanos y similares": "Artesanos e impresión",
    "Trabajadores de la transformación de alimentos, carpintería, confección y otras industrias y oficios": "Alimentos y oficios",
    "Trabajadores de limpieza": "Limpieza",
    "Trabajadores no calificados de la agricultura, producción animal, pesca y silvicultura": "Agricultura no calificada",
    "Trabajadores no calificados de la industria extractiva, construcción, manufactura y transporte": "Industria no calificada",
    "Asistentes de preparación de comidas": "Preparación de comidas",
}

PREVIOUS_QUALIFICATION_CODE_TO_LEVEL: dict[int, int] = {
    38: 0,
    19: 1,
    15: 2,
    14: 3,
    10: 4,
    12: 5,
    9: 6,
    1: 7,
    39: 8,
    42: 9,
    6: 10,
    2: 11,
    3: 11,
    40: 11,
    4: 12,
    43: 12,
    5: 13,
}

PARENT_QUALIFICATION_CODE_TO_LEVEL: dict[int, int] = {
    35: 0,
    36: 1,
    37: 2,
    38: 3,
    11: 4,
    26: 5,
    30: 6,
    29: 7,
    19: 8,
    14: 9,
    10: 10,
    12: 11,
    27: 12,
    9: 13,
    1: 14,
    18: 15,
    22: 16,
    39: 17,
    42: 18,
    6: 19,
    2: 20,
    3: 20,
    40: 20,
    41: 21,
    4: 22,
    43: 22,
    5: 23,
    44: 23,
}

PREVIOUS_QUALIFICATION_LABELS: dict[int, str] = {
    0: "Básica 2.º ciclo",
    1: "Básica 3.er ciclo",
    2: "10.º año no completado",
    3: "10.º año",
    4: "11.º año no completado",
    5: "Otro 11.º año",
    6: "12.º año no completado",
    7: "Secundaria",
    8: "Especialización tecnológica",
    9: "Técnico superior profesional",
    10: "Frecuencia de educación superior",
    11: "Superior — grado / bachelor",
    12: "Maestría",
    13: "Doctorado",
}

PARENT_QUALIFICATION_LABELS: dict[int, str] = {
    0: "No sabe leer ni escribir",
    1: "Sabe leer sin 4.º año",
    2: "Básica 1.er ciclo",
    3: "Básica 2.º ciclo",
    4: "7.º año (antiguo)",
    5: "7.º año",
    6: "8.º año",
    7: "9.º año no completado",
    8: "Básica 3.er ciclo",
    9: "10.º año",
    10: "11.º año no completado",
    11: "Otro 11.º año",
    12: "2.º ciclo de bachillerato",
    13: "12.º año no completado",
    14: "Secundaria",
    15: "Curso de comercio general",
    16: "Curso técnico-profesional",
    17: "Curso de especialización tecnológica",
    18: "Curso técnico superior profesional",
    19: "Frecuencia de educación superior",
    20: "Superior — pregrado / grado",
    21: "Estudios superiores especializados",
    22: "Maestría",
    23: "Doctorado",
}

BINARY_LABELS: dict[str, dict[int, str]] = {
    "gender": {0: "Femenino", 1: "Masculino"},
    "international": {0: "No", 1: "Sí"},
    "displaced": {0: "No", 1: "Sí"},
    "educational_special_needs": {0: "No", 1: "Sí"},
    "daytime_evening_attendance": {0: "Nocturno", 1: "Diurno"},
    "scholarship_holder": {0: "No", 1: "Sí"},
    "debtor": {0: "No", 1: "Sí"},
    "tuition_fees_up_to_date": {0: "No", 1: "Sí"},
}


@dataclass(frozen=True)
class FeatureSpec:
    key: str
    model_name: str
    label: str
    short_label: str
    group: str
    kind: FeatureKind
    model_role: ModelRole
    help: str
    options: tuple[object, ...] = field(default_factory=tuple)
    min_value: float | None = None
    max_value: float | None = None
    step: float | None = None
    default: object | None = None
    unit: str = ""


def _cat_options(labels: dict[int, str]) -> tuple[str, ...]:
    return tuple(sorted(labels.values()))


FEATURES: tuple[FeatureSpec, ...] = (
    FeatureSpec(
        "marital_status",
        "Marital status",
        "Estado civil",
        "Estado civil",
        "Perfil personal",
        "category",
        "target_encoded",
        "Estado civil declarado en la matrícula.",
        _cat_options(MARITAL_LABELS),
        default="Soltero",
    ),
    FeatureSpec(
        "application_mode",
        "Application mode",
        "Vía de acceso",
        "Vía de acceso",
        "Acceso y curso",
        "category",
        "target_encoded",
        "Vía administrativa por la que se accedió al curso.",
        _cat_options(APPLICATION_LABELS),
        default="1ª fase - contingente general",
    ),
    FeatureSpec(
        "course",
        "Course",
        "Curso",
        "Curso",
        "Acceso y curso",
        "category",
        "target_encoded",
        "Titulación en la que está matriculado el estudiante.",
        _cat_options(COURSE_LABELS),
        default="Enfermería",
    ),
    FeatureSpec(
        "mother_occupation",
        "Mother's occupation",
        "Ocupación de la madre",
        "Ocupación madre",
        "Contexto familiar",
        "category",
        "target_encoded",
        "Categoría profesional principal de la madre.",
        _cat_options(OCCUPATION_LABELS),
        default="Trabajadores de servicios personales",
    ),
    FeatureSpec(
        "father_occupation",
        "Father's occupation",
        "Ocupación del padre",
        "Ocupación padre",
        "Contexto familiar",
        "category",
        "target_encoded",
        "Categoría profesional principal del padre.",
        _cat_options(OCCUPATION_LABELS),
        default="Trabajadores Calificados de la Industria, Construcción y Artesanos",
    ),
    FeatureSpec(
        "gender",
        "Gender",
        "Género",
        "Género",
        "Perfil personal",
        "binary",
        "numeric",
        "Género registrado en la matrícula.",
        (0, 1),
        default=0,
    ),
    FeatureSpec(
        "age_at_enrollment",
        "Age at enrollment",
        "Edad al matricularse",
        "Edad",
        "Perfil personal",
        "integer",
        "numeric",
        "Edad en el momento de la matrícula.",
        min_value=16,
        max_value=90,
        step=1,
        default=20,
        unit="años",
    ),
    FeatureSpec(
        "international",
        "International",
        "Estudiante internacional",
        "Internacional",
        "Perfil personal",
        "binary",
        "numeric",
        "¿Procede de otro país?",
        (0, 1),
        default=0,
    ),
    FeatureSpec(
        "displaced",
        "Displaced",
        "Estudiante desplazado",
        "Desplazado",
        "Perfil personal",
        "binary",
        "numeric",
        "¿Se desplazó desde su residencia habitual?",
        (0, 1),
        default=0,
    ),
    FeatureSpec(
        "educational_special_needs",
        "Educational special needs",
        "Necesidades educativas especiales",
        "NEE",
        "Perfil personal",
        "binary",
        "numeric",
        "¿Tiene necesidades educativas especiales reconocidas?",
        (0, 1),
        default=0,
    ),
    FeatureSpec(
        "application_order",
        "Application order",
        "Orden de la solicitud",
        "Orden solicitud",
        "Acceso y curso",
        "integer",
        "numeric",
        "Orden de preferencia del curso en la solicitud (0–9).",
        min_value=0,
        max_value=9,
        step=1,
        default=1,
    ),
    FeatureSpec(
        "previous_qualification",
        "Previous qualification",
        "Titulación previa",
        "Titulación previa",
        "Acceso y curso",
        "ordinal",
        "numeric",
        "Nivel de la titulación con la que accede al curso.",
        tuple(PREVIOUS_QUALIFICATION_LABELS.keys()),
        default=7,
    ),
    FeatureSpec(
        "previous_qualification_grade",
        "Previous qualification (grade)",
        "Nota de la titulación previa",
        "Nota previa",
        "Acceso y curso",
        "decimal",
        "numeric",
        "Nota media de la titulación previa (escala 0–200).",
        min_value=0.0,
        max_value=200.0,
        step=0.1,
        default=125.0,
    ),
    FeatureSpec(
        "admission_grade",
        "Admission grade",
        "Nota de admisión",
        "Nota admisión",
        "Acceso y curso",
        "decimal",
        "numeric",
        "Nota de admisión al curso (escala 0–200).",
        min_value=0.0,
        max_value=200.0,
        step=0.1,
        default=125.0,
    ),
    FeatureSpec(
        "daytime_evening_attendance",
        "Daytime/evening attendance",
        "Turno de asistencia",
        "Turno",
        "Acceso y curso",
        "binary",
        "numeric",
        "Turno en el que asiste a clase.",
        (0, 1),
        default=1,
    ),
    FeatureSpec(
        "mother_qualification",
        "Mother's qualification",
        "Nivel educativo de la madre",
        "Nivel madre",
        "Contexto familiar",
        "ordinal",
        "numeric",
        "Nivel educativo más alto alcanzado por la madre.",
        tuple(PARENT_QUALIFICATION_LABELS.keys()),
        default=14,
    ),
    FeatureSpec(
        "father_qualification",
        "Father's qualification",
        "Nivel educativo del padre",
        "Nivel padre",
        "Contexto familiar",
        "ordinal",
        "numeric",
        "Nivel educativo más alto alcanzado por el padre.",
        tuple(PARENT_QUALIFICATION_LABELS.keys()),
        default=14,
    ),
    FeatureSpec(
        "scholarship_holder",
        "Scholarship holder",
        "Beca",
        "Beca",
        "Contexto familiar",
        "binary",
        "numeric",
        "¿Tiene beca?",
        (0, 1),
        default=0,
    ),
    FeatureSpec(
        "debtor",
        "Debtor",
        "Deuda pendiente",
        "Deuda",
        "Contexto familiar",
        "binary",
        "numeric",
        "¿Tiene deudas pendientes con la institución?",
        (0, 1),
        default=0,
    ),
    FeatureSpec(
        "tuition_fees_up_to_date",
        "Tuition fees up to date",
        "Matrícula al día",
        "Matrícula al día",
        "Contexto familiar",
        "binary",
        "numeric",
        "¿La matrícula está al día?",
        (0, 1),
        default=1,
    ),
    FeatureSpec(
        "s1_credited",
        "S1 (credited)",
        "Unidades acreditadas (S1)",
        "Acreditadas S1",
        "Trayectoria académica",
        "integer",
        "numeric",
        "Unidades curriculares reconocidas o acreditadas en el primer semestre.",
        min_value=0,
        max_value=30,
        step=1,
        default=0,
    ),
    FeatureSpec(
        "s1_enrolled",
        "S1 (enrolled)",
        "Unidades matriculadas (S1)",
        "Matriculadas S1",
        "Trayectoria académica",
        "integer",
        "numeric",
        "Unidades curriculares matriculadas en el primer semestre.",
        min_value=0,
        max_value=30,
        step=1,
        default=6,
    ),
    FeatureSpec(
        "s1_evaluations",
        "S1 (evaluations)",
        "Evaluaciones (S1)",
        "Evaluaciones S1",
        "Trayectoria académica",
        "integer",
        "numeric",
        "Evaluaciones realizadas en el primer semestre.",
        min_value=0,
        max_value=60,
        step=1,
        default=6,
    ),
    FeatureSpec(
        "s1_approved",
        "S1 (approved)",
        "Unidades aprobadas (S1)",
        "Aprobadas S1",
        "Trayectoria académica",
        "integer",
        "numeric",
        "Unidades curriculares aprobadas en el primer semestre.",
        min_value=0,
        max_value=30,
        step=1,
        default=5,
    ),
    FeatureSpec(
        "s1_grade",
        "S1 (grade)",
        "Nota media (S1)",
        "Nota S1",
        "Trayectoria académica",
        "decimal",
        "numeric",
        "Nota media del primer semestre (escala 0–20).",
        min_value=0.0,
        max_value=20.0,
        step=0.1,
        default=12.0,
    ),
    FeatureSpec(
        "s1_without_evaluations",
        "S1 (without evaluations)",
        "Unidades sin evaluación (S1)",
        "Sin evaluación S1",
        "Trayectoria académica",
        "integer",
        "numeric",
        "Unidades matriculadas sin evaluación en el primer semestre.",
        min_value=0,
        max_value=30,
        step=1,
        default=0,
    ),
    FeatureSpec(
        "s2_credited",
        "S2 (credited)",
        "Unidades acreditadas (S2)",
        "Acreditadas S2",
        "Trayectoria académica",
        "integer",
        "numeric",
        "Unidades curriculares reconocidas o acreditadas en el segundo semestre.",
        min_value=0,
        max_value=30,
        step=1,
        default=0,
    ),
    FeatureSpec(
        "s2_without_evaluations",
        "S2 (without evaluations)",
        "Unidades sin evaluación (S2)",
        "Sin evaluación S2",
        "Trayectoria académica",
        "integer",
        "numeric",
        "Unidades matriculadas sin evaluación en el segundo semestre.",
        min_value=0,
        max_value=30,
        step=1,
        default=0,
    ),
)

assert len(FEATURES) == len(MODEL_FEATURES) == 28
assert tuple(f.model_name for f in FEATURES) == MODEL_FEATURES

FEATURE_BY_KEY: dict[str, FeatureSpec] = {f.key: f for f in FEATURES}
FEATURE_BY_MODEL: dict[str, FeatureSpec] = {f.model_name: f for f in FEATURES}
MODEL_NAME_TO_KEY: dict[str, str] = {f.model_name: f.key for f in FEATURES}
DB_COLUMNS: tuple[str, ...] = tuple(f.key for f in FEATURES)

FEATURE_GROUPS: tuple[str, ...] = (
    "Perfil personal",
    "Acceso y curso",
    "Contexto familiar",
    "Trayectoria académica",
)

GROUP_ICONS: dict[str, str] = {
    "Perfil personal": ":material/badge:",
    "Acceso y curso": ":material/school:",
    "Contexto familiar": ":material/family_restroom:",
    "Trayectoria académica": ":material/menu_book:",
}

GROUP_CAPTIONS: dict[str, str] = {
    "Perfil personal": "Quién es y cómo llega a la institución.",
    "Acceso y curso": "La puerta de entrada y el programa que cursa.",
    "Contexto familiar": "Recursos y condiciones que acompañan el estudio.",
    "Trayectoria académica": "Cómo fue el primer semestre y qué se espera del segundo.",
}

CATEGORICAL_OPTIONS: dict[str, dict[str, str]] = {
    "marital_status": {v: v for v in MARITAL_LABELS.values()},
    "application_mode": {v: APPLICATION_SHORT.get(v, v) for v in APPLICATION_LABELS.values()},
    "course": {v: COURSE_SHORT.get(v, v) for v in COURSE_LABELS.values()},
    "mother_occupation": {v: OCCUPATION_SHORT.get(v, v) for v in OCCUPATION_LABELS.values()},
    "father_occupation": {v: OCCUPATION_SHORT.get(v, v) for v in OCCUPATION_LABELS.values()},
}


def is_categorical(key: str) -> bool:
    return FEATURE_BY_KEY[key].model_role == "target_encoded"


def options_for(key: str, allowed: list[str] | None = None) -> list[str]:
    feature = FEATURE_BY_KEY[key]
    values = [str(value) for value in feature.options]
    if allowed is not None and is_categorical(key):
        allowed_set = set(allowed)
        kept = [value for value in values if value in allowed_set]
        if kept:
            values = kept
    return values


def label_for(key: str, value: object) -> str:
    feature = FEATURE_BY_KEY[key]
    if value is None:
        return "Sin dato"
    if feature.kind == "category":
        return str(value)
    if not isinstance(value, (int, float)):
        return str(value)
    number = int(round(float(value)))
    if feature.kind == "binary":
        return BINARY_LABELS[key].get(number, str(value))
    if key == "previous_qualification":
        return PREVIOUS_QUALIFICATION_LABELS.get(number, str(value))
    if key in {"mother_qualification", "father_qualification"}:
        return PARENT_QUALIFICATION_LABELS.get(number, str(value))
    if feature.kind == "integer":
        return f"{number}"
    if feature.kind == "decimal":
        return f"{float(value):.1f}"
    return str(value)


def short_value(key: str, value: object) -> str:
    if value is None:
        return "Sin dato"
    if key in {"course", "application_mode", "mother_occupation", "father_occupation"}:
        return CATEGORICAL_OPTIONS[key].get(str(value), str(value))
    return label_for(key, value)


def form_default(key: str) -> object:
    return FEATURE_BY_KEY[key].default