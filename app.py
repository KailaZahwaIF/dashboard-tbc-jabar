import os
import glob
import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from theme import COLORS, apply_custom_theme

# ==============================================================================
# KONFIGURASI HALAMAN
# ==============================================================================
st.set_page_config(
    page_title="Dashboard Analitik TBC Jawa Barat",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==============================================================================
# KOORDINAT 27 KABUPATEN/KOTA JAWA BARAT
# ==============================================================================
KOORDINAT_JABAR = {
    3201: ("Kab. Bogor", -6.5518, 106.6291),
    3202: ("Kab. Sukabumi", -7.0645, 106.6897),
    3203: ("Kab. Cianjur", -6.8226, 107.1395),
    3204: ("Kab. Bandung", -7.0253, 107.5197),
    3205: ("Kab. Garut", -7.2279, 107.9087),
    3206: ("Kab. Tasikmalaya", -7.3506, 108.1429),
    3207: ("Kab. Ciamis", -7.3257, 108.3514),
    3208: ("Kab. Kuningan", -6.9762, 108.4831),
    3209: ("Kab. Cirebon", -6.7645, 108.4789),
    3210: ("Kab. Majalengka", -6.8365, 108.2279),
    3211: ("Kab. Sumedang", -6.8381, 107.9277),
    3212: ("Kab. Indramayu", -6.3276, 108.3249),
    3213: ("Kab. Subang", -6.5716, 107.7587),
    3214: ("Kab. Purwakarta", -6.5569, 107.4433),
    3215: ("Kab. Karawang", -6.3227, 107.3376),
    3216: ("Kab. Bekasi", -6.2651, 107.1265),
    3217: ("Kab. Bandung Barat", -6.8652, 107.4920),
    3218: ("Kab. Pangandaran", -7.6844, 108.6502),
    3271: ("Kota Bogor", -6.5971, 106.8060),
    3272: ("Kota Sukabumi", -6.9277, 106.9300),
    3273: ("Kota Bandung", -6.9175, 107.6191),
    3274: ("Kota Cirebon", -6.7320, 108.5523),
    3275: ("Kota Bekasi", -6.2383, 106.9756),
    3276: ("Kota Depok", -6.4025, 106.7942),
    3277: ("Kota Cimahi", -6.8722, 107.5425),
    3278: ("Kota Tasikmalaya", -7.3274, 108.2207),
    3279: ("Kota Banjar", -7.3746, 108.5583),
}

# ==============================================================================
# SISTEM AUTO-RELOAD & INTEGRASI DATA DI BALIK LAYAR (BACKEND)
# ==============================================================================
def get_data_fingerprint(data_dir: str) -> str:
    files = sorted(glob.glob(os.path.join(data_dir, "*.csv")))
    return "|".join([f"{os.path.basename(f)}:{os.path.getmtime(f)}" for f in files])

@st.cache_data(ttl=60)
def load_and_merge_datasets(data_dir: str, fingerprint: str):
    all_dfs = []
    for p in sorted(glob.glob(os.path.join(data_dir, "*.csv"))):
        try:
            all_dfs.append(pd.read_csv(p))
        except Exception:
            pass

    df_kasus_list, df_diobati_list, df_sembuh_list, df_mati_list = [], [], [], []

    for df in all_dfs:
        cols = set(df.columns)
        if {"kode_kabupaten_kota", "tahun"}.issubset(cols):
            if "jumlah_keberhasilan" in cols and "jenis_kelamin" in cols:
                df_sembuh_list.append(df)
            elif "jumlah_kematian" in cols:
                df_mati_list.append(df)
            elif "jumlah_kasus" in cols and "jenis_kelamin" in cols:
                df_diobati_list.append(df)
            elif "jumlah_kasus" in cols and "jenis_kelamin" not in cols:
                df_kasus_list.append(df)

    df_kasus = pd.concat(df_kasus_list, ignore_index=True).drop_duplicates(
        subset=["kode_kabupaten_kota", "tahun"], keep="last"
    )
    df_diobati = pd.concat(df_diobati_list, ignore_index=True).drop_duplicates(
        subset=["kode_kabupaten_kota", "tahun", "jenis_kelamin"], keep="last"
    )
    df_sembuh = pd.concat(df_sembuh_list, ignore_index=True).drop_duplicates(
        subset=["kode_kabupaten_kota", "tahun", "jenis_kelamin"], keep="last"
    )
    df_mati = pd.concat(df_mati_list, ignore_index=True).drop_duplicates(
        subset=["kode_kabupaten_kota", "tahun"], keep="last"
    )

    for d in [df_kasus, df_diobati, df_sembuh, df_mati]:
        d["kode_kabupaten_kota"] = d["kode_kabupaten_kota"].astype(int)
        d["tahun"] = d["tahun"].astype(int)
        d["wilayah"] = d["kode_kabupaten_kota"].map(lambda k: KOORDINAT_JABAR.get(k, (str(k), 0, 0))[0])
        d["lat"] = d["kode_kabupaten_kota"].map(lambda k: KOORDINAT_JABAR.get(k, ("", -6.9, 107.6))[1])
        d["lon"] = d["kode_kabupaten_kota"].map(lambda k: KOORDINAT_JABAR.get(k, ("", -6.9, 107.6))[2])

    df_gender = pd.merge(
        df_diobati[["kode_kabupaten_kota", "wilayah", "tahun", "jenis_kelamin", "jumlah_kasus", "lat", "lon"]].rename(
            columns={"jumlah_kasus": "terdaftar_diobati"}
        ),
        df_sembuh[["kode_kabupaten_kota", "tahun", "jenis_kelamin", "jumlah_keberhasilan"]],
        on=["kode_kabupaten_kota", "tahun", "jenis_kelamin"],
        how="outer"
    ).fillna(0)
    df_gender["jenis_kelamin_label"] = df_gender["jenis_kelamin"].str.title()

    agg_gender = df_gender.groupby(["kode_kabupaten_kota", "wilayah", "tahun", "lat", "lon"], as_index=False).agg(
        terdaftar_diobati=("terdaftar_diobati", "sum"),
        jumlah_keberhasilan=("jumlah_keberhasilan", "sum")
    )
    df_wilayah = pd.merge(
        df_kasus[["kode_kabupaten_kota", "wilayah", "tahun", "jumlah_kasus", "lat", "lon"]].rename(
            columns={"jumlah_kasus": "kasus_ditemukan"}
        ),
        agg_gender.drop(columns=["wilayah", "lat", "lon"]),
        on=["kode_kabupaten_kota", "tahun"],
        how="outer"
    )
    df_wilayah = pd.merge(
        df_wilayah,
        df_mati[["kode_kabupaten_kota", "tahun", "jumlah_kematian"]],
        on=["kode_kabupaten_kota", "tahun"],
        how="outer"
    ).fillna(0)

    df_wilayah["cakupan_pengobatan_pct"] = np.where(
        df_wilayah["kasus_ditemukan"] > 0,
        (df_wilayah["terdaftar_diobati"] / df_wilayah["kasus_ditemukan"]) * 100,
        0
    )
    df_wilayah["tingkat_keberhasilan_pct"] = np.where(
        df_wilayah["terdaftar_diobati"] > 0,
        (df_wilayah["jumlah_keberhasilan"] / df_wilayah["terdaftar_diobati"]) * 100,
        0
    )
    df_wilayah["tingkat_kematian_pct"] = np.where(
        df_wilayah["terdaftar_diobati"] > 0,
        (df_wilayah["jumlah_kematian"] / df_wilayah["terdaftar_diobati"]) * 100,
        0
    )

    return df_wilayah, df_gender

# ==============================================================================
# GAYA CSS KARTU KPI SAMA RATA & BERSIHKAN ATRIBUSI PETA
# ==============================================================================
st.markdown(
    """
    <style>
    /* Membuat ke-4 kolom KPI sejajar & sama tinggi */
    div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] {
        display: flex;
        flex-direction: column;
    }
    div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] > div {
        flex: 1;
        display: flex;
        flex-direction: column;
    }
    .kpi-card {
        background-color: #FFFFFF;
        border-radius: 12px;
        padding: 18px 18px;
        border: 1px solid #D1FAE5;
        border-top: 4px solid #0D9488;
        box-shadow: 0 2px 8px rgba(15, 118, 110, 0.06);
        min-height: 155px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }
    .kpi-card.danger {
        border-top-color: #E11D48;
        border-color: #FFE4E6;
    }
    .kpi-label {
        font-size: 13px;
        font-weight: 600;
        color: #475569;
        line-height: 1.35;
        min-height: 36px;
    }
    .kpi-value {
        font-size: 27px;
        font-weight: 800;
        color: #0F172A;
        line-height: 1.2;
        margin: 6px 0;
    }
    .kpi-sub {
        font-size: 12px;
        font-weight: 600;
        color: #0F766E;
        background-color: #CCFBF1;
        display: inline-block;
        padding: 4px 10px;
        border-radius: 999px;
        width: fit-content;
    }
    .kpi-sub.danger {
        color: #BE123C;
        background-color: #FFE4E6;
    }
    /* Menyembunyikan watermark atribusi bawaan peta agar tampilan bersih */
    .maplibregl-ctrl-attrib, .mapboxgl-ctrl-attrib, .maplibregl-ctrl-logo, .mapboxgl-ctrl-logo {
        display: none !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# ==============================================================================
# INISIALISASI DATA & FILTER SIDEBAR
# ==============================================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")

fingerprint = get_data_fingerprint(DATA_DIR)
df_wilayah_all, df_gender_all = load_and_merge_datasets(DATA_DIR, fingerprint)

st.sidebar.markdown("### 🏥 Filter Analisis Data")
st.sidebar.caption("Sesuaikan parameter di bawah untuk memperbarui seluruh grafik secara otomatis.")

daftar_tahun = sorted(df_wilayah_all["tahun"].unique())
tahun_min, tahun_max = int(min(daftar_tahun)), int(max(daftar_tahun))
rentang_tahun = st.sidebar.slider(
    "1. Rentang Tahun:",
    min_value=tahun_min,
    max_value=tahun_max,
    value=(tahun_min, tahun_max),
    step=1
)

daftar_wilayah = sorted(df_wilayah_all["wilayah"].unique())
pilih_wilayah = st.sidebar.multiselect(
    "2. Kabupaten/Kota (Kosong = Semua):",
    options=daftar_wilayah,
    default=[]
)
if not pilih_wilayah:
    pilih_wilayah = daftar_wilayah

pilih_gender = st.sidebar.radio(
    "3. Jenis Kelamin (Data Pengobatan):",
    options=["Semua", "Laki-Laki", "Perempuan"],
    index=0,
    horizontal=True
)

metrik_peta_opsi = {
    "Total Kasus Ditemukan (Orang)": ("kasus_ditemukan", "Teal"),
    "Tingkat Keberhasilan Pengobatan (%)": ("tingkat_keberhasilan_pct", "Emrld"),
    "Tingkat Kematian Pengobatan (%)": ("tingkat_kematian_pct", "Reds"),
}
pilih_metrik_peta = st.sidebar.selectbox(
    "4. Indikator Peta Jawa Barat:",
    options=list(metrik_peta_opsi.keys()),
    index=0
)

# Terapkan Filter
mask_wilayah = (
    (df_wilayah_all["tahun"] >= rentang_tahun[0]) &
    (df_wilayah_all["tahun"] <= rentang_tahun[1]) &
    (df_wilayah_all["wilayah"].isin(pilih_wilayah))
)
df_w = df_wilayah_all[mask_wilayah].copy()

mask_gender = (
    (df_gender_all["tahun"] >= rentang_tahun[0]) &
    (df_gender_all["tahun"] <= rentang_tahun[1]) &
    (df_gender_all["wilayah"].isin(pilih_wilayah))
)
if pilih_gender != "Semua":
    mask_gender = mask_gender & (df_gender_all["jenis_kelamin_label"] == pilih_gender)
df_g = df_gender_all[mask_gender].copy()

# ==============================================================================
# HEADER & 4 KARTU KPI UTAMA (UKURAN SAMA RATA)
# ==============================================================================
st.markdown(
    """
    <div style="
        display: inline-block;
        background-color: #CCFBF1;
        color: #0F766E;
        padding: 6px 14px;
        border-radius: 6px;
        font-weight: 700;
        font-size: 13px;
        letter-spacing: 0.5px;
        text-transform: uppercase;
        border-left: 4px solid #0D9488;
        margin-bottom: 8px;
    ">
        📚 Tugas Mata Kuliah Visualisasi Data
    </div>
    """,
    unsafe_allow_html=True
)

st.title(f"🏥 Dashboard Analitik Tuberkulosis (TBC) Provinsi Jawa Barat ({rentang_tahun[0]}–{rentang_tahun[1]})")
st.markdown(
    "Pemantauan penemuan kasus, cakupan pengobatan, tingkat kesembuhan, dan risiko kematian TBC di **27 Kabupaten/Kota Jawa Barat** (Sumber: Open Data Jabar)."
)

total_ditemukan = int(df_w["kasus_ditemukan"].sum())
total_diobati = int(df_g["terdaftar_diobati"].sum())
total_sembuh = int(df_g["jumlah_keberhasilan"].sum())
total_mati = int(df_w["jumlah_kematian"].sum())

cakupan_pct = (total_diobati / df_w["kasus_ditemukan"].sum() * 100) if df_w["kasus_ditemukan"].sum() > 0 else 0
sukses_pct = (total_sembuh / total_diobati * 100) if total_diobati > 0 else 0
mati_pct = (total_mati / df_w["terdaftar_diobati"].sum() * 100) if df_w["terdaftar_diobati"].sum() > 0 else 0

c1, c2, c3, c4 = st.columns(4)
with c1:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">Total Kasus Ditemukan</div>
        <div class="kpi-value">{total_ditemukan:,}</div>
        <div class="kpi-sub">Orang Terdeteksi</div>
    </div>
    """, unsafe_allow_html=True)
with c2:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">Terdaftar Diobati</div>
        <div class="kpi-value">{total_diobati:,}</div>
        <div class="kpi-sub">Orang ({cakupan_pct:.1f}% Cakupan)</div>
    </div>
    """, unsafe_allow_html=True)
with c3:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">Tingkat Keberhasilan Pengobatan</div>
        <div class="kpi-value">{sukses_pct:.1f}%</div>
        <div class="kpi-sub">{total_sembuh:,} Orang Sembuh</div>
    </div>
    """, unsafe_allow_html=True)
