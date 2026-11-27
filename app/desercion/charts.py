"""ECharts specs used by the student result and the admin dashboard."""

from __future__ import annotations

from typing import Any, Literal

import pandas as pd

INK = "#102A3A"
COBALT = "#1D4E89"
PORCELAIN = "#F7F9F8"
MIST = "#E3E8E6"
SIGNAL = "#C4533D"
MOSS = "#3F6B57"
OCHRE = "#9A721F"
SLATE = "#5E7370"
CHART_COLORS = [COBALT, MOSS, SIGNAL, OCHRE, "#6E7FA1", "#8A9B96"]
RISK_RANGE = [MOSS, "#7F8C4A", OCHRE, "#C1662F", SIGNAL]
FONT = "Public Sans, sans-serif"

ChartMode = Literal["permutation", "gain"]


def _base(*, tooltip_trigger: str = "axis", legend: bool = False) -> dict[str, Any]:
    spec: dict[str, Any] = {
        "backgroundColor": "transparent",
        "textStyle": {"fontFamily": FONT, "color": INK},
        "animationDuration": 450,
        "tooltip": {
            "trigger": tooltip_trigger,
            "backgroundColor": INK,
            "borderWidth": 0,
            "textStyle": {"color": PORCELAIN, "fontFamily": FONT},
        },
        "grid": {"left": 8, "right": 18, "top": 28, "bottom": 8, "containLabel": True},
    }
    if legend:
        spec["legend"] = {
            "top": 0,
            "right": 0,
            "icon": "roundRect",
            "itemWidth": 10,
            "itemHeight": 10,
            "textStyle": {"color": SLATE, "fontFamily": FONT, "fontSize": 12},
        }
    return spec


def _axis(
    *,
    name: str | None = None,
    kind: str = "value",
    formatter: str | None = None,
    inverse: bool = False,
) -> dict[str, Any]:
    axis: dict[str, Any] = {
        "type": kind,
        "name": name,
        "inverse": inverse,
        "nameTextStyle": {"color": SLATE, "fontFamily": FONT, "fontSize": 12},
        "axisLine": {"lineStyle": {"color": "#C8D4D1"}},
        "axisTick": {"show": False},
        "axisLabel": {"color": SLATE, "fontFamily": FONT, "fontSize": 11},
        "splitLine": {"lineStyle": {"color": "#E7ECEA", "type": "dashed"}},
    }
    if formatter:
        axis["axisLabel"]["formatter"] = formatter
    return axis


def risk_color(prob: float) -> str:
    if prob >= 0.65:
        return SIGNAL
    if prob >= 0.5:
        return "#C1662F"
    if prob >= 0.35:
        return OCHRE
    return MOSS


def gauge_spec(
    prob: float,
    *,
    label: str = "Probabilidad de deserción",
    color: str | None = None,
) -> dict[str, Any]:
    value = round(float(prob) * 100, 1)
    accent = color or risk_color(float(prob))
    return {
        "backgroundColor": "transparent",
        "textStyle": {"fontFamily": FONT},
        "series": [
            {
                "type": "gauge",
                "startAngle": 210,
                "endAngle": -30,
                "min": 0,
                "max": 100,
                "radius": "96%",
                "center": ["50%", "58%"],
                "progress": {
                    "show": True,
                    "width": 14,
                    "roundCap": True,
                    "itemStyle": {"color": accent},
                },
                "axisLine": {
                    "lineStyle": {
                        "width": 14,
                        "color": [[0.35, MOSS], [0.65, OCHRE], [1, SIGNAL]],
                    }
                },
                "pointer": {"show": False},
                "anchor": {"show": False},
                "axisTick": {"show": False},
                "splitLine": {"show": False},
                "axisLabel": {"show": False},
                "title": {
                    "show": True,
                    "offsetCenter": [0, "72%"],
                    "fontSize": 13,
                    "fontFamily": FONT,
                    "color": SLATE,
                },
                "detail": {
                    "valueAnimation": True,
                    "offsetCenter": [0, "3%"],
                    "fontSize": 46,
                    "fontWeight": 600,
                    "fontFamily": "Newsreader, serif",
                    "color": INK,
                    "formatter": "{value}%",
                },
                "data": [{"value": value, "name": label}],
            }
        ],
    }


