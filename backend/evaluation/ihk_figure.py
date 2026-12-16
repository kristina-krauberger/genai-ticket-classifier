"""Druckfertige Abbildung fuer die IHK-Projektarbeit.

Zwei getrennte Diagramme in einer Abbildung:

A  Prompt-Optimierung: Accuracy und Macro-F1 der Versionen V1-V3
   auf dem Validierungsdatensatz (180 Tickets).
B  Endabnahme: Accuracy und Macro-F1 je Modell auf dem unabhaengigen
   Testdatensatz (1.800 Tickets), nur Prompt V3.

Alle Werte stammen aus den vorhandenen Ergebnis-CSVs unter
results/evaluation/. Es wird nichts geschaetzt und nichts fest
eingetragen. Fehlt eine Datei, bleibt die Gruppe einfach leer.

Dieses Modul liest nur. Es veraendert keine Dateien und keine
bestehende Auswertung.
"""
import altair as alt
import pandas as pd
import streamlit as st

from backend.evaluation.evaluate import (
    accuracy,
    macro_f1,
    results_path,
)

# Reihenfolge der Modelle ist fest, damit eine Farbe immer zum
# gleichen Modell gehoert - auch wenn ein Ergebnis fehlt.
ENGINES = ("gemini", "openai", "local")
VERSIONS = ("V1", "V2", "V3")

# Der Evaluationsschluessel je Modell. OpenAI und das lokale Modell
# tragen seit dem Mehrmodell-Umbau ihren Modellnamen im Schluessel.
ENGINE_KEYS = {
    "gemini": "gemini",
    "openai": "openai-gpt41",
    "local": "local-qwen3",
}

# Blau/Orange/Grau bleibt auch bei Rot-Gruen-Schwaeche und im
# Schwarz-Weiss-Druck unterscheidbar. Blau und Orange sind dieselben
# Farben wie im uebrigen Dashboard.
COLOR_BLUE = "#2a78d6"
COLOR_ORANGE = "#eb6834"
COLOR_GREY = "#5b6670"
MODEL_COLORS = (COLOR_BLUE, COLOR_ORANGE, COLOR_GREY)

# Kompaktes Querformat fuer DIN A4: beide Diagramme nebeneinander
# ergeben zusammen rund 16:7. Schriftgroessen sind so gewaehlt, dass
# die Abbildung bei 16 cm Einfuegebreite lesbar bleibt.
LABEL_FONT_SIZE = 12
TITLE_FONT_SIZE = 16
SUBTITLE_FONT_SIZE = 13
AXIS_FONT_SIZE = 14
LEGEND_FONT_SIZE = 13
CHART_WIDTH = 470
CHART_HEIGHT = 300

# Beide Kennzahlen laufen in der Modellfarbe: Accuracy durchgezogen,
# Macro-F1 gestrichelt. Das bleibt auch im Graustufendruck lesbar.
METRICS = ("Accuracy", "Macro-F1")

# Untergrenze der Achse in Diagramm A. Der Verlauf waere auf einer
# Achse von 0 bis 1 nicht mehr ablesbar, weil alle Werte eng
# beieinander liegen. Diagramm B behaelt die volle Skala 0-1.
VALIDATION_AXIS_FLOOR = 0.75


def short_model_name(model_version):
    """Kurzer Modellname aus der Spalte model_version der CSV.

    Beispiel: "openai:gpt-4.1:batch-v1" -> "gpt-4.1" und
    "local:mlx-community/Qwen3-4B-Instruct-2507-4bit:batch-v1"
    -> "Qwen3-4B".
    """
    parts = str(model_version).split(":")
    name = parts[1] if len(parts) > 2 else str(model_version)
    name = name.split("/")[-1]
    return name.split("-Instruct")[0]


def display_model_name(full_name):
    """Kurzer Name fuer Achse und Legende.

    Beispiel: "gemini-3.5-flash-lite" -> "Gemini", "gpt-4.1" ->
    "GPT-4.1", "Qwen3-4B" bleibt. Die vollstaendige Modell-ID steht
    weiter im Tooltip, damit nachvollziehbar bleibt, was gemessen
    wurde.
    """
    lowered = full_name.lower()
    if lowered.startswith("gemini"):
        return "Gemini"
    if lowered.startswith("gpt"):
        return full_name.upper()
    return full_name.split("-Instruct")[0]


