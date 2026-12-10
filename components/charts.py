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