with c4:
    st.markdown(f"""
    <div class="kpi-card danger">
        <div class="kpi-label">Tingkat Kematian Pengobatan</div>
        <div class="kpi-value">{mati_pct:.2f}%</div>
        <div class="kpi-sub danger">{total_mati:,} Orang Meninggal</div>
    </div>
    """, unsafe_allow_html=True)

st.write("")

# ==============================================================================
# VISUALISASI 1: PETA NYATA JAWA BARAT (BERSIH TANPA TEKS BERTUMPUK)
# ==============================================================================
with st.container(border=True):
    st.subheader("1. Peta Sebaran Spasial Tuberkulosis di 27 Kabupaten/Kota Jawa Barat")
    col_indikator, color_scale = metrik_peta_opsi[pilih_metrik_peta]
    peta_df = df_w.groupby(["kode_kabupaten_kota", "wilayah", "lat", "lon"], as_index=False).agg(
        kasus_ditemukan=("kasus_ditemukan", "sum"),
        terdaftar_diobati=("terdaftar_diobati", "sum"),
        jumlah_keberhasilan=("jumlah_keberhasilan", "sum"),
        jumlah_kematian=("jumlah_kematian", "sum")
    )
    peta_df["tingkat_keberhasilan_pct"] = np.where(
        peta_df["terdaftar_diobati"] > 0,
        peta_df["jumlah_keberhasilan"] / peta_df["terdaftar_diobati"] * 100, 0
    )
    peta_df["tingkat_kematian_pct"] = np.where(
        peta_df["terdaftar_diobati"] > 0,
        peta_df["jumlah_kematian"] / peta_df["terdaftar_diobati"] * 100, 0
    )

    if len(peta_df) > 0:
        top_wil = peta_df.sort_values(col_indikator, ascending=False).iloc[0]
        st.markdown(f"**{top_wil['wilayah']} Mencatat Nilai Tertinggi untuk {pilih_metrik_peta.split(' (')[0]}**")
        st.caption("Arahkan kursor (hover) pada titik wilayah untuk melihat nama Kabupaten/Kota dan detail angkanya secara interaktif.")

    fig_map = px.scatter_map(
        peta_df,
        lat="lat",
        lon="lon",
        size="kasus_ditemukan",
        color=col_indikator,
        hover_name="wilayah",
        hover_data={
            "lat": False,
            "lon": False,
            "kasus_ditemukan": ":,",
            "terdaftar_diobati": ":,",
            "tingkat_keberhasilan_pct": ":.1f",
            "tingkat_kematian_pct": ":.2f"
        },
        color_continuous_scale=color_scale,
        size_max=34,
        zoom=7.4,
        center={"lat": -6.92, "lon": 107.60},
        map_style="carto-positron",
        labels={
            "kasus_ditemukan": "Kasus Ditemukan (Orang)",
            "terdaftar_diobati": "Terdaftar Diobati (Orang)",
            "tingkat_keberhasilan_pct": "Keberhasilan (%)",
            "tingkat_kematian_pct": "Kematian (%)"
        }
    )
    fig_map.update_traces(marker=dict(opacity=0.88))
    fig_map.update_layout(
        height=490,
        margin=dict(l=0, r=0, t=10, b=0),
        paper_bgcolor="#FFFFFF",
        font=dict(family="Inter, Segoe UI, sans-serif", size=12)
    )
    st.plotly_chart(fig_map, use_container_width=True, config={"displayModeBar": True})