def read_run(engine, version, mode):
    """Eine Ergebnisdatei einlesen; None, wenn sie nicht existiert."""
    key = ENGINE_KEYS.get(engine, engine)
    path = results_path(f"{key}-{version.lower()}", mode, batch=True)
    if not path.is_file():
        return None
    frame = pd.read_csv(path)
    results = [
        {
            "expected": row["expected"],
            "predicted": row["predicted"],
            "correct": row["expected"] == row["predicted"],
        }
        for row in frame.to_dict(orient="records")
    ]
    if not results:
        return None
    full_name = short_model_name(frame["model_version"].iloc[0])
    return {
        "model": display_model_name(full_name),
        "model_id": full_name,
        "tickets": len(results),
        "accuracy": accuracy(results),
        "macro_f1": macro_f1(results),
    }


@st.cache_data(show_spinner=False)
def figure_data():
    """Messwerte fuer beide Diagramme aus den CSVs sammeln."""
    validation, final = [], []
    for engine in ENGINES:
        for version in VERSIONS:
            run = read_run(engine, version, "validation")
            if run:
                validation.extend([
                    {"Modell": run["model"], "Modell-ID": run["model_id"],
                     "Prompt-Version": version,
                     "Kennzahl": "Accuracy", "Wert": run["accuracy"],
                     "Serie": f"{run['model']} · Accuracy",
                     "Tickets": run["tickets"]},
                    {"Modell": run["model"], "Modell-ID": run["model_id"],
                     "Prompt-Version": version,
                     "Kennzahl": "Macro-F1", "Wert": run["macro_f1"],
                     "Serie": f"{run['model']} · Macro-F1",
                     "Tickets": run["tickets"]},
                ])
        run = read_run(engine, "V3", "final")
        if run:
            final.extend([
                {"Modell": run["model"], "Modell-ID": run["model_id"],
                 "Kennzahl": "Accuracy", "Wert": run["accuracy"],
                 "Tickets": run["tickets"]},
                {"Modell": run["model"], "Modell-ID": run["model_id"],
                 "Kennzahl": "Macro-F1", "Wert": run["macro_f1"],
                 "Tickets": run["tickets"]},
            ])
    return pd.DataFrame(validation), pd.DataFrame(final)


def value_labels(base, x_field, offset_field):
    """Gerundete Werte ueber den Balken."""
    return base.mark_text(
        dy=-5, fontSize=LABEL_FONT_SIZE, color="#333333",
    ).encode(
        x=alt.X(x_field, title=None),
        xOffset=alt.XOffset(offset_field),
        y=alt.Y("Wert:Q"),
        text=alt.Text("Wert:Q", format=".3f"),
    )


