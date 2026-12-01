"""Small UI helpers."""
import streamlit as st

def kpi(label, value, sub=""):
    return f'<div class="kpi"><div class="kl">{label}</div><div class="kv">{value}</div><div class="ks">{sub}</div></div>'

def show(fig, key=None):
    """Render a Plotly figure full-width (compatible across Streamlit versions)."""
    if fig is None:
        st.caption("Not enough data for this chart with the current filters."); return
    try: st.plotly_chart(fig, width="stretch", key=key)
    except TypeError: st.plotly_chart(fig, use_container_width=True, key=key)