def confidence_gauge(prob: float) -> dict[str, Any]:
    value = round(max(float(prob), 1.0 - float(prob)) * 100, 1)
    return {
        "backgroundColor": "transparent",
        "textStyle": {"fontFamily": FONT},
        "series": [
            {
                "type": "gauge",
                "startAngle": 210,
                "endAngle": -30,
                "min": 50,
                "max": 100,
                "radius": "96%",
                "center": ["50%", "58%"],
                "progress": {
                    "show": True,
                    "width": 12,
                    "roundCap": True,
                    "itemStyle": {"color": COBALT},
                },
                "axisLine": {"lineStyle": {"width": 12, "color": [[1, MIST]]}},
                "pointer": {"show": False},
                "anchor": {"show": False},
                "axisTick": {"show": False},
                "splitLine": {"show": False},
                "axisLabel": {"show": False},
                "title": {
                    "show": True,
                    "offsetCenter": [0, "72%"],
                    "fontSize": 13,
                    "fontFamily": FONT,
                    "color": SLATE,
                },
                "detail": {
                    "valueAnimation": True,
                    "offsetCenter": [0, "3%"],
                    "fontSize": 38,
                    "fontWeight": 600,
                    "fontFamily": "Newsreader, serif",
                    "color": INK,
                    "formatter": "{value}%",
                },
                "data": [{"value": value, "name": "Confianza en la etiqueta"}],
            }
        ],
    }


def histogram_spec(distribution: pd.DataFrame) -> dict[str, Any]:
    spec = _base(tooltip_trigger="axis")
    spec["xAxis"] = _axis(kind="category")
    spec["yAxis"] = _axis(name="Estudiantes")
    spec["dataset"] = {"source": distribution}
    spec["series"] = [
        {
            "type": "bar",
            "name": "Estudiantes",
            "encode": {"x": "Tramo", "y": "Estudiantes"},
            "itemStyle": {"color": COBALT, "borderRadius": [3, 3, 0, 0]},
            "barMaxWidth": 46,
        }
    ]
    return spec


def course_risk_spec(summary: pd.DataFrame, *, show_actual: bool) -> dict[str, Any]:
    spec = _base(tooltip_trigger="axis", legend=show_actual)
    spec["xAxis"] = _axis(formatter="{value}%")
    spec["yAxis"] = _axis(kind="category")
    spec["dataset"] = {"source": summary}
    series = [
        {
            "type": "bar",
            "name": "Riesgo estimado",
            "encode": {"x": "Riesgo estimado", "y": "Curso"},
            "itemStyle": {"color": COBALT, "borderRadius": [0, 3, 3, 0]},
            "barMaxWidth": 16,
        }
    ]
    if show_actual:
        series.append(
            {
                "type": "bar",
                "name": "Tasa real",
                "encode": {"x": "Tasa real", "y": "Curso"},
                "itemStyle": {"color": OCHRE, "borderRadius": [0, 3, 3, 0]},
                "barMaxWidth": 16,
            }
        )
    spec["series"] = series
    return spec


def conditions_spec(summary: pd.DataFrame) -> dict[str, Any]:
    spec = _base(tooltip_trigger="axis", legend=True)
    spec["xAxis"] = _axis(kind="category")
    spec["yAxis"] = _axis(formatter="{value}%")
    spec["dataset"] = {"source": summary}
    spec["series"] = [
        {
            "type": "bar",
            "name": "No",
            "encode": {"x": "Condición", "y": "No"},
            "itemStyle": {"color": COBALT, "borderRadius": [3, 3, 0, 0]},
            "barMaxWidth": 34,
        },
        {
            "type": "bar",
            "name": "Sí",
            "encode": {"x": "Condición", "y": "Sí"},
            "itemStyle": {"color": OCHRE, "borderRadius": [3, 3, 0, 0]},
            "barMaxWidth": 34,
        },
    ]
    return spec