def validation_chart(frame, model_order):
    """Diagramm A: Verlauf von Accuracy und Macro-F1 ueber V1-V3.

    Linien zeigen die Entwicklung je Modell. Farbe = Modell,
    Linienart = Kennzahl: Accuracy durchgezogen, Macro-F1 gestrichelt.
    Der Wertebereich ist ein Ausschnitt, weil alle Messwerte ueber
    0,80 liegen; der Ausschnitt steht in der Achsenbeschriftung.
    """
    lowest = float(frame["Wert"].min())
    bottom = min(VALIDATION_AXIS_FLOOR, round(lowest - 0.05, 2))
    position = {
        "x": alt.X("Prompt-Version:N", title="Prompt-Version",
                   scale=alt.Scale(padding=0.3),
                   axis=alt.Axis(labelAngle=0,
                                 labelFontSize=AXIS_FONT_SIZE)),
        "y": alt.Y("Wert:Q", title="Accuracy / Macro-F1",
                   scale=alt.Scale(domain=[bottom, 1.0], nice=False),
                   axis=alt.Axis(format=".2f",
                                 labelFontSize=AXIS_FONT_SIZE)),
    }
    color = alt.Color(
        "Modell:N", sort=model_order,
        scale=alt.Scale(domain=model_order,
                        range=list(MODEL_COLORS[:len(model_order)])),
        legend=alt.Legend(title="Modell", orient="bottom",
                          direction="horizontal", labelLimit=0),
    )
    # Die Legende benennt die Linienart mit, sonst muss man raten,
    # welche Kennzahl durchgezogen und welche gestrichelt ist.
    dash = alt.StrokeDash(
        "Kennzahl:N", sort=list(METRICS),
        scale=alt.Scale(domain=list(METRICS), range=[[1, 0], [6, 4]]),
        legend=alt.Legend(
            title="Kennzahl", orient="bottom", direction="horizontal",
            labelExpr=("datum.label == 'Accuracy'"
                       " ? 'Accuracy (durchgezogen)'"
                       " : 'Macro-F1 (gestrichelt)'"),
            labelLimit=0, symbolStrokeColor="#333333",
            symbolStrokeWidth=2, symbolSize=170, symbolType="stroke",
        ),
    )
    detail = alt.Detail("Serie:N")
    tooltip = ["Modell", "Modell-ID", "Prompt-Version", "Kennzahl",
               alt.Tooltip("Wert:Q", format=".4f", title="Wert"),
               "Tickets"]
    base = alt.Chart(frame)
    lines = base.mark_line(strokeWidth=1.8).encode(
        **position, color=color, strokeDash=dash, detail=detail,
    )
    points = base.mark_point(
        size=38, filled=True, opacity=1,
    ).encode(**position, color=color, detail=detail, tooltip=tooltip)
    return (lines + points).properties(
        width=CHART_WIDTH, height=CHART_HEIGHT,
        title=alt.Title(
            "A · Prompt-Optimierung (Validierung, 180 Tickets)",
            subtitle="Accuracy und Macro-F1 je Prompt-Version",
            fontSize=TITLE_FONT_SIZE, anchor="start",
            subtitleFontSize=SUBTITLE_FONT_SIZE, subtitleColor="#666666",
            offset=6,
        ),
    )


def final_chart(frame, model_order, target_accuracy, target_macro_f1):
    """Diagramm B: Endabnahme mit Zielwerten als gestrichelte Linien."""
    base = alt.Chart(frame)
    bars = base.mark_bar(size=26, cornerRadiusEnd=2).encode(
        x=alt.X("Modell:N", title="Modell", sort=model_order,
                axis=alt.Axis(labelAngle=0,
                              labelFontSize=AXIS_FONT_SIZE,
                              labelLimit=0)),
        xOffset=alt.XOffset("Kennzahl:N", sort=["Accuracy", "Macro-F1"]),
        y=alt.Y("Wert:Q", title="Accuracy / Macro-F1",
                scale=alt.Scale(domain=[0, 1]),
                axis=alt.Axis(format=".2f", values=[0, .25, .5, .75, 1],
                              labelFontSize=AXIS_FONT_SIZE)),
        color=alt.Color(
            "Kennzahl:N", sort=["Accuracy", "Macro-F1"],
            scale=alt.Scale(domain=["Accuracy", "Macro-F1"],
                            range=[COLOR_BLUE, COLOR_ORANGE]),
            legend=alt.Legend(title="Kennzahl", orient="bottom",
                              direction="horizontal"),
        ),
        tooltip=["Modell", "Modell-ID", "Kennzahl",
                 alt.Tooltip("Wert:Q", format=".4f"), "Tickets"],
    )
    labels = value_labels(base, "Modell:N", "Kennzahl:N").encode(
        x=alt.X("Modell:N", title=None, sort=model_order),
        xOffset=alt.XOffset("Kennzahl:N", sort=["Accuracy", "Macro-F1"]),
    )
    targets = pd.DataFrame([
        {"Ziel": "Ziel Acc. "
                 + f"{target_accuracy:.2f}".replace(".", ","),
         "Wert": target_accuracy},
        {"Ziel": "Ziel F1 "
                 + f"{target_macro_f1:.2f}".replace(".", ","),
         "Wert": target_macro_f1},
    ])
    rules = alt.Chart(targets).mark_rule(
        strokeDash=[6, 4], strokeWidth=1.5, color="#8a8a8a",
    ).encode(y=alt.Y("Wert:Q"), tooltip=["Ziel"])
    # Die Beschriftung steht rechts neben der Zeichenflaeche, damit
    # sie keinen Balken ueberdeckt.
    rule_text = alt.Chart(targets).mark_text(
        align="left", dx=6, fontSize=LEGEND_FONT_SIZE,
        color="#5a5a5a",
        baseline="middle",
    ).encode(y=alt.Y("Wert:Q"), text=alt.Text("Ziel:N"),
             x=alt.value(CHART_WIDTH))
    return (bars + labels + rules + rule_text).properties(
        width=CHART_WIDTH, height=CHART_HEIGHT,
        title=alt.Title(
            "B · Endabnahme (1.800 Tickets, Prompt V3)",
            subtitle="Accuracy und Macro-F1 je Modell, mit Zielwerten",
            fontSize=TITLE_FONT_SIZE, anchor="start",
            subtitleFontSize=SUBTITLE_FONT_SIZE, subtitleColor="#666666",
            offset=6,
        ),
    )


