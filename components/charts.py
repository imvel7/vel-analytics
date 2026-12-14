import plotly.graph_objects as go
import streamlit as st


def bar(labels, values, title: str):
    if not labels:
        st.info("Grafik için veri bekleniyor.")
        return
    fig = go.Figure(go.Bar(x=labels, y=values, marker_color="#E10600"))
    fig.update_layout(title=title, height=280, template="plotly_dark",
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      margin=dict(l=10, r=10, t=40, b=10))
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    st.plotly_chart(fig, config={"displayModeBar": False})


def form_chart(rows: list, team: str, count: int = 10):
    """Son maçlar için gol farkı. rows: bitmiş maçlar, eskiden yeniye."""
    last = [r for r in rows if team in (r["home"], r["away"])][-count:]
    if not last:
        st.caption("Form grafiği için veri yok.")
        return
    diff = [(r["ft_home"] - r["ft_away"]) * (1 if r["home"] == team else -1) for r in last]
    fig = go.Figure(go.Bar(x=list(range(1, len(diff) + 1)), y=diff,
                           marker_color=["#2EB67D" if d > 0 else "#E5303C" if d < 0 else "#8B8B94" for d in diff]))
    fig.update_layout(title=dict(text=f"{team}: son {len(diff)} maç, gol farkı", font=dict(size=12)), height=150,
                      template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      margin=dict(l=8, r=8, t=32, b=8), xaxis=dict(visible=False, fixedrange=True), yaxis=dict(fixedrange=True))
    st.plotly_chart(fig, config={"displayModeBar": False})


def player_chart(hist: list):
    """Sezon boyunca birikmiş gol+asist ile xG+xA."""
    rows = [h for h in hist if h["minutes"]]
    if len(rows) < 2:
        st.caption("Grafik için yeterli maç yok.")
        return
    acc, xacc, g, x = [], [], 0, 0.0
    for h in rows:
        g += (h["goals"] or 0) + (h["assists"] or 0)
        x += (h["xg"] or 0) + (h["xa"] or 0)
        acc.append(g); xacc.append(round(x, 2))
    gws = [h["gw"] for h in rows]
    fig = go.Figure([go.Scatter(x=gws, y=acc, name="Gol+asist", line=dict(color="#2EB67D", width=2)),
                     go.Scatter(x=gws, y=xacc, name="xG+xA", line=dict(color="#8B8B94", width=2, dash="dot"))])
    fig.update_layout(height=200, template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      margin=dict(l=8, r=8, t=24, b=8), legend=dict(orientation="h", y=1.15), xaxis=dict(title="Hafta", fixedrange=True),
                      yaxis=dict(fixedrange=True))
    st.plotly_chart(fig, config={"displayModeBar": False})


def compare_bars(labels, model, base, title):
    fig = go.Figure([go.Bar(name="Model", x=labels, y=model, marker_color="#E5303C"),
                     go.Bar(name="Taban", x=labels, y=base, marker_color="#8B8B94")])
    fig.update_layout(barmode="group", title=dict(text=title, font=dict(size=12)), height=230, template="plotly_dark",
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", margin=dict(l=8, r=8, t=34, b=8),
                      legend=dict(orientation="h", y=1.2), xaxis=dict(fixedrange=True), yaxis=dict(fixedrange=True))
    st.plotly_chart(fig, config={"displayModeBar": False})


def lines(x, series: dict, title):
    fig = go.Figure([go.Scatter(x=x, y=y, name=n, mode="lines+markers") for n, y in series.items()])
    fig.update_layout(title=dict(text=title, font=dict(size=12)), height=200, template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)",
                      plot_bgcolor="rgba(0,0,0,0)", margin=dict(l=8, r=8, t=32, b=8), legend=dict(orientation="h", y=-0.25),
                      xaxis=dict(fixedrange=True), yaxis=dict(fixedrange=True))
    st.plotly_chart(fig, config={"displayModeBar": False})