# ==============================================================================
# VISUALISASI 2 (TREN TAHUNAN) & VISUALISASI 3 (GROUPED BAR GENDER)
# ==============================================================================
col_left, col_right = st.columns(2)

with col_left:
    with st.container(border=True):
        st.subheader("2. Tren Penemuan Kasus & Pengobatan Tahunan")
        tren_w = df_w.groupby("tahun", as_index=False).agg(kasus_ditemukan=("kasus_ditemukan", "sum"))
        tren_g = df_g.groupby("tahun", as_index=False).agg(
            terdaftar_diobati=("terdaftar_diobati", "sum"),
            jumlah_keberhasilan=("jumlah_keberhasilan", "sum")
        )
        tren = pd.merge(tren_w, tren_g, on="tahun", how="outer").fillna(0).sort_values("tahun")

        if len(tren) > 0:
            tahun_puncak = int(tren.loc[tren["kasus_ditemukan"].idxmax(), "tahun"])
            nilai_puncak = int(tren["kasus_ditemukan"].max())
            st.markdown(f"**Puncak Penemuan Kasus Terjadi pada Tahun {tahun_puncak} ({nilai_puncak:,} Orang)**")
            st.caption("Perbandingan perkembangan tahunan kasus ditemukan, terdaftar diobati, dan sembuh.")

        fig_tren = go.Figure()
        fig_tren.add_trace(go.Scatter(
            x=tren["tahun"], y=tren["kasus_ditemukan"],
            mode="lines+markers", name="Kasus Ditemukan",
            line=dict(color=COLORS["primary"], width=3),
            fill="tozeroy", fillcolor="rgba(15, 118, 110, 0.12)"
        ))
        fig_tren.add_trace(go.Scatter(
            x=tren["tahun"], y=tren["terdaftar_diobati"],
            mode="lines+markers", name="Terdaftar Diobati",
            line=dict(color=COLORS["accent"], width=2.5, dash="dash")
        ))
        fig_tren.add_trace(go.Scatter(
            x=tren["tahun"], y=tren["jumlah_keberhasilan"],
            mode="lines+markers", name="Berhasil Sembuh",
            line=dict(color=COLORS["secondary"], width=3)
        ))
        fig_tren.update_xaxes(dtick=1)
        fig_tren = apply_custom_theme(fig_tren, height=410)
        st.plotly_chart(fig_tren, use_container_width=True)

