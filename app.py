import streamlit as st
import zipfile
import os
import tempfile
import base64
import io
from pathlib import Path
import duckdb
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

# ==============================================================================
# CARREGAMENTO DE IMAGENS E GIF EM CACHE (BASE64)
# ==============================================================================
@st.cache_data(show_spinner=False, max_entries=16, ttl=3600)
def get_base64_media_cached(filename):
    base_dir = Path(__file__).resolve().parent
    possible_paths = [
        base_dir / filename,
        Path(filename),
        base_dir / "assets" / filename,
        base_dir / "images" / filename,
        base_dir / "img" / filename,
    ]
    if base_dir.exists():
        for f in base_dir.iterdir():
            if f.is_file() and f.name.lower() == filename.lower():
                possible_paths.insert(0, f)

    for path in possible_paths:
        if path.exists():
            ext = path.suffix.lower().lstrip(".")
            if ext == "gif":
                mime = "gif"
            elif ext == "png":
                mime = "png"
            elif ext in ("jpg", "jpeg"):
                mime = "jpeg"
            else:
                mime = ext or "octet-stream"
            with open(path, "rb") as media_file:
                encoded = base64.b64encode(media_file.read()).decode("utf-8")
                return f"data:image/{mime};base64,{encoded}"
    return ""


img_formula1 = (
    get_base64_media_cached("Formula 1_2.png")
    or get_base64_media_cached("Formula 1_2.jpg")
    or get_base64_media_cached("Formula 1.png")
    or get_base64_media_cached("Formula 1.jpg")
)
gif_entregador = (
    get_base64_media_cached("GIF-21-entregador.gif")
    or get_base64_media_cached("GIF-21-entregador_2.gif")
    or get_base64_media_cached("GIF-21-entregador_2.jpg")
    or get_base64_media_cached("GIF-21-entregador.jpg")
)
img_shopito_confuso = (
    get_base64_media_cached("Shopito Notebook - Confuso.png")
    or get_base64_media_cached("Shopito Notebook - Confuso_2.png")
    or get_base64_media_cached("Shopito Notebook - Confuso.jpg")
)

page_icon_path = Path("Formula 1_2.png") if Path("Formula 1_2.png").exists() else "🚚"

st.set_page_config(
    page_title="Análise por Região e Modal | Rotas & Drivers",
    page_icon=page_icon_path,
    layout="wide"
)