def trend_spec(
    summary: pd.DataFrame,
    *,
    x_name: str,
    show_actual: bool,
) -> dict[str, Any]:
    spec = _base(tooltip_trigger="axis", legend=show_actual)
    spec["xAxis"] = _axis(kind="category", name=x_name)
    spec["yAxis"] = _axis(formatter="{value}%")
    spec["dataset"] = {"source": summary}
    series = [
        {
            "type": "line",
            "name": "Riesgo estimado",
            "encode": {"x": "Tramo", "y": "Riesgo estimado"},
            "smooth": True,
            "symbolSize": 7,
            "lineStyle": {"width": 3, "color": COBALT},
            "itemStyle": {"color": COBALT},
            "areaStyle": {"color": "rgba(29,78,137,0.10)"},
        }
    ]
    if show_actual:
        series.append(
            {
                "type": "line",
                "name": "Tasa real",
                "encode": {"x": "Tramo", "y": "Tasa real"},
                "smooth": True,
                "symbolSize": 7,
                "lineStyle": {"width": 2, "color": OCHRE, "type": "dashed"},
                "itemStyle": {"color": OCHRE},
            }
        )
    spec["series"] = series
    return spec


def scatter_spec(points: pd.DataFrame) -> dict[str, Any]:
    spec = _base(tooltip_trigger="item")
    spec["xAxis"] = _axis(name="Unidades aprobadas en S1")
    spec["yAxis"] = _axis(name="Riesgo estimado", formatter="{value}%")
    spec["dataset"] = {"source": points}
    spec["visualMap"] = {
        "dimension": 1,
        "min": 0,
        "max": 100,
        "show": False,
        "inRange": {"color": RISK_RANGE},
    }
    spec["series"] = [
        {
            "type": "scatter",
            "name": "Estudiantes",
            "encode": {"x": "Aprobadas S1", "y": "Riesgo", "tooltip": ["Aprobadas S1", "Riesgo"]},
            "symbolSize": 6,
            "itemStyle": {"opacity": 0.45},
            "markLine": {
                "silent": True,
                "symbol": "none",
                "lineStyle": {"color": SIGNAL, "type": "dashed", "width": 1},
                "label": {
                    "formatter": "Umbral 50%",
                    "color": SIGNAL,
                    "fontSize": 10,
                    "position": "insideEndTop",
                },
                "data": [{"yAxis": 50}],
            },
        }
    ]
    spec["grid"] = {"left": 8, "right": 18, "top": 30, "bottom": 8, "containLabel": True}
    return spec


def actual_predicted_spec(matrix: pd.DataFrame) -> dict[str, Any]:
    spec = _base(tooltip_trigger="item")
    spec["xAxis"] = _axis(kind="category", name="Predicción")
    spec["yAxis"] = _axis(kind="category", name="Desenlace real")
    spec["dataset"] = {"source": matrix}
    spec["visualMap"] = {
        "min": 0,
        "max": int(matrix["Estudiantes"].max()),
        "show": False,
        "inRange": {"color": ["#EAF0EE", COBALT]},
    }
    spec["series"] = [
        {
            "type": "heatmap",
            "encode": {"x": "Predicción", "y": "Real", "value": "Estudiantes", "tooltip": ["Real", "Predicción", "Estudiantes"]},
            "label": {
                "show": True,
                "color": INK,
                "fontFamily": FONT,
                "fontSize": 14,
                "fontWeight": 600,
            },
            "itemStyle": {"borderColor": PORCELAIN, "borderWidth": 3, "borderRadius": 4},
        }
    ]
    spec["grid"] = {"left": 8, "right": 18, "top": 28, "bottom": 8, "containLabel": True}
    return spec