with col_right:
    with st.container(border=True):
        st.subheader("3. Perbandingan Pasien Diobati Menurut Gender")
        top10_names = df_g.groupby("wilayah")["terdaftar_diobati"].sum().nlargest(10).index.tolist()
        bar_df = (
            df_g[df_g["wilayah"].isin(top10_names)]
            .groupby(["wilayah", "jenis_kelamin_label"], as_index=False)["terdaftar_diobati"]
            .sum()
        )
        total_l = df_g[df_g["jenis_kelamin_label"] == "Laki-Laki"]["terdaftar_diobati"].sum()
        total_p = df_g[df_g["jenis_kelamin_label"] == "Perempuan"]["terdaftar_diobati"].sum()
        dominan_g = "Laki-Laki" if total_l >= total_p else "Perempuan"

        st.markdown(f"**Pasien {dominan_g} Mendominasi Pengobatan di Wilayah Utama**")
        st.caption("Perbandingan jumlah pasien terdaftar diobati Laki-Laki vs Perempuan pada 10 wilayah tertinggi.")

        fig_bar = px.bar(
            bar_df,
            x="terdaftar_diobati",
            y="wilayah",
            color="jenis_kelamin_label",
            barmode="group",
            orientation="h",
            category_orders={"wilayah": top10_names},
            color_discrete_map={"Laki-Laki": "#0284C7", "Perempuan": "#0D9488"},
            labels={"terdaftar_diobati": "Jumlah Pasien (Orang)", "wilayah": "", "jenis_kelamin_label": "Gender"}
        )
        fig_bar = apply_custom_theme(fig_bar, height=410)
        fig_bar.update_xaxes(showgrid=True, gridcolor=COLORS["grid"])
        fig_bar.update_yaxes(showgrid=False)
        st.plotly_chart(fig_bar, use_container_width=True)

