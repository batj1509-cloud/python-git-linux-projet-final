from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
from dash import Dash, Input, Output, dcc, html

TICKERS = {
    "^GSPC": "S&P 500 (Benchmark)",
    "JPM": "JPMorgan Chase",
    "GS": "Goldman Sachs",
}
COLORS = {
    "^GSPC": "#1f2937",
    "JPM": "#2563eb",
    "GS": "#d97706",
}
PERIOD_DAYS = {"3M": 63, "6M": 126, "1A": 252}


def build_sample_data() -> pd.DataFrame:
    """Genere un jeu de demonstration hors ligne (non LIVE)."""
    dates = pd.bdate_range(end="2026-12-30", periods=252)
    n = len(dates)
    idx = pd.Series(range(n), index=dates, dtype=float)
    return pd.DataFrame(
        {
            "^GSPC": 5800.0 * (1.0 + 0.00045 * idx + 0.015 * ((idx % 21) - 10) / 10),
            "JPM": 230.0 * (1.0 + 0.00072 * idx + 0.028 * ((idx % 17) - 8) / 8),
            "GS": 540.0 * (1.0 + 0.00060 * idx + 0.035 * ((idx % 19) - 9) / 9),
        },
        index=dates,
    )


def compute_view(df: pd.DataFrame, period: str, metric: str) -> pd.DataFrame:
    """Calcule la serie a afficher a partir des clotures alignees."""
    if df.empty:
        return df

    required = list(TICKERS.keys())
    if not all(col in df.columns for col in required):
        return pd.DataFrame()

    subset = df[required].dropna().tail(PERIOD_DAYS.get(period, 252))
    if len(subset) < 2:
        return pd.DataFrame()

    base100 = subset / subset.iloc[0] * 100.0
    if metric == "base100":
        return base100
    if metric == "cum_return":
        return base100 - 100.0
    if metric == "spread":
        return pd.DataFrame(
            {
                "JPM": base100["JPM"] - base100["^GSPC"],
                "GS": base100["GS"] - base100["^GSPC"],
            },
            index=base100.index,
        )
    return base100


def build_figure(df: pd.DataFrame, period: str, metric: str) -> go.Figure:
    """Construit le graphique Plotly ou une figure d'alerte si donnees absentes."""
    view = compute_view(df, period, metric)
    fig = go.Figure()

    if view.empty:
        fig.add_annotation(
            text="Donnees indisponibles ou incompletes pour la periode selectionnee.",
            xref="paper",
            yref="paper",
            x=0.5,
            y=0.5,
            showarrow=False,
            font={"size": 15, "color": "#b91c1c"},
        )
        fig.update_layout(
            template="plotly_white",
            xaxis={"visible": False},
            yaxis={"visible": False},
            height=420,
        )
        return fig

    y_labels = {
        "base100": "Indice (Base 100)",
        "cum_return": "Rendement cumule (%)",
        "spread": "Ecart vs S&P 500 (pts de %)",
    }

    for col in view.columns:
        fig.add_trace(
            go.Scatter(
                x=view.index,
                y=view[col],
                mode="lines",
                name=f"{col} ? {TICKERS[col]}",
                line={"color": COLORS[col], "width": 2.4},
                hovertemplate="%{x|%Y-%m-%d} : %{y:.2f}<extra>%{fullData.name}</extra>",
            )
        )

    fig.update_layout(
        template="plotly_white",
        hovermode="x unified",
        margin={"l": 45, "r": 25, "t": 35, "b": 40},
        yaxis_title=y_labels.get(metric, "Valeur"),
        xaxis_title="Date (frequence 1d)",
        legend={"orientation": "h", "yanchor": "bottom", "y": 1.02, "x": 0},
        height=440,
    )
    return fig


