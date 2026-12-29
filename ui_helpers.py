import plotly.graph_objects as go
import plotly.express as px
from config import PRIMARY_COLOR, ACCENT_COLOR


def gauge(value, title, max_value=100, color=PRIMARY_COLOR):
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        title={"text": title, "font": {"size": 14}},
        gauge={
            "axis": {"range": [0, max_value]},
            "bar": {"color": color},
            "steps": [
                {"range": [0, max_value * 0.5], "color": "#f2f2f7"},
                {"range": [max_value * 0.5, max_value * 0.8], "color": "#e6e0fb"},
            ],
        },
    ))
    fig.update_layout(height=220, margin=dict(l=10, r=10, t=40, b=10))
    return fig


def radar(categories, values, title=""):
    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(r=values, theta=categories, fill="toself", line_color=PRIMARY_COLOR))
    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
        showlegend=False, title=title, height=350,
        margin=dict(l=20, r=20, t=40, b=20),
    )
    return fig


def bar_scores(labels, values, title="", color=ACCENT_COLOR):
    fig = px.bar(x=values, y=labels, orientation="h", color_discrete_sequence=[color])
    fig.update_layout(title=title, xaxis_title="Score (%)", yaxis_title="",
                       height=320, margin=dict(l=10, r=10, t=40, b=10))
    return fig


def line_trend(dates, values, title="", color=PRIMARY_COLOR):
    fig = px.line(x=dates, y=values, markers=True, color_discrete_sequence=[color])
    fig.update_layout(title=title, xaxis_title="Date", yaxis_title="Score",
                       height=320, margin=dict(l=10, r=10, t=40, b=10))
    return fig