# ==============================================================================
# VISUALISASI 4: TREEMAP PROPORSI BEBAN KASUS & RISIKO KEMATIAN PER WILAYAH
# ==============================================================================
with st.container(border=True):
    st.subheader("4. Treemap Proporsi Kasus & Tingkat Kematian TBC per Wilayah")
    if len(peta_df) > 0:
        terbesar_kasus = peta_df.sort_values("kasus_ditemukan", ascending=False).iloc[0]
        tertinggi_mati = peta_df.sort_values("tingkat_kematian_pct", ascending=False).iloc[0]
        st.markdown(
            f"**{terbesar_kasus['wilayah']} Menyumbang Kasus Terbesar ({int(terbesar_kasus['kasus_ditemukan']):,} Orang), "
            f"Sedangkan Rasio Kematian Tertinggi di {tertinggi_mati['wilayah']} ({tertinggi_mati['tingkat_kematian_pct']:.2f}%)**"
        )
        st.caption(
            "Luas kotak menunjukkan proporsi total kasus TBC di tiap daerah, sedangkan gradasi warna menunjukkan tingkat kematian selama pengobatan (%)."
        )

    treemap_df = peta_df[peta_df["kasus_ditemukan"] > 0].copy()
    fig_tree = px.treemap(
        treemap_df,
        path=[px.Constant("Jawa Barat"), "wilayah"],
        values="kasus_ditemukan",
        color="tingkat_kematian_pct",
        color_continuous_scale=["#CCFBF1", "#5EEAD4", "#FBBF24", "#E11D48"],
        custom_data=["terdaftar_diobati", "jumlah_kematian", "tingkat_keberhasilan_pct"],
        labels={
            "kasus_ditemukan": "Kasus Ditemukan",
            "tingkat_kematian_pct": "Tingkat Kematian (%)"
        }
    )
    fig_tree.update_traces(
        textinfo="label+value+percent parent",
        textfont=dict(family="Inter, Segoe UI, sans-serif", size=12),
        hovertemplate=(
            "<b>%{label}</b><br>"
            "Kasus Ditemukan: %{value:,.0f} Orang (%{percentParent:.1%} dari Jabar)<br>"
            "Terdaftar Diobati: %{customdata[0]:,.0f} Orang<br>"
            "Pasien Meninggal: %{customdata[1]:,.0f} Orang (%{color:.2f}%)<br>"
            "Tingkat Keberhasilan: %{customdata[2]:.1f}%<extra></extra>"
        ),
        marker=dict(line=dict(width=1.5, color="#FFFFFF"))
    )
    fig_tree.update_layout(
        height=470,
        margin=dict(l=10, r=10, t=20, b=10),
        paper_bgcolor="#FFFFFF",
        font=dict(family="Inter, Segoe UI, sans-serif", size=12),
        coloraxis_colorbar=dict(title="Kematian (%)")
    )
    st.plotly_chart(fig_tree, use_container_width=True)
    