def contributions_spec(rows: list[dict[str, Any]]) -> dict[str, Any]:
    ordered = sorted(rows, key=lambda row: float(row["contribution"]))
    categories = [
        f"{row['label']}: {row['value']}" for row in ordered
    ]
    data = [
        {
            "value": round(float(row["contribution"]), 4),
            "itemStyle": {"color": SIGNAL if float(row["contribution"]) > 0 else MOSS},
            "label": {"position": "right" if float(row["contribution"]) >= 0 else "left"},
        }
        for row in ordered
    ]
    return {
        "backgroundColor": "transparent",
        "textStyle": {"fontFamily": FONT},
        "animationDuration": 450,
        "tooltip": {
            "trigger": "item",
            "backgroundColor": INK,
            "borderWidth": 0,
            "textStyle": {"color": PORCELAIN, "fontFamily": FONT},
            "formatter": "{b}<br/>{c}",
        },
        "grid": {"left": 8, "right": 28, "top": 12, "bottom": 8, "containLabel": True},
        "xAxis": _axis(name="Contribución al riesgo (log-odds)"),
        "yAxis": {
            "type": "category",
            "data": categories,
            "axisLine": {"show": False},
            "axisTick": {"show": False},
            "axisLabel": {"color": INK, "fontFamily": FONT, "fontSize": 12},
        },
        "series": [
            {
                "type": "bar",
                "data": data,
                "barMaxWidth": 16,
                "label": {
                    "show": True,
                    "position": "right",
                    "color": SLATE,
                    "fontFamily": FONT,
                    "fontSize": 11,
                    "formatter": "{c}",
                },
                "markLine": {
                    "silent": True,
                    "symbol": "none",
                    "lineStyle": {"color": "#AEBDB9", "width": 1},
                    "label": {"show": False},
                    "data": [{"xAxis": 0}],
                },
            }
        ],
    }


def roc_spec(report: dict[str, Any]) -> dict[str, Any]:
    roc = report["charts"]["roc"]
    data = pd.DataFrame({"Falsos positivos": roc["fpr"], "Verdaderos positivos": roc["tpr"]})
    spec = _base(legend=True)
    spec["xAxis"] = _axis(name="Tasa de falsos positivos", formatter="{value}")
    spec["yAxis"] = _axis(name="Tasa de verdaderos positivos", formatter="{value}")
    spec["dataset"] = {"source": data}
    spec["series"] = [
        {
            "type": "line",
            "name": "XGBoost",
            "encode": {"x": "Falsos positivos", "y": "Verdaderos positivos"},
            "showSymbol": False,
            "lineStyle": {"width": 3, "color": COBALT},
            "areaStyle": {"color": "rgba(29,78,137,0.08)"},
        },
        {
            "type": "line",
            "name": "Azar",
            "data": [[0, 0], [1, 1]],
            "showSymbol": False,
            "lineStyle": {"width": 1.5, "type": "dashed", "color": SLATE},
        },
    ]
    spec["xAxis"]["min"] = 0
    spec["xAxis"]["max"] = 1
    spec["yAxis"]["min"] = 0
    spec["yAxis"]["max"] = 1
    return spec


def pr_spec(report: dict[str, Any]) -> dict[str, Any]:
    pr = report["charts"]["pr"]
    data = pd.DataFrame({"Recall": pr["recall"], "Precisión": pr["precision"]})
    spec = _base(legend=True)
    spec["xAxis"] = _axis(name="Recall", formatter="{value}")
    spec["yAxis"] = _axis(name="Precisión", formatter="{value}")
    spec["dataset"] = {"source": data}
    spec["series"] = [
        {
            "type": "line",
            "name": "XGBoost",
            "encode": {"x": "Recall", "y": "Precisión"},
            "showSymbol": False,
            "lineStyle": {"width": 3, "color": SIGNAL},
            "areaStyle": {"color": "rgba(196,83,61,0.08)"},
        },
        {
            "type": "line",
            "name": "Prevalencia",
            "data": [[0, pr["baseline"]], [1, pr["baseline"]]],
            "showSymbol": False,
            "lineStyle": {"width": 1.5, "type": "dashed", "color": SLATE},
        },
    ]
    spec["xAxis"]["min"] = 0
    spec["xAxis"]["max"] = 1
    spec["yAxis"]["min"] = 0
    spec["yAxis"]["max"] = 1
    return spec


