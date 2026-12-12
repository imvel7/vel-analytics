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