# ==============================================================================
# VISUALISASI 5: HEATMAP KONSISTENSI KEBERHASILAN PENGOBATAN ANTAR TAHUN
# ==============================================================================
with st.container(border=True):
    st.subheader("5. Matriks Tingkat Keberhasilan Pengobatan (%) per Wilayah & Tahun")
    st.markdown("**Evaluasi Konsistensi Capaian Kesembuhan TBC di Seluruh Kabupaten/Kota (2019–2025)**")
    st.caption("Warna hijau toska pekat menandakan tingkat kesembuhan tinggi (≥90%), sedangkan warna merah muda menandakan perlunya pendampingan kepatuhan minum obat.")

    heat_df = df_w.pivot_table(
        index="wilayah",
        columns="tahun",
        values="tingkat_keberhasilan_pct",
        aggfunc="mean"
    ).round(1)

    fig_heat = px.imshow(
        heat_df,
        text_auto=".1f",
        aspect="auto",
        color_continuous_scale=["#FECDD3", "#FEF9C3", "#99F6E4", "#0F766E"],
        zmin=65,
        zmax=100,
        labels=dict(x="Tahun", y="Kabupaten / Kota", color="Keberhasilan (%)")
    )
    fig_heat.update_xaxes(dtick=1, side="bottom")
    fig_heat.update_layout(
        height=max(500, len(heat_df) * 23),
        margin=dict(l=20, r=20, t=25, b=20),
        font=dict(family="Inter, Segoe UI, sans-serif", size=11)
    )
    st.plotly_chart(fig_heat, use_container_width=True)