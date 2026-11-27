# Observatorio de permanencia: predicción de deserción estudiantil

Sistema de análisis y alerta temprana de deserción en educación superior basado en aprendizaje automático. Un estudiante responde una encuesta de 28 variables académicas y socioeconómicas y el modelo devuelve la probabilidad de que abandone sus estudios. Un panel administrativo permite analizar el riesgo de los registros históricos y de las encuestas nuevas.

Proyecto del curso de Aprendizaje Automático, Universidad Autónoma de Occidente (UAO).

## Integrantes

- David Santiago Roa Mayor
- Maira Alejandra Balanta Peña
- Jimmy Lopez Yule
- Marco Antonio Aragon Vivas
- Esteban Cobo Gómez

## Problema

La deserción interrumpe la formación antes de completar el programa. Detectar a tiempo a los estudiantes con mayor riesgo permite dirigir apoyo de forma oportuna. Se plantea como una **clasificación binaria supervisada**: 1 = abandono (Dropout), 0 = permanencia (Graduate y Enrolled agrupados).

## Datos

- Dataset: *Predict Students' Dropout and Academic Success* (UCI #697), 4.424 estudiantes y 36 variables predictoras. Licencia CC BY 4.0.
- Fuente: https://archive.ics.uci.edu/dataset/697/predict
- Cita: Realinho, V., Vieira Martins, M., Machado, J., & Baptista, L. (2021). DOI 10.24432/C5MC89.
- Cohorte de modelado: 4.065 estudiantes (de 4.424 se excluyen 180 fuera de alcance y 179 con datos faltantes), con 30,4 % de abandono. Partición estratificada 80/20: 3.252 para entrenamiento y 813 para prueba.

## Modelo

Modelo final: **XGBoost** con 28 variables, target encoding para las 5 categóricas nominales y `scale_pos_weight` = 2,29 para el desbalance. Umbral de decisión: 0,5.

Se compararon con los mismos 5 folds estratificados y búsqueda aleatoria de hiperparámetros por Average Precision: HistGradientBoosting, LightGBM, CatBoost, RandomForest, XGBoost y AdaBoost, con regresión logística como línea base. Cada uno incluye análisis de complejidad teórico y empírico. El detalle está en `Notebooks/FE_ModelTraining.ipynb`.

### Resultados de XGBoost

| Métrica | Test (IC 95 % bootstrap) | CV 5 folds (IC 95 %) |
|---|---|---|
| AUC | 0,918 [0,894, 0,938] | 0,893 [0,883, 0,903] |
| Average Precision | 0,876 [0,842, 0,906] | 0,838 [0,824, 0,853] |
| Recall | 0,826 | 0,756 |
| Precision | 0,788 | 0,740 |
| F1 | 0,806 [0,769, 0,843] | 0,748 |
| Balanced accuracy | 0,864 | 0,820 |

Las variables más importantes por permutación son las unidades aprobadas en el primer semestre, tener la matrícula al día, las unidades inscritas en el primer semestre y la edad al ingresar.

## Aplicación

Hecha con Streamlit. Tiene dos páginas:

- **Encuesta** (`/`): formulario de 28 variables. Devuelve la probabilidad de deserción, la clasificación y la contribución de cada variable a esa predicción, y guarda la respuesta de forma anónima.
- **Administración** (`/admin`, con usuario y contraseña): panel de riesgo, explorador de registros históricos y encuestas, y ficha técnica del modelo.

Los datos se guardan en SQLite (`app.db`). En Docker, el archivo vive en el volumen `observatorio_data`, así que las encuestas sobreviven a reinicios.

## Estructura del repositorio

```
.
├── app/
│   ├── streamlit_app.py        # entrada y navegación
│   ├── app_pages/              # encuesta.py, admin.py
│   ├── desercion/              # config, pipeline, schema, database, analytics, charts, ui
│   ├── artifacts/              # modelo_xgboost.joblib, target_encoder.joblib, model_report.json
│   ├── data/data.csv           # dataset histórico
│   ├── scripts/build_artifacts.py
│   ├── tests/                  # pruebas de app, base de datos y pipeline
│   ├── Dockerfile
│   ├── docker-compose.yml
│   ├── pyproject.toml
│   └── uv.lock
├── Notebooks/
│   ├── EDA.ipynb               # análisis exploratorio
│   └── FE_ModelTraining.ipynb  # ingeniería de características, modelos y complejidad
└── Data/data.csv
```

## Ejecución con Docker

Requiere Docker y Docker Compose.

```bash
git clone <url-del-repositorio>
cd Student_Dropout_ML-master/app
docker compose up --build
```

La app queda en http://localhost:8501 y el panel en http://localhost:8501/admin.

Variables opcionales (pueden ir en un archivo `.env` junto al `docker-compose.yml`):

| Variable | Valor por defecto | Descripción |
|---|---|---|
| `PORT` | `8501` | Puerto local expuesto |
| `DESERCION_ADMIN_USER` | `admin` | Usuario del panel |
| `DESERCION_ADMIN_PASSWORD` | `admin` | Contraseña del panel |

**Importante:** cambia usuario y contraseña antes de publicar la app en cualquier servidor.

## Ejecución local sin Docker

Requiere Python 3.13 y [uv](https://docs.astral.sh/uv/).

```bash
cd app
uv sync
uv run streamlit run streamlit_app.py
```

## Pruebas

```bash
cd app
uv sync --group dev
uv run pytest
```

## Regenerar los artefactos

El script reconstruye el codificador y el informe de evaluación a partir de los datos y del modelo, y verifica que las métricas coincidan con las del notebook:

```bash
cd app
uv run python scripts/build_artifacts.py
```

## Versiones

El modelo se guardó con joblib, así que depende de las versiones con las que se entrenó: Python 3.13, scikit-learn 1.9.1, XGBoost 3.4.1, pandas 3.1.1 y numpy 2.5.5. `uv.lock` las fija. Si instalas otras versiones, el modelo puede no cargar o dar predicciones distintas.

## Licencia

[Definir]