# ==============================================================================
# CSS CUSTOMIZADO (IDENTIDADE VISUAL DARK / SHOPEE NEON + ESPAÇAMENTO LIMPO)
# ==============================================================================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;700;800&display=swap');
    
    :root {
        color-scheme: dark !important;
        --shopee-orange: #EE4D2D;
        --shopee-neon: #FF5722;
        --shopee-dark-bg: #121212;
        --shopee-card-bg: #1E1E1E;
    }

    html, body, .main, .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
        background-color: var(--shopee-dark-bg) !important;
        color: #EEEEEE !important;
        font-family: 'Poppins', sans-serif;
    }

    .block-container {
        padding-top: 1.5rem !important;
        padding-bottom: 2.5rem !important;
        max-width: 1380px !important;
    }

    [data-testid="manage-app-button"],
    .stAppDeployButton,
    button[kind="manageApp"],
    #MainMenu,
    [data-testid="stToolbar"],
    [data-testid="stHeaderActionElements"] {
        display: none !important;
        visibility: hidden !important;
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #161616 0%, #0A0A0A 100%) !important;
        border-right: 2px solid var(--shopee-orange) !important;
        box-shadow: 4px 0 20px rgba(238, 77, 45, 0.22) !important;
    }

    [data-testid="stSidebar"] .block-container {
        padding-top: 1.1rem !important;
        padding-bottom: 1.5rem !important;
    }

    input, textarea, select,
    [data-baseweb="input"],
    [data-baseweb="base-input"],
    [data-baseweb="select"] > div,
    [data-testid="stTextInput"] input,
    [data-testid="stDateInput"] input,
    [data-testid="stTimeInput"] input,
    [data-testid="stFileUploader"] section {
        background-color: #1E1E1E !important;
        color: #FFFFFF !important;
        border-color: #333333 !important;
    }

    [data-testid="stFileUploader"] section {
        border-radius: 12px !important;
        padding: 14px 16px !important;
    }

    [data-baseweb="popover"],
    [data-baseweb="menu"],
    ul[role="listbox"],
    [data-testid="stDialog"] div[role="dialog"] {
        background-color: #181818 !important;
        color: #FFFFFF !important;
        border: 1px solid #EE4D2D !important;
    }

    li[role="option"]:hover {
        background-color: rgba(238, 77, 45, 0.25) !important;
    }

    button[kind="primary"] {
        background: linear-gradient(90deg, #EE4D2D 0%, #FF5722 100%) !important;
        color: #FFFFFF !important;
        border: none !important;
        font-weight: 700 !important;
        border-radius: 10px !important;
        box-shadow: 0 0 15px rgba(238, 77, 45, 0.45) !important;
        transition: all 0.25s ease-in-out !important;
    }
    button[kind="primary"]:hover {
        box-shadow: 0 0 26px rgba(255, 87, 34, 0.85) !important;
        transform: translateY(-2px);
    }

    button[kind="secondary"] {
        background-color: #1E1E1E !important;
        color: #FFFFFF !important;
        border: 1px solid #3A3A3A !important;
        border-radius: 10px !important;
        transition: all 0.2s ease-in-out !important;
    }
    button[kind="secondary"]:hover {
        border-color: #EE4D2D !important;
        color: #EE4D2D !important;
        transform: translateY(-1px);
    }

    [data-testid="stExpander"] {
        background-color: #1A1A1A !important;
        border: 1px solid #2E2E2E !important;
        border-radius: 10px !important;
        margin-top: 8px !important;
    }

    label, p, span, h1, h2, h3, h4 {
        color: #EEEEEE !important;
    }

    @keyframes floatIdle {
        0%, 100% {
            transform: translateY(0px) rotate(0deg);
        }
        50% {
            transform: translateY(-6px) rotate(0.5deg);
        }
    }

    @keyframes floatCardEntrance {
        0% {
            opacity: 0;
            transform: translateY(22px) scale(0.98);
            filter: blur(2px);
        }
        100% {
            opacity: 1;
            transform: translateY(0px) scale(1);
            filter: blur(0px);
        }
    }

    @keyframes pulseGlow {
        0%, 100% {
            box-shadow: 0 0 14px rgba(238, 77, 45, 0.28);
        }
        50% {
            box-shadow: 0 0 24px rgba(255, 87, 34, 0.52);
        }
    }

    .float-slow {
        animation: floatIdle 3.6s ease-in-out infinite;
    }

    .float-delayed {
        animation: floatIdle 3.6s ease-in-out 1.2s infinite;
    }

    .floating-stage {
        animation: floatCardEntrance 0.75s cubic-bezier(0.22, 1, 0.36, 1) both;
    }

    .sidebar-neon-card {
        background: linear-gradient(145deg, #1E1E1E 0%, #151211 100%);
        border: 1px solid var(--shopee-orange);
        border-radius: 14px;
        padding: 16px 14px;
        margin-bottom: 18px;
        text-align: center;
        animation: floatCardEntrance 0.7s ease-out both, pulseGlow 4s ease-in-out infinite;
    }

    .shopee-brand-row {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 8px;
        margin-bottom: 8px;
    }

    .shopee-brand-text {
        font-size: 1.22rem;
        font-weight: 800;
        color: #EE4D2D !important;
        letter-spacing: -0.3px;
    }

    .sidebar-title {
        color: #FFFFFF !important;
        font-weight: 800;
        font-size: 0.96rem;
        letter-spacing: 0.4px;
    }

    .sidebar-badge-prod {
        background: linear-gradient(90deg, #00C853 0%, #00E676 100%);
        color: #121212 !important;
        font-size: 0.68rem;
        font-weight: 800;
        padding: 3px 10px;
        border-radius: 6px;
        display: inline-block;
        margin-top: 6px;
    }

    .hero-banner-card {
        background: linear-gradient(135deg, #1B1817 0%, #161616 65%, #1F1412 100%);
        border: 1px solid #2E2826;
        border-bottom: 2px solid #EE4D2D;
        border-radius: 16px;
        padding: 20px 24px;
        margin-bottom: 18px;
        box-shadow: 0 10px 28px rgba(0, 0, 0, 0.35);
    }

    .hero-visual-box {
        background: #141414;
        border: 1px solid #2D2D2D;
        border-radius: 14px;
        padding: 10px 12px;
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 12px;
    }

    .hero-visual-caption {
        font-size: 0.72rem;
        color: #CCCCCC !important;
        font-weight: 600;
        line-height: 1.25;
        text-align: left;
    }

    .dashboard-spotlight-card {
        background: linear-gradient(135deg, #1A1716 0%, #151515 100%);
        border: 1px solid #2F2A28;
        border-left: 4px solid #EE4D2D;
        border-radius: 14px;
        padding: 14px 18px;
        margin: 14px 0 18px 0;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 16px;
        flex-wrap: wrap;
        animation: floatCardEntrance 0.75s ease-out both;
    }

    .spotlight-text-group {
        display: flex;
        align-items: center;
        gap: 12px;
        flex: 1 1 320px;
    }

    .spotlight-title {
        font-size: 0.96rem;
        font-weight: 800;
        color: #FFFFFF !important;
        margin: 0;
    }

    .spotlight-sub {
        font-size: 0.80rem;
        color: #B5B5B5 !important;
        margin: 2px 0 0 0;
    }

    .spotlight-media-group {
        display: flex;
        align-items: center;
        gap: 12px;
        flex-wrap: wrap;
    }

    .spotlight-badge-pill {
        background: #121212;
        border: 1px solid #383838;
        border-radius: 12px;
        padding: 6px 10px;
        display: flex;
        align-items: center;
        gap: 8px;
    }

    .metric-card-gerencial {
        background: #1E1E1E;
        border: 1px solid #2D2D2D;
        border-radius: 14px;
        padding: 16px 14px;
        text-align: center;
        box-shadow: 0 6px 16px rgba(0,0,0,0.32);
        transition: transform 0.25s ease, border-color 0.25s ease, box-shadow 0.25s ease;
        animation: floatCardEntrance 0.7s ease-out both, floatIdle 4.4s ease-in-out infinite;
    }
    .metric-card-gerencial:hover {
        border-color: var(--shopee-orange);
        transform: translateY(-6px) !important;
        box-shadow: 0 12px 24px rgba(238, 77, 45, 0.24);
    }

    .metric-num {
        font-size: 1.62rem;
        font-weight: 800;
        margin-top: 6px;
    }

    .section-banner {
        background: linear-gradient(90deg, rgba(238,77,45,0.16) 0%, rgba(30,30,30,0.92) 75%);
        border-left: 4px solid #EE4D2D;
        border-radius: 10px;
        padding: 11px 16px;
        margin: 22px 0 14px 0;
        font-weight: 700;
        font-size: 1.02rem;
    }
</style>
""", unsafe_allow_html=True)

SHOPEE_BAG_SVG = (
    '<svg width="26" height="28" viewBox="0 0 28 30" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<path d="M8.5 7.5C8.5 4.46243 10.9624 2 14 2C17.0376 2 19.5 4.46243 19.5 7.5" stroke="#EE4D2D" stroke-width="2.4" stroke-linecap="round"/>'
    '<path d="M3 8.5C3 7.94772 3.44772 7.5 4 7.5H24C24.5523 7.5 25 7.94772 25 8.5L23.6 25.8C23.52 26.8 22.68 27.57 21.68 27.57H6.32C5.32 27.57 4.48 26.8 4.4 25.8L3 8.5Z" fill="#EE4D2D"/>'
    '<path d="M16.8 13.6C16.8 12.2 15.6 11.4 14.1 11.4C12.5 11.4 11.3 12.3 11.3 13.7C11.3 15.1 12.6 15.8 14.2 16.4C15.9 17.0 17.2 17.9 17.2 19.8C17.2 21.7 15.6 22.9 13.7 22.9C11.7 22.9 10.3 21.8 10.1 20.1" stroke="#FFFFFF" stroke-width="2.1" stroke-linecap="round"/>'
    '</svg>'
)

SHOPEE_CART_SVG = (
    '<svg width="30" height="28" viewBox="0 0 32 28" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<path d="M2.5 3.5H6.8L10.4 17.5H24.2L28.2 7.5H8.2" stroke="#EE4D2D" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'
    '<path d="M10.4 17.5L9.2 21H25.2" stroke="#FF7043" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'
    '<circle cx="12.2" cy="24.5" r="2.1" fill="#EE4D2D"/>'
    '<circle cx="22.8" cy="24.5" r="2.1" fill="#EE4D2D"/>'
    '<path d="M16.5 10.2L19.5 12.2L16.5 14.2" stroke="#FFFFFF" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
    '</svg>'
)

# ==============================================================================
# AUXILIAR PARA RESOLVER NOME DE COLUNA POR LETRA (EX: COLUNA Y, COLUNA AF)
# ==============================================================================
def col_letter_to_idx(letter):
    letter = str(letter).strip().upper()
    if not letter or not letter.isalpha():
        return None
    idx = 0
    for ch in letter:
        idx = idx * 26 + (ord(ch) - ord("A") + 1)
    return idx - 1

def resolver_coluna_por_nome_ou_letra(colunas_lista, desejado, letra_padrao=None):
    if not colunas_lista:
        return desejado
    mapa_lower = {str(c).strip().lower(): c for c in colunas_lista}
    desejado_str = str(desejado).strip()
    if desejado_str.lower() in mapa_lower:
        return mapa_lower[desejado_str.lower()]
    idx_digitado = col_letter_to_idx(desejado_str)
    if idx_digitado is not None and 0 <= idx_digitado < len(colunas_lista):
        return colunas_lista[idx_digitado]
    if letra_padrao:
        idx_padrao = col_letter_to_idx(letra_padrao)
        if idx_padrao is not None and 0 <= idx_padrao < len(colunas_lista):
            return colunas_lista[idx_padrao]
    return desejado_str

def normalizar_modal_expr(sql_expr):
    return f"""
        CASE 
            WHEN UPPER(TRIM(REPLACE(REPLACE({sql_expr}, 'ZOF-', ''), '-AR', ''))) IN ('', 'NAN', 'NONE', 'NULL', 'NÃO INFORMADO', 'NAO INFORMADO', 'MOTORISTA SINERGIA')
            THEN 'MOTORISTA SINERGIA'
            ELSE UPPER(TRIM(REPLACE(REPLACE({sql_expr}, 'ZOF-', ''), '-AR', '')))
        END
    """

# ==============================================================================
# TRATAMENTO DA PLANILHA DE DISPONIBILIDADE (WORK PREFERENCE XLSX)
# ==============================================================================
def processar_disponibilidade_xlsx(caminho_xlsx, modo_contagem_drivers="Diárias Disponíveis (Data x Driver)"):
    df = pd.read_excel(caminho_xlsx)

    colunas_fixas = ['Driver ID', 'Driver Name', 'Cluster', 'Vehicle Type', 'No Show Time', 'New Driver']
    colunas_datas = [c for c in df.columns if c not in colunas_fixas]

    df = df.dropna(subset=['Cluster', 'Vehicle Type']).copy()

    df_long = df.melt(
        id_vars=['Driver ID', 'Cluster', 'Vehicle Type'],
        value_vars=colunas_datas,
        var_name='Data_Ref',
        value_name='Disponibilidade'
    )

    df_long['Disponibilidade'] = df_long['Disponibilidade'].astype(str).str.strip()
    df_validos = df_long[
        (~df_long['Disponibilidade'].isin(['--', 'Not Available', 'nan', 'None', '']))
    ].copy()

    df_validos['Cluster_Item'] = df_validos['Cluster'].astype(str).str.split(',')
    df_exploded = df_validos.explode('Cluster_Item')

    df_exploded['cluster'] = df_exploded['Cluster_Item'].str.strip().str.upper()
    modal_series = (
        df_exploded['Vehicle Type']
        .astype(str)
        .str.strip()
        .str.upper()
        .str.replace('ZOF-', '', regex=False)
        .str.replace('-AR', '', regex=False)
        .str.strip()
    )
    df_exploded['modal'] = np.where(
        modal_series.isin(['', 'NAN', 'NONE', 'NULL', 'NÃO INFORMADO', 'NAO INFORMADO', 'MOTORISTA SINERGIA']),
        'MOTORISTA SINERGIA',
        modal_series
    )
    df_exploded['data_ref'] = pd.to_datetime(df_exploded['Data_Ref'], errors='coerce').dt.strftime('%Y-%m-%d')
    df_exploded = df_exploded[df_exploded['cluster'] != '']

    if modo_contagem_drivers == "Drivers Únicos no Período":
        df_agg = (
            df_exploded.groupby(['cluster', 'modal'], as_index=False)['Driver ID']
            .nunique()
            .rename(columns={'cluster': 'Cluster', 'modal': 'Modal', 'Driver ID': 'Qtd_Drivers_Disponiveis'})
        )
    else:
        df_agg = (
            df_exploded.groupby(['cluster', 'modal'], as_index=False)
            .agg(
                Qtd_Drivers_Disponiveis=('Driver ID', 'count'),
                Drivers_Unicos=('Driver ID', 'nunique')
            )
            .rename(columns={'cluster': 'Cluster', 'modal': 'Modal'})
        )
    return df_agg

# ==============================================================================
# GERADOR DE RELATÓRIO GERENCIAL EM PDF (VISÃO 1: ROTAS | VISÃO 2: DRIVERS)
# ==============================================================================
def gerar_pdf_visoes(df_rotas_det, df_drivers_det, filtro_cluster, filtro_modal, modo_drivers):
    buf = io.BytesIO()
    total_rotas = int(df_rotas_det["Qtd_Rotas"].sum()) if not df_rotas_det.empty else 0
    clusters_rotas = int(df_rotas_det["Cluster"].nunique()) if not df_rotas_det.empty else 0
    modais_rotas = int(df_rotas_det["Modal"].nunique()) if not df_rotas_det.empty else 0

    total_drivers = int(df_drivers_det["Qtd_Drivers_Disponiveis"].sum()) if not df_drivers_det.empty else 0
    clusters_drivers = int(df_drivers_det["Cluster"].nunique()) if not df_drivers_det.empty else 0

    with PdfPages(buf) as pdf:
        fig = plt.figure(figsize=(11.69, 8.27))
        fig.patch.set_facecolor("#121212")

        ax_header = fig.add_axes([0.04, 0.84, 0.92, 0.12])
        ax_header.set_facecolor("#1A1A1A")
        ax_header.set_xticks([])
        ax_header.set_yticks([])
        for sp in ax_header.spines.values():
            sp.set_edgecolor("#EE4D2D")
            sp.set_linewidth(1.5)
        ax_header.text(
            0.02, 0.62,
            "SHOPEE LOGISTICS — ROTAS PLANEJADAS (COLUNA Y & AF) VS. DRIVERS DISPONÍVEIS",
            color="#FFFFFF", fontsize=13.5, fontweight="bold", va="center"
        )
        ax_header.text(
            0.02, 0.24,
            f"Filtros: Cluster={filtro_cluster} | Modal={filtro_modal} | Base Drivers={modo_drivers}",
            color="#BBBBBB", fontsize=9.2, va="center"
        )

        kpis = [
            ("TOTAL DE ROTAS", f"{total_rotas:,}".replace(",", "."), "#EE4D2D"),
            ("CLUSTERS C/ ROTAS", f"{clusters_rotas:,}".replace(",", "."), "#FFB74D"),
            ("MODAIS PLANEJADOS", f"{modais_rotas:,}".replace(",", "."), "#64B5F6"),
            ("DRIVERS DISPONÍVEIS", f"{total_drivers:,}".replace(",", "."), "#00E676"),
            ("CLUSTERS C/ DRIVERS", f"{clusters_drivers:,}".replace(",", "."), "#BA68C8"),
        ]
        card_w = 0.172
        gap_w = 0.015
        for idx, (label, val, cor) in enumerate(kpis):
            x0 = 0.04 + idx * (card_w + gap_w)
            ax_k = fig.add_axes([x0, 0.67, card_w, 0.14])
            ax_k.set_facecolor("#1E1E1E")
            ax_k.set_xticks([])
            ax_k.set_yticks([])
            for sp in ax_k.spines.values():
                sp.set_edgecolor("#333333")
            ax_k.text(0.5, 0.68, label, color="#AAAAAA", fontsize=8, fontweight="bold", ha="center", va="center")
            ax_k.text(0.5, 0.30, val, color=cor, fontsize=14, fontweight="bold", ha="center", va="center")

        ax_c1 = fig.add_axes([0.05, 0.12, 0.43, 0.50])
        ax_c1.set_facecolor("#1A1A1A")
        if not df_rotas_det.empty:
            top_r = df_rotas_det.groupby("Cluster", as_index=False)["Qtd_Rotas"].sum().sort_values("Qtd_Rotas", ascending=False).head(10)
            ax_c1.barh(top_r["Cluster"].tolist()[::-1], top_r["Qtd_Rotas"].astype(float).tolist()[::-1], color="#EE4D2D", height=0.62)
            ax_c1.set_title("Visão 1: Rotas por Cluster (Coluna Y)", color="#FFFFFF", fontsize=10, fontweight="bold", pad=10)
            ax_c1.set_xlabel("Quantidade de Rotas", color="#CCCCCC", fontsize=8.5)
            ax_c1.tick_params(colors="#DDDDDD", labelsize=8)
            for s in ["top", "right"]:
                ax_c1.spines[s].set_visible(False)
            for s in ["bottom", "left"]:
                ax_c1.spines[s].set_color("#444444")
        else:
            ax_c1.text(0.5, 0.5, "Sem dados de rotas.", color="#AAAAAA", ha="center", va="center")
            ax_c1.set_xticks([])
            ax_c1.set_yticks([])

        ax_c2 = fig.add_axes([0.53, 0.12, 0.43, 0.50])
        ax_c2.set_facecolor("#1A1A1A")
        if not df_drivers_det.empty:
            top_d = df_drivers_det.groupby("Cluster", as_index=False)["Qtd_Drivers_Disponiveis"].sum().sort_values("Qtd_Drivers_Disponiveis", ascending=False).head(10)
            ax_c2.barh(top_d["Cluster"].tolist()[::-1], top_d["Qtd_Drivers_Disponiveis"].astype(float).tolist()[::-1], color="#00C853", height=0.62)
            ax_c2.set_title("Visão 2: Drivers Disponíveis por Cluster", color="#FFFFFF", fontsize=10, fontweight="bold", pad=10)
            ax_c2.set_xlabel("Drivers Disponíveis", color="#CCCCCC", fontsize=8.5)
            ax_c2.tick_params(colors="#DDDDDD", labelsize=8)
            for s in ["top", "right"]:
                ax_c2.spines[s].set_visible(False)
            for s in ["bottom", "left"]:
                ax_c2.spines[s].set_color("#444444")
        else:
            ax_c2.text(0.5, 0.5, "Sem dados de drivers.", color="#AAAAAA", ha="center", va="center")
            ax_c2.set_xticks([])
            ax_c2.set_yticks([])

        fig.text(0.04, 0.03, "Gerado automaticamente pelo Painel de Análise por Região e Modal • Shopee Logistics", color="#888888", fontsize=8)
        pdf.savefig(fig, facecolor=fig.get_facecolor())
        plt.close(fig)

    buf.seek(0)
    return buf.getvalue()

# ==============================================================================
# BARRA LATERAL: BRANDING & PARÂMETROS
# ==============================================================================
with st.sidebar:
    f1_sidebar_html = (
        f'<img src="{img_formula1}" class="float-slow" '
        f'style="max-width: 122px; border-radius: 12px; border: 1px solid #EE4D2D; background: #121212; padding: 4px; margin: 6px auto 8px auto; display: block;">'
        if img_formula1 else ''
    )
    sidebar_card_html = (
        '<div class="sidebar-neon-card">'
        f'<div class="shopee-brand-row">{SHOPEE_BAG_SVG}<span class="shopee-brand-text">Shopee</span></div>'
        f'{f1_sidebar_html}'
        '<div class="sidebar-title">REGIÃO &amp; MODAL</div>'
        '<div class="sidebar-badge-prod">ROTAS VS. DRIVERS</div>'
        '</div>'
    )
    st.markdown(sidebar_card_html, unsafe_allow_html=True)

    st.markdown("### ⚙️ Parâmetros de Análise")
    modo_contagem_drivers = st.radio(
        "Contagem de Drivers Disponíveis",
        options=["Diárias Disponíveis (Data x Driver)", "Drivers Únicos no Período"],
        index=0,
        help="Considera a disponibilidade extraída diretamente da planilha de drivers disponíveis."
    )

    with st.expander("🔧 Mapeamento de Colunas (Rotas)", expanded=False):
        separador = st.selectbox("Separador CSV", options=[",", ";", "\t", "|"], index=0)
        col_id_rota = st.text_input("ID da Rota", value="Task ID")
        col_cluster_y = st.text_input("Cluster (Coluna Y)", value="Y", help="Aceita o nome da coluna ou a letra (padrão: coluna Y).")
        col_modal_af = st.text_input("Planned Vehicle Type (Coluna AF)", value="AF", help="Aceita o nome da coluna ou a letra (padrão: coluna AF).")

# ==============================================================================
# CABEÇALHO PRINCIPAL & UPLOAD DOS ARQUIVOS
# ==============================================================================
st.markdown('<div class="floating-stage">', unsafe_allow_html=True)

hero_visual_items = ""
if img_shopito_confuso:
    hero_visual_items += (
        f'<img src="{img_shopito_confuso}" class="float-delayed" title="Análise analítica por cluster e modal" '
        f'style="max-height: 68px; border-radius: 10px; border: 1px solid #383838; background: #121212; padding: 3px;">'
    )
hero_visual_items += (
    f'<div class="hero-visual-caption">'
    f'<div style="display:flex; align-items:center; gap:5px; color:#EE4D2D !important; font-weight:800; margin-bottom:2px;">{SHOPEE_CART_SVG}<span>VISÃO ANALÍTICA</span></div>'
    f'<div>Cluster &amp; Modal</div>'
    f'</div>'
)

hero_html = (
    '<div class="hero-banner-card">'
    '<div style="display: flex; align-items: center; justify-content: space-between; gap: 18px; flex-wrap: wrap;">'
    '<div style="flex: 1 1 420px;">'
    '<div style="display: flex; align-items: center; gap: 8px; margin-bottom: 6px;">'
    f'{SHOPEE_BAG_SVG}'
    '<span style="font-size: 0.85rem; font-weight: 700; color: #EE4D2D !important; letter-spacing: 0.6px;">SHOPEE LOGISTICS • ANÁLISE POR REGIÃO E MODAL</span>'
    '</div>'
    '<h1 style="margin: 0; font-weight: 800; letter-spacing: -0.5px; font-size: 2.0rem; line-height: 1.15;">'
    'ROTAS PLANEJADAS <span style="color: #EE4D2D;">vs. DRIVERS DISPONÍVEIS</span>'
    '</h1>'
    '<p style="margin: 8px 0 0 0; color: #AAAAAA !important; font-size: 0.92rem;">'
    'Visão 1: rotas por Cluster (Coluna Y) e modal planejado (Coluna AF) • Visão 2: drivers disponíveis por Cluster e tipo de veículo'
    '</p>'
    '</div>'
    f'<div class="hero-visual-box">{hero_visual_items}</div>'
    '</div>'
    '</div>'
)
st.markdown(hero_html, unsafe_allow_html=True)

col1, col2 = st.columns(2, gap="large")
with col1:
    arq_atrib = st.file_uploader("1️⃣ Pasta ZIP — Base de Rotas (br_assignment_task.zip)", type=["zip"])
with col2:
    arq_disp = st.file_uploader("2️⃣ Arquivo — Drivers Disponíveis (work_preference_result.xlsx ou .zip)", type=["xlsx", "zip"])

st.markdown('</div>', unsafe_allow_html=True)

# ==============================================================================
# PROCESSAMENTO INDEPENDENTE: VISÃO 1 (ROTAS Y + AF) & VISÃO 2 (DRIVERS)
# ==============================================================================
if arq_atrib and arq_disp:
    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)
    if st.button("🚀 GERAR VISÕES POR REGIÃO E MODAL", type="primary", use_container_width=True):
        with st.spinner("Processando rotas (Colunas Y e AF) e disponibilidade de drivers..."):
            try:
                with tempfile.TemporaryDirectory() as tmpdir:
                    dir_atrib = os.path.join(tmpdir, "atrib")
                    dir_disp = os.path.join(tmpdir, "disp")
                    os.makedirs(dir_atrib, exist_ok=True)
                    os.makedirs(dir_disp, exist_ok=True)

                    with zipfile.ZipFile(arq_atrib, 'r') as z1:
                        z1.extractall(dir_atrib)

                    csv_files = list(Path(dir_atrib).rglob("*.csv"))
                    if not csv_files:
                        raise FileNotFoundError("Nenhum arquivo .csv encontrado dentro do ZIP de rotas.")

                    df_sample = pd.read_csv(csv_files[0], sep=separador, nrows=1, dtype=str)
                    cols_csv = list(df_sample.columns)

                    col_id_resolvida = resolver_coluna_por_nome_ou_letra(cols_csv, col_id_rota, None)
                    col_cluster_resolvida = resolver_coluna_por_nome_ou_letra(cols_csv, col_cluster_y, "Y")
                    col_modal_resolvida = resolver_coluna_por_nome_ou_letra(cols_csv, col_modal_af, "AF")

                    if arq_disp.name.lower().endswith(".zip"):
                        with zipfile.ZipFile(arq_disp, 'r') as z2:
                            z2.extractall(dir_disp)
                        arquivos_xlsx = list(Path(dir_disp).rglob("*.xlsx"))
                        if not arquivos_xlsx:
                            raise FileNotFoundError("Nenhum arquivo .xlsx encontrado dentro do ZIP de drivers disponíveis.")
                        df_drivers_tratado = pd.concat(
                            [processar_disponibilidade_xlsx(p, modo_contagem_drivers) for p in arquivos_xlsx],
                            ignore_index=True
                        )
                        if modo_contagem_drivers == "Drivers Únicos no Período":
                            df_drivers_tratado = (
                                df_drivers_tratado.groupby(["Cluster", "Modal"], as_index=False)["Qtd_Drivers_Disponiveis"].sum()
                            )
                        else:
                            df_drivers_tratado = (
                                df_drivers_tratado.groupby(["Cluster", "Modal"], as_index=False)
                                .agg(
                                    Qtd_Drivers_Disponiveis=("Qtd_Drivers_Disponiveis", "sum"),
                                    Drivers_Unicos=("Drivers_Unicos", "sum")
                                )
                            )
                    else:
                        df_drivers_tratado = processar_disponibilidade_xlsx(arq_disp, modo_contagem_drivers)

                    db_path = os.path.join(tmpdir, "visoes.duckdb")
                    con = duckdb.connect(database=db_path)
                    con.register("tbl_drivers_disp", df_drivers_tratado)

                    path_atrib_glob = os.path.join(dir_atrib, "**", "*.csv")
                    expr_modal_limpo = normalizar_modal_expr(f'CAST("{col_modal_resolvida}" AS VARCHAR)')

                    query_rotas = f"""
                    WITH base_rotas AS (
                        SELECT 
                            "{col_id_resolvida}" AS task_id,
                            UPPER(TRIM(CAST("{col_cluster_resolvida}" AS VARCHAR))) AS cluster,
                            {expr_modal_limpo} AS modal
                        FROM read_csv_auto('{path_atrib_glob}', delim='{separador}', all_varchar=True)
                        WHERE "{col_cluster_resolvida}" IS NOT NULL
                          AND TRIM(CAST("{col_cluster_resolvida}" AS VARCHAR)) <> ''
                          AND UPPER(TRIM(CAST("{col_cluster_resolvida}" AS VARCHAR))) NOT IN ('NAN', 'NONE', 'NULL')
                    )
                    SELECT 
                        cluster AS Cluster,
                        modal AS Modal,
                        COUNT(DISTINCT task_id) AS Qtd_Rotas
                    FROM base_rotas
                    GROUP BY 1, 2
                    ORDER BY Cluster ASC, Qtd_Rotas DESC;
                    """

                    df_rotas_det = con.execute(query_rotas).df()
                    df_drivers_det = con.execute("""
                        SELECT *
                        FROM tbl_drivers_disp
                        ORDER BY Cluster ASC, Qtd_Drivers_Disponiveis DESC;
                    """).df()
                    con.close()

                    if not df_rotas_det.empty:
                        tot_por_cluster = df_rotas_det.groupby("Cluster")["Qtd_Rotas"].transform("sum")
                        df_rotas_det["Share_Modal_No_Cluster_Pct"] = np.where(
                            tot_por_cluster > 0,
                            np.round((df_rotas_det["Qtd_Rotas"] / tot_por_cluster) * 100.0, 1),
                            0.0
                        )

                    if not df_drivers_det.empty:
                        tot_drv_cluster = df_drivers_det.groupby("Cluster")["Qtd_Drivers_Disponiveis"].transform("sum")
                        df_drivers_det["Share_Veiculo_No_Cluster_Pct"] = np.where(
                            tot_drv_cluster > 0,
                            np.round((df_drivers_det["Qtd_Drivers_Disponiveis"] / tot_drv_cluster) * 100.0, 1),
                            0.0
                        )

                st.session_state["df_rotas_det"] = df_rotas_det
                st.session_state["df_drivers_det"] = df_drivers_det
                st.session_state["modo_contagem_drivers"] = modo_contagem_drivers

            except Exception as e:
                st.error(f"❌ Erro ao processar os arquivos. Detalhe técnico: {e}")

# ==============================================================================
# EXIBIÇÃO DAS DUAS VISÕES ANALÍTICAS INDEPENDENTES
# ==============================================================================
if "df_rotas_det" in st.session_state and "df_drivers_det" in st.session_state:
    df_r = st.session_state["df_rotas_det"].copy()
    df_d = st.session_state["df_drivers_det"].copy()
    modo_drv_atual = st.session_state.get("modo_contagem_drivers", modo_contagem_drivers)

    st.markdown('<div class="section-banner">🎯 Filtros Analíticos &amp; Exportação</div>', unsafe_allow_html=True)

    clusters_all = sorted(
        set(df_r["Cluster"].dropna().unique().tolist()) | set(df_d["Cluster"].dropna().unique().tolist())
    )
    modais_all = sorted(
        set(df_r["Modal"].dropna().unique().tolist()) | set(df_d["Modal"].dropna().unique().tolist())
    )

    f1, f2, f3 = st.columns([2.2, 2.2, 2.0], gap="medium")
    with f1:
        filtro_cluster = st.selectbox("Cluster / Região", ["TODOS"] + clusters_all)
    with f2:
        filtro_modal = st.selectbox("Modal / Tipo de Veículo", ["TODOS"] + modais_all)
    with f3:
        st.markdown("<div style='padding-top: 26px;'></div>", unsafe_allow_html=True)

    df_r_filt = df_r.copy()
    df_d_filt = df_d.copy()
    if filtro_cluster != "TODOS":
        df_r_filt = df_r_filt[df_r_filt["Cluster"] == filtro_cluster]
        df_d_filt = df_d_filt[df_d_filt["Cluster"] == filtro_cluster]
    if filtro_modal != "TODOS":
        df_r_filt = df_r_filt[df_r_filt["Modal"] == filtro_modal]
        df_d_filt = df_d_filt[df_d_filt["Modal"] == filtro_modal]

    with f3:
        pdf_bytes = gerar_pdf_visoes(df_r_filt, df_d_filt, filtro_cluster, filtro_modal, modo_drv_atual)
        st.download_button(
            label="📄 EXPORTAR RELATÓRIO PDF",
            data=pdf_bytes,
            file_name="analise_regiao_e_modal_rotas_vs_drivers.pdf",
            mime="application/pdf",
            type="primary",
            use_container_width=True
        )

    gif_spotlight_html = (
        f'<img src="{gif_entregador}" class="float-delayed" title="Operação de rotas e frota" '
        f'style="max-height: 60px; border-radius: 10px; border: 1.5px solid #EE4D2D; background: #121212; padding: 2px;">'
        if gif_entregador else ''
    )
    spotlight_html = (
        '<div class="dashboard-spotlight-card">'
        '<div class="spotlight-text-group">'
        f'<div class="spotlight-badge-pill">{SHOPEE_CART_SVG}</div>'
        '<div>'
        '<div class="spotlight-title">Visões Analíticas por Cluster e Modal</div>'
        '<div class="spotlight-sub">1) Rotas por Cluster (Coluna Y) e modal planejado (Coluna AF) • 2) Drivers disponíveis por Cluster e tipo de veículo</div>'
        '</div>'
        '</div>'
        '<div class="spotlight-media-group">'
        f'{gif_spotlight_html}'
        '</div>'
        '</div>'
    )
    st.markdown(spotlight_html, unsafe_allow_html=True)

    tot_r = int(df_r_filt["Qtd_Rotas"].sum()) if not df_r_filt.empty else 0
    tot_c_r = int(df_r_filt["Cluster"].nunique()) if not df_r_filt.empty else 0
    tot_d = int(df_d_filt["Qtd_Drivers_Disponiveis"].sum()) if not df_d_filt.empty else 0
    tot_c_d = int(df_d_filt["Cluster"].nunique()) if not df_d_filt.empty else 0

    k1, k2, k3, k4 = st.columns(4, gap="medium")
    with k1:
        st.markdown(
            '<div class="metric-card-gerencial">'
            '<div style="font-size: 0.74rem; color: #AAAAAA !important; font-weight: 700;">ROTAS (COLUNA Y &amp; AF)</div>'
            f'<div class="metric-num" style="color: #EE4D2D !important;">{tot_r:,}</div>'
            '</div>'.replace(",", "."),
            unsafe_allow_html=True
        )
    with k2:
        st.markdown(
            '<div class="metric-card-gerencial" style="animation-delay: 0.1s;">'
            '<div style="font-size: 0.74rem; color: #AAAAAA !important; font-weight: 700;">CLUSTERS COM ROTAS</div>'
            f'<div class="metric-num" style="color: #FFB74D !important;">{tot_c_r:,}</div>'
            '</div>'.replace(",", "."),
            unsafe_allow_html=True
        )
    with k3:
        st.markdown(
            '<div class="metric-card-gerencial" style="animation-delay: 0.2s;">'
            '<div style="font-size: 0.74rem; color: #AAAAAA !important; font-weight: 700;">DRIVERS DISPONÍVEIS</div>'
            f'<div class="metric-num" style="color: #00E676 !important;">{tot_d:,}</div>'
            '</div>'.replace(",", "."),
            unsafe_allow_html=True
        )
    with k4:
        st.markdown(
            '<div class="metric-card-gerencial" style="animation-delay: 0.3s;">'
            '<div style="font-size: 0.74rem; color: #AAAAAA !important; font-weight: 700;">CLUSTERS COM DRIVERS</div>'
            f'<div class="metric-num" style="color: #64B5F6 !important;">{tot_c_d:,}</div>'
            '</div>'.replace(",", "."),
            unsafe_allow_html=True
        )

    # ==========================================================================
    # VISÃO 1: ROTAS POR CLUSTER (COLUNA Y) E MODAL PLANEJADO (COLUNA AF)
    # ==========================================================================
    st.markdown('<div class="section-banner">📦 Visão 1 — Quantidade de Rotas por Cluster (Coluna Y) e Modal Planejado (Coluna AF)</div>', unsafe_allow_html=True)

    if not df_r_filt.empty:
        v1_left, v1_right = st.columns([1.2, 1.4], gap="large")
        with v1_left:
            pivot_rotas = df_r_filt.pivot_table(
                index="Cluster",
                columns="Modal",
                values="Qtd_Rotas",
                aggfunc="sum",
                fill_value=0
            )
            pivot_rotas["Total Rotas"] = pivot_rotas.sum(axis=1)
            pivot_rotas = pivot_rotas.sort_values("Total Rotas", ascending=False)

            fig_r, ax_r = plt.subplots(figsize=(6.8, 4.4))
            fig_r.patch.set_facecolor("#1A1A1A")
            ax_r.set_facecolor("#1A1A1A")

            top_pivot_r = pivot_rotas.drop(columns=["Total Rotas"]).head(10)
            top_pivot_r.plot(kind="barh", stacked=True, ax=ax_r, width=0.62)
            ax_r.invert_yaxis()
            ax_r.set_title("Rotas por Cluster e Modal Planejado (Top 10)", color="#FFFFFF", fontsize=10.5, fontweight="bold")
            ax_r.set_xlabel("Quantidade de Rotas", color="#CCCCCC", fontsize=8.8)
            ax_r.tick_params(colors="#EEEEEE", labelsize=8.2)
            ax_r.legend(title="Modal (AF)", facecolor="#141414", edgecolor="#333333", labelcolor="#EEEEEE", fontsize=7.5, title_fontsize=8)
            for s in ["top", "right"]:
                ax_r.spines[s].set_visible(False)
            for s in ["bottom", "left"]:
                ax_r.spines[s].set_color("#3D3D3D")
            plt.tight_layout()
            st.pyplot(fig_r, use_container_width=True)
            plt.close(fig_r)

        with v1_right:
            st.markdown("**Matriz Analítica — Rotas por Cluster e Modal Planejado**")
            pivot_display_r = pivot_rotas.reset_index()
            st.dataframe(pivot_display_r, use_container_width=True, hide_index=True, height=345)

        with st.expander("📋 Detalhamento por Cluster + Modal Planejado (com % no Cluster)", expanded=False):
            st.dataframe(
                df_r_filt.sort_values(["Cluster", "Qtd_Rotas"], ascending=[True, False]),
                use_container_width=True,
                hide_index=True
            )
    else:
        st.info("Nenhuma rota encontrada para o filtro selecionado.")

    # ==========================================================================
    # VISÃO 2: DRIVERS DISPONÍVEIS POR CLUSTER E TIPO DE VEÍCULO (PLANILHA DRIVERS)
    # ==========================================================================
    st.markdown('<div class="section-banner">🚚 Visão 2 — Drivers Disponíveis por Cluster e Tipo de Veículo (Base de Drivers Disponíveis)</div>', unsafe_allow_html=True)

    if not df_d_filt.empty:
        v2_left, v2_right = st.columns([1.2, 1.4], gap="large")
        with v2_left:
            pivot_drivers = df_d_filt.pivot_table(
                index="Cluster",
                columns="Modal",
                values="Qtd_Drivers_Disponiveis",
                aggfunc="sum",
                fill_value=0
            )
            pivot_drivers["Total Drivers"] = pivot_drivers.sum(axis=1)
            pivot_drivers = pivot_drivers.sort_values("Total Drivers", ascending=False)

            fig_d, ax_d = plt.subplots(figsize=(6.8, 4.4))
            fig_d.patch.set_facecolor("#1A1A1A")
            ax_d.set_facecolor("#1A1A1A")

            top_pivot_d = pivot_drivers.drop(columns=["Total Drivers"]).head(10)
            top_pivot_d.plot(kind="barh", stacked=True, ax=ax_d, width=0.62)
            ax_d.invert_yaxis()
            ax_d.set_title("Drivers Disponíveis por Cluster e Veículo (Top 10)", color="#FFFFFF", fontsize=10.5, fontweight="bold")
            ax_d.set_xlabel("Quantidade de Drivers Disponíveis", color="#CCCCCC", fontsize=8.8)
            ax_d.tick_params(colors="#EEEEEE", labelsize=8.2)
            ax_d.legend(title="Tipo de Veículo", facecolor="#141414", edgecolor="#333333", labelcolor="#EEEEEE", fontsize=7.5, title_fontsize=8)
            for s in ["top", "right"]:
                ax_d.spines[s].set_visible(False)
            for s in ["bottom", "left"]:
                ax_d.spines[s].set_color("#3D3D3D")
            plt.tight_layout()
            st.pyplot(fig_d, use_container_width=True)
            plt.close(fig_d)

        with v2_right:
            st.markdown("**Matriz Analítica — Drivers Disponíveis por Cluster (Fiorino, Passeio, etc.)**")
            pivot_display_d = pivot_drivers.reset_index()
            st.dataframe(pivot_display_d, use_container_width=True, hide_index=True, height=345)

        with st.expander("📋 Detalhamento por Cluster + Tipo de Veículo (com % no Cluster)", expanded=False):
            st.dataframe(
                df_d_filt.sort_values(["Cluster", "Qtd_Drivers_Disponiveis"], ascending=[True, False]),
                use_container_width=True,
                hide_index=True
            )
    else:
        st.info("Nenhum driver disponível encontrado na planilha para o filtro selecionado.")

    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)
    excel_path = os.path.join(tempfile.gettempdir(), "visoes_cluster_modal_rotas_e_drivers.xlsx")
    with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:
        df_r_filt.to_excel(writer, sheet_name="Rotas_Cluster_Modal_AF", index=False)
        df_d_filt.to_excel(writer, sheet_name="Drivers_Disp_Cluster_Modal", index=False)
    with open(excel_path, "rb") as f:
        st.download_button(
            label="📥 BAIXAR AMBAS AS VISÕES EM EXCEL (.XLSX)",
            data=f,
            file_name="visoes_cluster_modal_rotas_e_drivers.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            type="secondary"
        )