def confusion_spec(report: dict[str, Any]) -> dict[str, Any]:
    cm = report["charts"]["confusion_matrix"]
    labels = cm["labels"]
    rows = []
    for actual_i, actual in enumerate(labels):
        for pred_i, pred in enumerate(labels):
            rows.append(
                {
                    "Real": actual,
                    "Predicción": pred,
                    "Estudiantes": int(cm["matrix"][actual_i][pred_i]),
                }
            )
    data = pd.DataFrame(rows)
    spec = _base(tooltip_trigger="item")
    spec["xAxis"] = _axis(kind="category", name="Predicción")
    spec["yAxis"] = _axis(kind="category", name="Real", inverse=True)
    spec["dataset"] = {"source": data}
    spec["visualMap"] = {
        "min": 0,
        "max": int(data["Estudiantes"].max()),
        "show": False,
        "inRange": {"color": ["#EAF0EE", COBALT]},
    }
    spec["series"] = [
        {
            "type": "heatmap",
            "encode": {
                "x": "Predicción",
                "y": "Real",
                "value": "Estudiantes",
                "tooltip": ["Real", "Predicción", "Estudiantes"],
            },
            "label": {
                "show": True,
                "color": INK,
                "fontFamily": FONT,
                "fontSize": 16,
                "fontWeight": 600,
            },
            "itemStyle": {"borderColor": PORCELAIN, "borderWidth": 3, "borderRadius": 4},
        }
    ]
    return spec


def calibration_spec(report: dict[str, Any]) -> dict[str, Any]:
    cal = report["charts"]["calibration"]
    data = pd.DataFrame(
        {"Probabilidad media": cal["predicted"], "Frecuencia observada": cal["observed"]}
    )
    spec = _base(legend=True)
    spec["xAxis"] = _axis(name="Probabilidad media", formatter="{value}")
    spec["yAxis"] = _axis(name="Frecuencia observada", formatter="{value}")
    spec["dataset"] = {"source": data}
    spec["series"] = [
        {
            "type": "line",
            "name": "Calibración",
            "encode": {"x": "Probabilidad media", "y": "Frecuencia observada"},
            "symbolSize": 7,
            "lineStyle": {"width": 3, "color": MOSS},
            "itemStyle": {"color": MOSS},
        },
        {
            "type": "line",
            "name": "Perfecta",
            "data": [[0, 0], [1, 1]],
            "showSymbol": False,
            "lineStyle": {"width": 1.5, "type": "dashed", "color": SLATE},
        },
    ]
    spec["xAxis"]["min"] = 0
    spec["xAxis"]["max"] = 1
    spec["yAxis"]["min"] = 0
    spec["yAxis"]["max"] = 1
    return spec


def importance_spec(report: dict[str, Any], mode: ChartMode = "permutation") -> dict[str, Any]:
    if mode == "permutation":
        rows = report["charts"]["permutation_importance"][:12]
        values = [float(row["mean"]) for row in rows]
        labels = [row["key"] for row in rows]
        title = "Caída de AP al permutar"
        color = COBALT
    else:
        rows = report["charts"]["gain_importance"][:12]
        raw = [float(row["value"]) for row in rows]
        total = sum(raw) or 1.0
        values = [100 * v / total for v in raw]
        labels = [row["key"] for row in rows]
        title = "Contribución a la ganancia"
        color = OCHRE

    from .schema import FEATURE_BY_KEY

    display = [FEATURE_BY_KEY[key].short_label if key in FEATURE_BY_KEY else key for key in labels]
    frame = pd.DataFrame(
        {"Variable": display, "Valor": values}
    ).sort_values("Valor", ascending=True)
    spec = _base(tooltip_trigger="axis")
    spec["xAxis"] = _axis(name=title)
    spec["yAxis"] = {
        "type": "category",
        "data": frame["Variable"].tolist(),
        "axisLine": {"show": False},
        "axisTick": {"show": False},
        "axisLabel": {"color": INK, "fontFamily": FONT, "fontSize": 12},
    }
    spec["dataset"] = {"source": frame}
    spec["series"] = [
        {
            "type": "bar",
            "name": title,
            "encode": {"x": "Valor", "y": "Variable"},
            "itemStyle": {"color": color, "borderRadius": [0, 3, 3, 0]},
            "barMaxWidth": 16,
        }
    ]
    return spec