def build_figure(validation, final, target_accuracy, target_macro_f1):
    """Beide Diagramme untereinander als eine Abbildung."""
    order = [name for name in
             dict.fromkeys(list(validation["Modell"]) + list(final["Modell"]))]
    charts = []
    if not validation.empty:
        charts.append(validation_chart(validation, order))
    if not final.empty:
        charts.append(final_chart(final, order, target_accuracy,
                                  target_macro_f1))
    # Ohne resolve_legend zieht Vega-Lite eine Legende, die nur in
    # einem Diagramm vorkommt, nach ganz unten unter die gesamte
    # Abbildung. Beide Legenden sollen aber direkt unter ihrem
    # eigenen Diagramm stehen.
    figure = alt.hconcat(*charts, spacing=34).resolve_scale(
        color="independent",
    ).resolve_legend(color="independent", strokeDash="independent")
    return figure.configure_view(stroke=None).configure_axis(
        grid=True, gridColor="#ebebeb", domainColor="#cccccc",
        tickColor="#cccccc", labelColor="#444444", titleColor="#444444",
        titleFontSize=AXIS_FONT_SIZE, titlePadding=2,
        labelPadding=1,
    ).configure_legend(
        labelFontSize=LEGEND_FONT_SIZE, titleFontSize=LEGEND_FONT_SIZE,
        symbolSize=130, offset=4, padding=0, rowPadding=1,
        labelColor="#333333", titleColor="#333333",
    ).configure_title(color="#222222")


def render_ihk_figure(target_accuracy, target_macro_f1):
    """Abschnitt im Dashboard: Abbildung plus Zahlentabelle."""
    st.divider()
    st.markdown("#### Prompt-Optimierung und Ergebnisse der Endabnahme")
    validation, final = figure_data()
    if validation.empty and final.empty:
        st.info("Noch keine Ergebnisdateien für diese Abbildung vorhanden.")
        return
    st.altair_chart(
        build_figure(validation, final, target_accuracy, target_macro_f1),
        use_container_width=False,
    )
    st.caption(
        "Validierung (180 Tickets) und Endabnahme (1.800 Tickets) sind "
        "getrennte Datensätze. Export über das Menü oben rechts am "
        "Diagramm: „Save as SVG“ für den Druck, „Save as PNG“ für "
        "Vorschauen."
    )
    with st.expander("Zahlen zur Abbildung"):
        if not validation.empty:
            st.markdown("**A · Validierung**")
            st.dataframe(
                validation.pivot(index=["Modell", "Kennzahl"],
                                 columns="Prompt-Version",
                                 values="Wert").round(4),
                width="stretch",
            )
        if not final.empty:
            st.markdown("**B · Endabnahme**")
            st.dataframe(
                final.pivot(index="Modell", columns="Kennzahl",
                            values="Wert").round(4),
                width="stretch",
            )