def build_kpis(df: pd.DataFrame, period: str) -> list[html.Div]:
    """Construit les cartes KPI pour les trois actifs."""
    view = compute_view(df, period, "cum_return")
    if view.empty:
        return [
            html.Div(
                "Donnees incompletes ou indisponibles : impossible de calculer les KPI.",
                style={
                    "padding": "12px 16px",
                    "backgroundColor": "#fee2e2",
                    "color": "#991b1b",
                    "borderRadius": "8px",
                    "fontWeight": "600",
                },
            )
        ]

    last = view.iloc[-1]
    bench = float(last["^GSPC"])
    items = [
        ("S&P 500 (^GSPC)", f"{bench:+.2f} %", "Reference benchmark"),
        ("JPMorgan (JPM)", f"{float(last['JPM']):+.2f} %", f"Spread : {last['JPM'] - bench:+.2f} pts"),
        ("Goldman Sachs (GS)", f"{float(last['GS']):+.2f} %", f"Spread : {last['GS'] - bench:+.2f} pts"),
    ]

    return [
        html.Div(
            [
                html.Div(title, style={"fontSize": "13px", "color": "#4b5563"}),
                html.Div(val, style={"fontSize": "24px", "fontWeight": "700", "margin": "4px 0"}),
                html.Div(sub, style={"fontSize": "12px", "color": "#6b7280"}),
            ],
            style={
                "flex": "1",
                "minWidth": "200px",
                "padding": "14px 18px",
                "backgroundColor": "#f9fafb",
                "border": "1px solid #e5e7eb",
                "borderRadius": "10px",
            },
        )
        for title, val, sub in items
    ]


def create_app(data: pd.DataFrame | None = None, is_live: bool = False) -> Dash:
    """Instancie l'application Dash MarketPulse."""
    dataset = build_sample_data() if data is None else data.copy()
    source_label = "Donnees LIVE (Yahoo Finance)" if is_live else "Echantillon hors ligne (Fixture)"
    source_bg = "#dcfce7" if is_live else "#fef3c7"
    source_fg = "#166534" if is_live else "#92400e"

    app = Dash(__name__)
    app.title = "MarketPulse ? JPM & GS vs S&P 500"

    app.layout = html.Div(
        [
            html.Div(
                [
                    html.Div(
                        [
                            html.H1("MarketPulse", style={"margin": "0", "fontSize": "28px"}),
                            html.P(
                                "Comparaison JPMorgan (JPM) & Goldman Sachs (GS) "
                                "vs S&P 500 (^GSPC) | Frequence 1d",
                                style={"margin": "4px 0 0", "color": "#4b5563"},
                            ),
                        ]
                    ),
                    html.Span(
                        source_label,
                        style={
                            "padding": "6px 12px",
                            "backgroundColor": source_bg,
                            "color": source_fg,
                            "borderRadius": "999px",
                            "fontSize": "13px",
                            "fontWeight": "600",
                            "alignSelf": "center",
                        },
                    ),
                ],
                style={
                    "display": "flex",
                    "justifyContent": "space-between",
                    "flexWrap": "wrap",
                    "gap": "12px",
                    "marginBottom": "20px",
                },
            ),
            html.Div(
                [
                    html.Div(
                        [
                            html.Label("Metrique", style={"fontWeight": "600", "fontSize": "13px"}),
                            dcc.Dropdown(
                                id="metric-selector",
                                options=[
                                    {"label": "Base 100", "value": "base100"},
                                    {"label": "Rendement cumule (%)", "value": "cum_return"},
                                    {"label": "Ecart vs S&P 500 (pts)", "value": "spread"},
                                ],
                                value="base100",
                                clearable=False,
                            ),
                        ],
                        style={"minWidth": "240px"},
                    ),
                    html.Div(
                        [
                            html.Label("Periode", style={"fontWeight": "600", "fontSize": "13px"}),
                            dcc.RadioItems(
                                id="period-selector",
                                options=[
                                    {"label": "3M", "value": "3M"},
                                    {"label": "6M", "value": "6M"},
                                    {"label": "1A", "value": "1A"},
                                ],
                                value="1A",
                                inline=True,
                                style={"marginTop": "8px", "display": "flex", "gap": "14px"},
                            ),
                        ]
                    ),
                ],
                style={
                    "display": "flex",
                    "flexWrap": "wrap",
                    "gap": "24px",
                    "alignItems": "center",
                    "marginBottom": "18px",
                },
            ),
            html.Div(
                id="kpi-container",
                style={"display": "flex", "flexWrap": "wrap", "gap": "12px", "marginBottom": "18px"},
            ),
            dcc.Graph(id="comparison-chart"),
        ],
        style={
            "maxWidth": "1080px",
            "margin": "0 auto",
            "padding": "24px",
            "fontFamily": "system-ui, -apple-system, sans-serif",
        },
    )

    @app.callback(
        Output("comparison-chart", "figure"),
        Output("kpi-container", "children"),
        Input("period-selector", "value"),
        Input("metric-selector", "value"),
    )
    def update_dashboard(period: str, metric: str):
        return build_figure(dataset, period, metric), build_kpis(dataset, period)

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
