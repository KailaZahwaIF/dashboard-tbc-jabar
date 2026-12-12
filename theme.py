import plotly.graph_objects as go

# Palet Warna Sektor Kesehatan (Medical Teal, Emerald, & Clinical Coral)
COLORS = {
    "primary": "#0F766E",       # Deep Medical Teal (Kasus Ditemukan)
    "secondary": "#10B981",     # Emerald Sehat (Berhasil Sembuh)
    "accent": "#0284C7",        # Clinical Sky Blue (Terdaftar Diobati)
    "danger": "#E11D48",        # Clinical Rose/Red (Kematian / Risiko)
    "male": "#0369A1",          # Biru Medis (Laki-laki)
    "female": "#0D9488",        # Toska Medis (Perempuan)
    "neutral": "#64748B",       # Abu-abu Netral
    "bg": "#FFFFFF",
    "grid": "#E2E8F0",
    "text": "#0F172A"
}

def apply_custom_theme(fig: go.Figure, height: int = 420, show_legend: bool = True) -> go.Figure:
    """Menerapkan tema visual kesehatan (anti-chartjunk) pada grafik Plotly."""
    fig.update_layout(
        font=dict(family="Inter, Segoe UI, sans-serif", size=12, color=COLORS["text"]),
        paper_bgcolor=COLORS["bg"],
        plot_bgcolor=COLORS["bg"],
        height=height,
        margin=dict(l=20, r=20, t=45, b=20),
        showlegend=show_legend,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            bgcolor="rgba(255,255,255,0.9)",
            title_text=""
        ),
        hoverlabel=dict(
            bgcolor="#0F172A",
            font_size=12,
            font_family="Inter, Segoe UI, sans-serif",
            font_color="#FFFFFF"
        )
    )
    fig.update_xaxes(
        showgrid=False,
        linecolor=COLORS["grid"],
        tickfont=dict(color=COLORS["text"])
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor=COLORS["grid"],
        gridwidth=1,
        zeroline=False,
        tickfont=dict(color=COLORS["text"])
    )
    return fig