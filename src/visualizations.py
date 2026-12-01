"""Plotly chart builders sharing one dark theme. Each returns None when there is no data."""
import plotly.express as px
import plotly.graph_objects as go

PAL = ["#7C5CFF", "#22D3EE", "#A78BFA", "#38BDF8", "#F472B6", "#34D399"]

def style(fig, title, h=330):
    fig.update_layout(title=title, template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(family="DM Sans", color="#B8C0D4"), height=h, margin=dict(l=10, r=10, t=48, b=10),
                      title_font=dict(family="Space Grotesk", size=15), showlegend=False)
    fig.update_xaxes(gridcolor="rgba(255,255,255,.06)"); fig.update_yaxes(gridcolor="rgba(255,255,255,.06)")
    return fig

def hist(v, title, xl="", nbins=20):
    if len(v) == 0: return None
    f = px.histogram(x=list(v), nbins=nbins, color_discrete_sequence=[PAL[0]]); f.update_layout(xaxis_title=xl, yaxis_title="Count")
    return style(f, title)

def bar(x, y, title, horiz=False, color=PAL[1]):
    if len(x) == 0: return None
    x, y = list(x), list(y)
    f = px.bar(x=y, y=x, orientation="h", color_discrete_sequence=[color]) if horiz else px.bar(x=x, y=y, color_discrete_sequence=[color])
    if horiz: f.update_yaxes(autorange="reversed")
    f.update_layout(xaxis_title="", yaxis_title=""); return style(f, title)

def line(x, y, title):
    if len(x) == 0: return None
    f = px.line(x=list(x), y=list(y), markers=True, color_discrete_sequence=[PAL[1]]); f.update_layout(xaxis_title="", yaxis_title="Ratings")
    return style(f, title)

def radar(labels, values, title):
    labels, values = list(labels), list(values)
    if len(labels) < 3: return None
    f = go.Figure(go.Scatterpolar(r=values + values[:1], theta=labels + labels[:1], fill="toself",
                                  line_color=PAL[0], fillcolor="rgba(124,92,255,.3)"))
    f.update_layout(polar=dict(bgcolor="rgba(0,0,0,0)", radialaxis=dict(range=[0, 5], gridcolor="rgba(255,255,255,.1)"),
                               angularaxis=dict(gridcolor="rgba(255,255,255,.1)")))
    return style(f, title, 360)
