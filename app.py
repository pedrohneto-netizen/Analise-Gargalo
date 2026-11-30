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

# Configuração da página
st.set_page_config(
    page_title="Confronto Logístico | Rotas vs Frota",
    page_icon="Formula 1_2.jpg" if Path("Formula 1_2.jpg").exists() else "🚚",
    layout="wide"
)

# ==============================================================================
# CSS CUSTOMIZADO (IDENTIDADE VISUAL DARK / SHOPEE NEON + ANIMAÇÕES)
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
        box-shadow: 4px 0 20px rgba(238, 77, 45, 0.25) !important;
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
    }

    label, p, span, h1, h2, h3, h4 {
        color: #EEEEEE !important;
    }

    /* ==========================================================================
       ANIMAÇÕES DE ENTRADA FLUTUANTE E FLUTUAÇÃO CONTÍNUA
       ========================================================================== */
    @keyframes floatIdle {
        0%, 100% {
            transform: translateY(0px) rotate(0deg);
        }
        50% {
            transform: translateY(-7px) rotate(0.6deg);
        }
    }

    @keyframes floatCardEntrance {
        0% {
            opacity: 0;
            transform: translateY(26px) scale(0.97);
            filter: blur(3px);
        }
        100% {
            opacity: 1;
            transform: translateY(0px) scale(1);
            filter: blur(0px);
        }
    }

    @keyframes introSplashFadeOut {
        0% {
            opacity: 1;
            visibility: visible;
            backdrop-filter: blur(10px);
        }
        78% {
            opacity: 1;
            visibility: visible;
            backdrop-filter: blur(10px);
        }
        100% {
            opacity: 0;
            visibility: hidden;
            pointer-events: none;
            backdrop-filter: blur(0px);
        }
    }

    @keyframes introBoxFloatIn {
        0% {
            opacity: 0;
            transform: translateY(34px) scale(0.93);
        }
        20% {
            opacity: 1;
            transform: translateY(0px) scale(1);
        }
        80% {
            opacity: 1;
            transform: translateY(-6px) scale(1);
        }
        100% {
            opacity: 0;
            transform: translateY(-22px) scale(0.97);
        }
    }

    @keyframes pulseGlow {
        0%, 100% {
            box-shadow: 0 0 14px rgba(238, 77, 45, 0.30);
        }
        50% {
            box-shadow: 0 0 26px rgba(255, 87, 34, 0.58);
        }
    }

    .intro-floating-overlay {
        position: fixed;
        inset: 0;
        z-index: 999999;
        background: radial-gradient(circle at 50% 45%, rgba(38, 12, 6, 0.94) 0%, rgba(12, 12, 12, 0.98) 100%);
        display: flex;
        align-items: center;
        justify-content: center;
        animation: introSplashFadeOut 3.4s cubic-bezier(0.22, 1, 0.36, 1) forwards;
    }

    .intro-floating-card {
        background: linear-gradient(145deg, #1E1E1E 0%, #141414 100%);
        border: 2px solid #EE4D2D;
        border-radius: 22px;
        padding: 34px 42px;
        text-align: center;
        max-width: 540px;
        width: 90%;
        box-shadow: 0 20px 50px rgba(0, 0, 0, 0.75), 0 0 32px rgba(238, 77, 45, 0.45);
        animation: introBoxFloatIn 3.4s cubic-bezier(0.22, 1, 0.36, 1) forwards;
    }

    .intro-sprites {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 24px;
        margin: 18px 0 14px 0;
    }

    .float-slow {
        animation: floatIdle 3.4s ease-in-out infinite;
    }

    .float-delayed {
        animation: floatIdle 3.4s ease-in-out 1.2s infinite;
    }

    .floating-stage {
        animation: floatCardEntrance 0.85s cubic-bezier(0.22, 1, 0.36, 1) both;
    }

    .sidebar-neon-card {
        background: linear-gradient(145deg, #1E1E1E 0%, #151211 100%);
        border: 1px solid var(--shopee-orange);
        border-radius: 14px;
        padding: 16px 12px;
        margin-bottom: 16px;
        text-align: center;
        animation: floatCardEntrance 0.75s ease-out both, pulseGlow 4s ease-in-out infinite;
    }

    .shopee-brand-row {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 8px;
        margin-bottom: 10px;
    }

    .shopee-brand-text {
        font-size: 1.25rem;
        font-weight: 800;
        color: #EE4D2D !important;
        letter-spacing: -0.3px;
    }

    .sidebar-title {
        color: #FFFFFF !important;
        font-weight: 800;
        font-size: 0.98rem;
        letter-spacing: 0.4px;
    }

    .sidebar-badge-prod {
        background: linear-gradient(90deg, #00C853 0%, #00E676 100%);
        color: #121212 !important;
        font-size: 0.70rem;
        font-weight: 800;
        padding: 3px 10px;
        border-radius: 6px;
        display: inline-block;
        margin-top: 6px;
        box-shadow: 0 0 8px rgba(0, 230, 118, 0.35);
    }

    .shopito-showcase {
        background: #1A1A1A;
        border: 1px solid #2E2E2E;
        border-radius: 12px;
        padding: 12px;
        margin-top: 14px;
        text-align: center;
        animation: floatCardEntrance 0.95s ease-out both;
    }

    .shopito-caption {
        font-size: 0.74rem;
        color: #BBBBBB !important;
        margin-top: 8px;
        font-weight: 600;
    }

    .metric-card-gerencial {
        background: #1E1E1E;
        border: 1px solid #2D2D2D;
        border-radius: 12px;
        padding: 14px 16px;
        text-align: center;
        box-shadow: 0 4px 12px rgba(0,0,0,0.3);
        transition: transform 0.25s ease, border-color 0.25s ease, box-shadow 0.25s ease;
        animation: floatCardEntrance 0.7s ease-out both, floatIdle 4.2s ease-in-out infinite;
    }
    .metric-card-gerencial:hover {
        border-color: var(--shopee-orange);
        transform: translateY(-6px) !important;
        box-shadow: 0 10px 22px rgba(238, 77, 45, 0.25);
    }

    .metric-num {
        font-size: 1.65rem;
        font-weight: 800;
        margin-top: 4px;
    }

    .section-banner {
        background: linear-gradient(90deg, rgba(238,77,45,0.16) 0%, rgba(30,30,30,0.92) 70%);
        border-left: 4px solid #EE4D2D;
        border-radius: 8px;
        padding: 10px 14px;
        margin: 16px 0 12px 0;
        font-weight: 700;
        font-size: 1.02rem;
    }
</style>
""", unsafe_allow_html=True)

# ==============================================================================
# CARREGAMENTO DE IMAGENS EM CACHE (BASE64)
# ==============================================================================
@st.cache_data(show_spinner=False, max_entries=10, ttl=3600)
def get_base64_image_cached(image_filename):
    base_dir = Path(__file__).resolve().parent
    possible_paths = [
        base_dir / image_filename,
        Path(image_filename),
        base_dir / "assets" / image_filename,
        base_dir / "images" / image_filename,
        base_dir / "img" / image_filename,
    ]
    if base_dir.exists():
        for f in base_dir.iterdir():
            if f.is_file() and f.name.lower() == image_filename.lower():
                possible_paths.insert(0, f)

    for path in possible_paths:
        if path.exists():
            ext = path.suffix.lower().replace('.', '')
            mime = 'gif' if ext == 'gif' else ('png' if ext == 'png' else 'jpeg')
            with open(path, 'rb') as img_file:
                encoded = base64.b64encode(img_file.read()).decode('utf-8')
                return f"data:image/{mime};base64,{encoded}"
    return ''


img_formula1 = (
    get_base64_image_cached('Formula 1_2.jpg')
    or get_base64_image_cached('Formula 1.jpg')
)
img_shopito_confuso = (
    get_base64_image_cached('Shopito Notebook - Confuso_2.png')
    or get_base64_image_cached('Shopito Notebook - Confuso.png')
    or img_formula1
)
img_shopito_entregador = (
    img_formula1
    or get_base64_image_cached('GIF-21-entregador_2.jpg')
    or get_base64_image_cached('GIF-21-entregador.jpg')
)

SHOPEE_BAG_SVG = (
    '<svg width="28" height="30" viewBox="0 0 28 30" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<path d="M8.5 7.5C8.5 4.46243 10.9624 2 14 2C17.0376 2 19.5 4.46243 19.5 7.5" stroke="#EE4D2D" stroke-width="2.4" stroke-linecap="round"/>'
    '<path d="M3 8.5C3 7.94772 3.44772 7.5 4 7.5H24C24.5523 7.5 25 7.94772 25 8.5L23.6 25.8C23.52 26.8 22.68 27.57 21.68 27.57H6.32C5.32 27.57 4.48 26.8 4.4 25.8L3 8.5Z" fill="#EE4D2D"/>'
    '<path d="M16.8 13.6C16.8 12.2 15.6 11.4 14.1 11.4C12.5 11.4 11.3 12.3 11.3 13.7C11.3 15.1 12.6 15.8 14.2 16.4C15.9 17.0 17.2 17.9 17.2 19.8C17.2 21.7 15.6 22.9 13.7 22.9C11.7 22.9 10.3 21.8 10.1 20.1" stroke="#FFFFFF" stroke-width="2.1" stroke-linecap="round"/>'
    '</svg>'
)

# ==============================================================================
# INTRODUÇÃO FLUTUANTE AO ACESSAR O SITE (RODA UMA VEZ POR SESSÃO)
# ==============================================================================
if "intro_exibida" not in st.session_state:
    st.session_state["intro_exibida"] = True
    intro_f1_tag = (
        f'<img src="{img_formula1}" class="float-slow" '
        f'style="max-height: 122px; border-radius: 14px; border: 2px solid #EE4D2D; background: #121212; padding: 4px;">'
        if img_formula1 else ''
    )
    intro_confuso_tag = (
        f'<img src="{img_shopito_confuso}" class="float-delayed" '
        f'style="max-height: 112px; border-radius: 12px; background: #121212; padding: 4px; border: 1px solid #333333;">'
        if img_shopito_confuso and img_shopito_confuso != img_formula1 else ''
    )
    intro_html = (
        '<div class="intro-floating-overlay">'
        '<div class="intro-floating-card">'
        f'<div class="shopee-brand-row">{SHOPEE_BAG_SVG}<span class="shopee-brand-text">Shopee Logistics</span></div>'
        '<div style="font-size: 1.35rem; font-weight: 800; color: #FFFFFF !important; margin-top: 6px;">'
        'CONFRONTO DE <span style="color: #EE4D2D !important;">ROTAS &amp; FROTA</span>'
        '</div>'
        '<div style="font-size: 0.86rem; color: #CCCCCC !important; margin-top: 6px;">'
        'Acelerando a análise de capacidade, gargalos e frota...'
        '</div>'
        f'<div class="intro-sprites">{intro_f1_tag}{intro_confuso_tag}</div>'
        '<div class="sidebar-badge-prod">INICIANDO PAINEL FLUTUANTE</div>'
        '</div>'
        '</div>'
    )
    st.markdown(intro_html, unsafe_allow_html=True)

# ==============================================================================
# TRATAMENTO DA PLANILHA DE DISPONIBILIDADE (WORK PREFERENCE XLSX)
# ==============================================================================
def processar_disponibilidade_xlsx(caminho_xlsx):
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
    modal_series = df_exploded['Vehicle Type'].astype(str).str.strip().str.upper()
    df_exploded['modal'] = np.where(
        modal_series.isin(['', 'NAN', 'NONE', 'NÃO INFORMADO', 'NAO INFORMADO']),
        'Motorista Sinergia',
        modal_series
    )
    df_exploded['data_ref'] = pd.to_datetime(df_exploded['Data_Ref']).dt.strftime('%Y-%m-%d')
    
    df_exploded = df_exploded[df_exploded['cluster'] != '']
    return df_exploded[['Driver ID', 'data_ref', 'cluster', 'modal']]

# ==============================================================================
# GERADOR DE RELATÓRIO GERENCIAL EM PDF (PAISAGEM / EXECUTIVO)
# ==============================================================================
def gerar_pdf_gerencial(df_filtrado, df_res, visao_cruzamento, filtro_cluster, filtro_modal, filtro_status):
    buf = io.BytesIO()
    total_rotas = int(df_filtrado["Qtd_Rotas"].sum())
    col_oferta = "Motoristas_Disponiveis" if "Motoristas_Disponiveis" in df_filtrado.columns else "Diarias_Disponiveis_Periodo"
    total_oferta = int(df_filtrado[col_oferta].sum())
    saldo_geral = total_oferta - total_rotas

    gargalos_df = df_filtrado[df_filtrado["Deficit_Rotas"] > 0].sort_values("Deficit_Rotas", ascending=False)
    total_deficit = int(gargalos_df["Deficit_Rotas"].sum()) if not gargalos_df.empty else 0
    regioes_gargalo = int(gargalos_df["Cluster"].nunique()) if not gargalos_df.empty else 0
    cobertura_pct = (min(100.0, (total_oferta / total_rotas) * 100.0)) if total_rotas > 0 else 100.0

    with PdfPages(buf) as pdf:
        # Página 1: Resumo Executivo + Ranking de Gargalos
        fig = plt.figure(figsize=(11.69, 8.27))
        fig.patch.set_facecolor("#121212")

        ax_header = fig.add_axes([0.04, 0.84, 0.92, 0.12])
        ax_header.set_facecolor("#1A1A1A")
        ax_header.set_xticks([])
        ax_header.set_yticks([])
        for sp in ax_header.spines.values():
            sp.set_edgecolor("#EE4D2D")
            sp.set_linewidth(1.5)
        ax_header.text(0.02, 0.62, "SHOPEE LOGISTICS — RELATÓRIO GERENCIAL DE CAPACIDADE (ROTAS VS. FROTA)",
                       color="#FFFFFF", fontsize=14, fontweight="bold", va="center")
        ax_header.text(0.02, 0.24, f"Granularidade: {visao_cruzamento}  |  Filtros: Cluster={filtro_cluster}, Modal={filtro_modal}, Status={filtro_status}",
                       color="#BBBBBB", fontsize=9.5, va="center")

        kpis = [
            ("ROTAS NO PERÍODO", f"{total_rotas:,}".replace(",", "."), "#EE4D2D"),
            ("OFERTA DE FROTA", f"{total_oferta:,}".replace(",", "."), "#00E676"),
            ("SALDO LÍQUIDO", f"{saldo_geral:+,}".replace(",", "."), "#00E676" if saldo_geral >= 0 else "#FF5252"),
            ("ROTAS EM GARGALO", f"{total_deficit:,}".replace(",", "."), "#FF5252" if total_deficit > 0 else "#00E676"),
            ("REGIÕES C/ GARGALO", f"{regioes_gargalo} ({cobertura_pct:.0f}%)", "#FFB74D"),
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
            ax_k.text(0.5, 0.30, val, color=cor, fontsize=14.5, fontweight="bold", ha="center", va="center")

        # Gráfico de gargalos por Região (Cluster) + Modal (listas puras de str e float)
        ax_chart = fig.add_axes([0.05, 0.12, 0.44, 0.50])
        ax_chart.set_facecolor("#1A1A1A")
        if not gargalos_df.empty:
            top_g = gargalos_df.head(10)
            labels_pdf = [
                f"{str(c)} ({str(m)})"
                for c, m in zip(top_g["Cluster"].tolist(), top_g["Modal"].tolist())
            ][::-1]
            valores_pdf = [float(v) for v in top_g["Deficit_Rotas"].tolist()][::-1]

            ax_chart.barh(labels_pdf, valores_pdf, color="#EE4D2D", height=0.62)
            ax_chart.set_title("Top Gargalos — Rotas Sem Cobertura de Frota", color="#FFFFFF", fontsize=10.5, fontweight="bold", pad=10)
            ax_chart.set_xlabel("Déficit de Rotas", color="#CCCCCC", fontsize=9)
            ax_chart.tick_params(colors="#DDDDDD", labelsize=8)
            for spine in ["top", "right"]:
                ax_chart.spines[spine].set_visible(False)
            for spine in ["bottom", "left"]:
                ax_chart.spines[spine].set_color("#444444")
        else:
            ax_chart.text(0.5, 0.5, "Sem gargalos críticos no recorte selecionado.",
                          color="#00E676", fontsize=11, fontweight="bold", ha="center", va="center")
            ax_chart.set_xticks([])
            ax_chart.set_yticks([])

        # Tabela de gargalos prioritários à direita
        ax_tbl = fig.add_axes([0.52, 0.12, 0.44, 0.50])
        ax_tbl.set_facecolor("#1A1A1A")
        ax_tbl.axis("off")
        ax_tbl.text(0.0, 0.98, "Ranking de Gargalos por Região e Modal", color="#FFFFFF", fontsize=10.5, fontweight="bold", va="top")

        if not gargalos_df.empty:
            cols_show = ["Cluster", "Modal", "Qtd_Rotas", col_oferta, "Deficit_Rotas"]
            tbl_data = gargalos_df[cols_show].head(12).copy()
            tbl_data.columns = ["Cluster", "Modal", "Rotas", "Oferta", "Déficit"]
            rows_vals = [[str(x) for x in row] for row in tbl_data.values.tolist()]
            table = ax_tbl.table(
                cellText=rows_vals,
                colLabels=[str(c) for c in tbl_data.columns.tolist()],
                loc="upper left",
                bbox=[0.0, 0.04, 1.0, 0.88],
                cellLoc="center"
            )
            table.auto_set_font_size(False)
            table.set_fontsize(7.8)
            for (r, c), cell in table.get_celld().items():
                cell.set_edgecolor("#2F2F2F")
                if r == 0:
                    cell.set_facecolor("#EE4D2D")
                    cell.set_text_props(color="#FFFFFF", fontweight="bold")
                else:
                    cell.set_facecolor("#1E1E1E" if r % 2 == 1 else "#171717")
                    cell.set_text_props(color="#FF8A80" if c == 4 else "#EEEEEE", fontweight="bold" if c == 4 else "normal")
        else:
            ax_tbl.text(0.0, 0.82, "Nenhuma região/modal com déficit no filtro atual.", color="#00E676", fontsize=9.5)

        fig.text(0.04, 0.03, "Gerado automaticamente pelo Painel Gerencial de Confronto Logístico • Shopee Logistics",
                 color="#888888", fontsize=8)
        pdf.savefig(fig, facecolor=fig.get_facecolor())
        plt.close(fig)

        # Página 2: Consolidado Geral (Ordenado por Maior Déficit / Menor Saldo)
        fig2 = plt.figure(figsize=(11.69, 8.27))
        fig2.patch.set_facecolor("#121212")
        ax_t2 = fig2.add_axes([0.04, 0.08, 0.92, 0.86])
        ax_t2.set_facecolor("#121212")
        ax_t2.axis("off")
        ax_t2.text(0.0, 0.98, "CONSOLIDADO GERENCIAL — ROTAS VS. DISPONIBILIDADE (PRIORIZADO POR GARGALO)",
                   color="#FFFFFF", fontsize=12.5, fontweight="bold", va="top")

        base_cols = [c for c in ["Data", "Cluster", "Modal", "Qtd_Rotas", col_oferta, "Saldo_Frota", "Deficit_Rotas", "Cobertura_Pct", "Status"] if c in df_filtrado.columns]
        consolidado_pdf = df_filtrado.sort_values(["Deficit_Rotas", "Saldo_Frota"], ascending=[False, True])[base_cols].head(26).copy()
        if "Cobertura_Pct" in consolidado_pdf.columns:
            consolidado_pdf["Cobertura_Pct"] = [f"{float(x):.1f}%" for x in consolidado_pdf["Cobertura_Pct"].tolist()]
        rename_map = {
            "Qtd_Rotas": "Rotas",
            col_oferta: "Oferta",
            "Saldo_Frota": "Saldo",
            "Deficit_Rotas": "Déficit",
            "Cobertura_Pct": "Cobertura"
        }
        consolidado_pdf = consolidado_pdf.rename(columns=rename_map)
        rows_t2 = [[str(x) for x in row] for row in consolidado_pdf.values.tolist()]
        tbl2 = ax_t2.table(
            cellText=rows_t2,
            colLabels=[str(c) for c in consolidado_pdf.columns.tolist()],
            loc="upper left",
            bbox=[0.0, 0.02, 1.0, 0.90],
            cellLoc="center"
        )
        tbl2.auto_set_font_size(False)
        tbl2.set_fontsize(7.5)
        for (r, c), cell in tbl2.get_celld().items():
            cell.set_edgecolor("#2C2C2C")
            if r == 0:
                cell.set_facecolor("#EE4D2D")
                cell.set_text_props(color="#FFFFFF", fontweight="bold")
            else:
                cell.set_facecolor("#1E1E1E" if r % 2 == 1 else "#161616")
                cell.set_text_props(color="#EEEEEE")

        pdf.savefig(fig2, facecolor=fig2.get_facecolor())
        plt.close(fig2)

    buf.seek(0)
    return buf.getvalue()

# ==============================================================================
# BARRA LATERAL: BRANDING & PARÂMETROS
# ==============================================================================
with st.sidebar:
    f1_sidebar_html = (
        f'<img src="{img_formula1}" class="float-slow" '
        f'style="max-width: 138px; border-radius: 12px; border: 1px solid #EE4D2D; background: #121212; padding: 4px; margin: 4px auto 8px auto; display: block;">'
        if img_formula1 else ''
    )
    sidebar_card_html = (
        '<div class="sidebar-neon-card">'
        f'<div class="shopee-brand-row">{SHOPEE_BAG_SVG}<span class="shopee-brand-text">Shopee</span></div>'
        f'{f1_sidebar_html}'
        '<div class="sidebar-title">CONFRONTO LOGÍSTICO</div>'
        '<div class="sidebar-badge-prod">VISÃO GERENCIAL ATIVA</div>'
        '</div>'
    )
    st.markdown(sidebar_card_html, unsafe_allow_html=True)

    st.markdown("### ⚙️ Parâmetros de Cruzamento")
    visao_cruzamento = st.radio(
        "Granularidade",
        options=["Consolidado (Período Total)", "Diário (Data + Cluster + Modal)"],
        index=0
    )

    regra_modal = st.radio(
        "Modal na Atribuição",
        options=["Veículo Executado (fallback Planejado)", "Apenas Veículo Planejado"],
        index=0,
        help="Usa 'Vehicle Type' e, se vazio, 'Planned Vehicle Type'. Sem modal vira 'Motorista Sinergia'."
    )

    with st.expander("🔧 Mapeamento Avançado (Colunas)", expanded=False):
        separador = st.selectbox("Separador CSV", options=[",", ";", "	", "|"], index=0)
        col_id_rota = st.text_input("ID da Rota", value="Task ID")
        col_cluster_atrib = st.text_input("Cluster", value="Cluster")
        col_modal_atrib = st.text_input("Veículo Executado", value="Vehicle Type")
        col_modal_plan = st.text_input("Veículo Planejado", value="Planned Vehicle Type")
        col_data_atrib = st.text_input("Data de Entrega", value="Delivery Date")

    if img_shopito_entregador:
        entregador_sidebar_html = (
            '<div class="shopito-showcase">'
            f'<img src="{img_shopito_entregador}" class="float-delayed" style="max-width: 135px; border-radius: 10px; border: 1px solid #EE4D2D; background: #121212;">'
            '<div class="shopito-caption">Piloto &amp; Frota SPX</div>'
            '</div>'
        )
        st.markdown(entregador_sidebar_html, unsafe_allow_html=True)

# ==============================================================================
# CABEÇALHO PRINCIPAL & UPLOAD DOS ARQUIVOS (PALCO FLUTUANTE)
# ==============================================================================
st.markdown('<div class="floating-stage">', unsafe_allow_html=True)

col_titulo, col_masc = st.columns([6, 1.5])
with col_titulo:
    header_html = (
        '<div style="border-bottom: 2px solid #EE4D2D; padding-bottom: 12px; margin-bottom: 22px;">'
        '<div style="display: flex; align-items: center; gap: 10px; margin-bottom: 4px;">'
        f'{SHOPEE_BAG_SVG}'
        '<span style="font-size: 0.9rem; font-weight: 700; color: #EE4D2D !important; letter-spacing: 0.6px;">SHOPEE LOGISTICS • VISÃO GERENCIAL</span>'
        '</div>'
        '<h1 style="margin: 0; font-weight: 800; letter-spacing: -0.5px;">'
        'CONFRONTO DE <span style="color: #EE4D2D;">ROTAS vs. DISPONIBILIDADE</span>'
        '</h1>'
        '<p style="margin: 6px 0 0 0; color: #AAAAAA !important; font-size: 0.92rem;">'
        'Diagnóstico executivo de capacidade, gargalos por região/modal e exportação em PDF para gestão'
        '</p>'
        '</div>'
    )
    st.markdown(header_html, unsafe_allow_html=True)

with col_masc:
    masc_html = ""
    if img_formula1:
        masc_html += (
            f'<img src="{img_formula1}" class="float-slow" title="Acelerando na análise de frota..." '
            f'style="max-height: 76px; border-radius: 10px; border: 1.5px solid #EE4D2D; padding: 2px; background: #121212;">'
        )
    if img_shopito_confuso and img_shopito_confuso != img_formula1:
        masc_html += (
            f'<img src="{img_shopito_confuso}" class="float-delayed" title="Analisando gargalos..." '
            f'style="max-height: 72px; border-radius: 10px; border: 1px solid #2E2E2E; padding: 2px; background: #121212;">'
        )
    if masc_html:
        st.markdown(
            f'<div style="display: flex; align-items: center; justify-content: flex-end; gap: 8px; padding-top: 12px;">{masc_html}</div>',
            unsafe_allow_html=True
        )

col1, col2 = st.columns(2)
with col1:
    arq_atrib = st.file_uploader("1️⃣ Pasta ZIP — Atribuição de Entrega (br_assignment_task.zip)", type=["zip"])
with col2:
    arq_disp = st.file_uploader("2️⃣ Arquivo — Disponibilidade (work_preference_result.xlsx ou .zip)", type=["xlsx", "zip"])

st.markdown('</div>', unsafe_allow_html=True)

# ==============================================================================
# PROCESSAMENTO ANALÍTICO VIA DUCKDB
# ==============================================================================
if arq_atrib and arq_disp:
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("🚀 EXECUTAR CONFRONTO GERENCIAL", type="primary", use_container_width=True):
        with st.spinner("Extraindo bases, padronizando modais e calculando gargalos via DuckDB..."):
            try:
                with tempfile.TemporaryDirectory() as tmpdir:
                    dir_atrib = os.path.join(tmpdir, "atrib")
                    dir_disp = os.path.join(tmpdir, "disp")
                    os.makedirs(dir_atrib, exist_ok=True)
                    os.makedirs(dir_disp, exist_ok=True)

                    with zipfile.ZipFile(arq_atrib, 'r') as z1:
                        z1.extractall(dir_atrib)
                    path_atrib_glob = os.path.join(dir_atrib, "**", "*.csv")

                    if arq_disp.name.lower().endswith(".zip"):
                        with zipfile.ZipFile(arq_disp, 'r') as z2:
                            z2.extractall(dir_disp)
                        arquivos_xlsx = list(Path(dir_disp).rglob("*.xlsx"))
                        if not arquivos_xlsx:
                            raise FileNotFoundError("Nenhum arquivo .xlsx encontrado dentro do ZIP de disponibilidade.")
                        df_disp_tratado = pd.concat([processar_disponibilidade_xlsx(p) for p in arquivos_xlsx], ignore_index=True)
                    else:
                        df_disp_tratado = processar_disponibilidade_xlsx(arq_disp)

                    db_path = os.path.join(tmpdir, "confronto.duckdb")
                    con = duckdb.connect(database=db_path)
                    con.register("tbl_disponibilidade", df_disp_tratado)

                    if regra_modal == "Veículo Executado (fallback Planejado)":
                        expr_modal_bruto = f"""COALESCE(NULLIF(TRIM(CAST("{col_modal_atrib}" AS VARCHAR)), ''), TRIM(CAST("{col_modal_plan}" AS VARCHAR)), 'Motorista Sinergia')"""
                    else:
                        expr_modal_bruto = f"""COALESCE(NULLIF(TRIM(CAST("{col_modal_plan}" AS VARCHAR)), ''), 'Motorista Sinergia')"""

                    expr_modal_limpo = f"""
                        CASE 
                            WHEN UPPER(TRIM(REPLACE(REPLACE({expr_modal_bruto}, 'ZOF-', ''), '-AR', ''))) IN ('', 'NAN', 'NONE', 'NÃO INFORMADO', 'NAO INFORMADO', 'MOTORISTA SINERGIA')
                            THEN 'Motorista Sinergia'
                            ELSE UPPER(TRIM(REPLACE(REPLACE({expr_modal_bruto}, 'ZOF-', ''), '-AR', '')))
                        END
                    """

                    expr_data_iso = f"""
                        COALESCE(
                            STRFTIME(TRY_STRPTIME(SUBSTR(TRIM(CAST("{col_data_atrib}" AS VARCHAR)), 1, 10), '%d-%m-%Y'), '%Y-%m-%d'),
                            SUBSTR(TRIM(CAST("{col_data_atrib}" AS VARCHAR)), 1, 10)
                        )
                    """

                    if visao_cruzamento == "Diário (Data + Cluster + Modal)":
                        query = f"""
                        WITH base_limpa AS (
                            SELECT 
                                "{col_id_rota}" AS task_id,
                                {expr_data_iso} AS data_ref,
                                UPPER(TRIM(CAST("{col_cluster_atrib}" AS VARCHAR))) AS cluster,
                                {expr_modal_limpo} AS modal
                            FROM read_csv_auto('{path_atrib_glob}', delim='{separador}', all_varchar=True)
                            WHERE "{col_id_rota}" IS NOT NULL AND TRIM(CAST("{col_id_rota}" AS VARCHAR)) <> ''
                        ),
                        demanda_rotas AS (
                            SELECT 
                                data_ref,
                                cluster,
                                modal,
                                COUNT(DISTINCT task_id) AS qtd_rotas
                            FROM base_limpa
                            GROUP BY 1, 2, 3
                        ),
                        oferta_motoristas AS (
                            SELECT 
                                data_ref,
                                cluster,
                                modal,
                                COUNT(DISTINCT "Driver ID") AS qtd_motoristas
                            FROM tbl_disponibilidade
                            GROUP BY 1, 2, 3
                        )
                        SELECT 
                            COALESCE(d.data_ref, o.data_ref) AS Data,
                            COALESCE(d.cluster, o.cluster) AS Cluster,
                            COALESCE(d.modal, o.modal) AS Modal,
                            COALESCE(d.qtd_rotas, 0) AS Qtd_Rotas,
                            COALESCE(o.qtd_motoristas, 0) AS Motoristas_Disponiveis,
                            (COALESCE(o.qtd_motoristas, 0) - COALESCE(d.qtd_rotas, 0)) AS Saldo_Frota,
                            GREATEST(0, COALESCE(d.qtd_rotas, 0) - COALESCE(o.qtd_motoristas, 0)) AS Deficit_Rotas,
                            CASE 
                                WHEN COALESCE(d.qtd_rotas, 0) = 0 THEN 100.0
                                ELSE ROUND(LEAST(100.0, (COALESCE(o.qtd_motoristas, 0) * 100.0) / COALESCE(d.qtd_rotas, 0)), 1)
                            END AS Cobertura_Pct,
                            CASE 
                                WHEN COALESCE(o.qtd_motoristas, 0) = 0 AND COALESCE(d.qtd_rotas, 0) > 0 THEN 'SEM FROTA'
                                WHEN COALESCE(d.qtd_rotas, 0) > COALESCE(o.qtd_motoristas, 0) THEN 'GARGALO'
                                ELSE 'COBERTO'
                            END AS Status
                        FROM demanda_rotas d
                        FULL OUTER JOIN oferta_motoristas o 
                            ON d.data_ref = o.data_ref AND d.cluster = o.cluster AND d.modal = o.modal
                        ORDER BY Deficit_Rotas DESC, Saldo_Frota ASC, Data, Cluster, Modal;
                        """
                    else:
                        query = f"""
                        WITH base_limpa AS (
                            SELECT 
                                "{col_id_rota}" AS task_id,
                                UPPER(TRIM(CAST("{col_cluster_atrib}" AS VARCHAR))) AS cluster,
                                {expr_modal_limpo} AS modal
                            FROM read_csv_auto('{path_atrib_glob}', delim='{separador}', all_varchar=True)
                            WHERE "{col_id_rota}" IS NOT NULL AND TRIM(CAST("{col_id_rota}" AS VARCHAR)) <> ''
                        ),
                        demanda_rotas AS (
                            SELECT 
                                cluster,
                                modal,
                                COUNT(DISTINCT task_id) AS qtd_rotas
                            FROM base_limpa
                            GROUP BY 1, 2
                        ),
                        oferta_motoristas AS (
                            SELECT 
                                cluster,
                                modal,
                                COUNT(DISTINCT "Driver ID") AS qtd_motoristas_unicos,
                                COUNT(*) AS qtd_diarias_ofertadas
                            FROM tbl_disponibilidade
                            GROUP BY 1, 2
                        )
                        SELECT 
                            COALESCE(d.cluster, o.cluster) AS Cluster,
                            COALESCE(d.modal, o.modal) AS Modal,
                            COALESCE(d.qtd_rotas, 0) AS Qtd_Rotas,
                            COALESCE(o.qtd_motoristas_unicos, 0) AS Motoristas_Unicos,
                            COALESCE(o.qtd_diarias_ofertadas, 0) AS Diarias_Disponiveis_Periodo,
                            (COALESCE(o.qtd_diarias_ofertadas, 0) - COALESCE(d.qtd_rotas, 0)) AS Saldo_Frota,
                            GREATEST(0, COALESCE(d.qtd_rotas, 0) - COALESCE(o.qtd_diarias_ofertadas, 0)) AS Deficit_Rotas,
                            CASE 
                                WHEN COALESCE(d.qtd_rotas, 0) = 0 THEN 100.0
                                ELSE ROUND(LEAST(100.0, (COALESCE(o.qtd_diarias_ofertadas, 0) * 100.0) / COALESCE(d.qtd_rotas, 0)), 1)
                            END AS Cobertura_Pct,
                            CASE 
                                WHEN COALESCE(o.qtd_diarias_ofertadas, 0) = 0 AND COALESCE(d.qtd_rotas, 0) > 0 THEN 'SEM FROTA'
                                WHEN COALESCE(d.qtd_rotas, 0) > COALESCE(o.qtd_diarias_ofertadas, 0) THEN 'GARGALO'
                                ELSE 'COBERTO'
                            END AS Status
                        FROM demanda_rotas d
                        FULL OUTER JOIN oferta_motoristas o 
                            ON d.cluster = o.cluster AND d.modal = o.modal
                        ORDER BY Deficit_Rotas DESC, Saldo_Frota ASC, Cluster, Modal;
                        """

                    df_resultado = con.execute(query).df()
                    con.close()

                st.session_state["df_confronto"] = df_resultado
                st.session_state["visao_cruzamento"] = visao_cruzamento

            except Exception as e:
                st.error(f"❌ Erro ao processar os arquivos. Detalhe técnico: {e}")

# ==============================================================================
# DASHBOARD GERENCIAL MACRO & EXPORTAÇÃO EM PDF
# ==============================================================================
if "df_confronto" in st.session_state:
    df_res = st.session_state["df_confronto"]
    visao_atual = st.session_state.get("visao_cruzamento", visao_cruzamento)

    st.markdown("---")
    st.markdown('<div class="section-banner">🎯 Filtros Executivos &amp; Exportação para Gestão</div>', unsafe_allow_html=True)

    f1, f2, f3, f4 = st.columns([2, 2, 2, 2])
    with f1:
        clusters_disponiveis = ["TODOS"] + sorted(df_res["Cluster"].dropna().unique().tolist())
        filtro_cluster = st.selectbox("Região / Cluster", clusters_disponiveis)
    with f2:
        modais_disponiveis = ["TODOS"] + sorted(df_res["Modal"].dropna().unique().tolist())
        filtro_modal = st.selectbox("Modal / Veículo", modais_disponiveis)
    with f3:
        status_disponiveis = ["TODOS", "GARGALO", "SEM FROTA", "COBERTO"]
        filtro_status = st.selectbox("Status de Capacidade", status_disponiveis)
    with f4:
        st.markdown("<div style='padding-top: 26px;'></div>", unsafe_allow_html=True)

    df_filtrado = df_res.copy()
    if filtro_cluster != "TODOS":
        df_filtrado = df_filtrado[df_filtrado["Cluster"] == filtro_cluster]
    if filtro_modal != "TODOS":
        df_filtrado = df_filtrado[df_filtrado["Modal"] == filtro_modal]
    if filtro_status != "TODOS":
        df_filtrado = df_filtrado[df_filtrado["Status"] == filtro_status]

    total_rotas = int(df_filtrado["Qtd_Rotas"].sum())
    col_oferta = "Motoristas_Disponiveis" if "Motoristas_Disponiveis" in df_filtrado.columns else "Diarias_Disponiveis_Periodo"
    total_oferta = int(df_filtrado[col_oferta].sum())
    saldo_geral = total_oferta - total_rotas

    gargalos_df = df_filtrado[df_filtrado["Deficit_Rotas"] > 0].sort_values("Deficit_Rotas", ascending=False)
    total_deficit = int(gargalos_df["Deficit_Rotas"].sum()) if not gargalos_df.empty else 0
    regioes_gargalo = int(gargalos_df["Cluster"].nunique()) if not gargalos_df.empty else 0
    cobertura_macro = min(100.0, (total_oferta / total_rotas) * 100.0) if total_rotas > 0 else 100.0
    cor_saldo = "#00E676" if saldo_geral >= 0 else "#FF5252"
    cor_deficit = "#FF5252" if total_deficit > 0 else "#00E676"

    with f4:
        pdf_bytes = gerar_pdf_gerencial(
            df_filtrado, df_res, visao_atual, filtro_cluster, filtro_modal, filtro_status
        )
        st.download_button(
            label="📄 EXPORTAR RELATÓRIO PDF (GESTÃO)",
            data=pdf_bytes,
            file_name="relatorio_gerencial_rotas_vs_frota.pdf",
            mime="application/pdf",
            type="primary",
            use_container_width=True
        )

    # 5 KPIs Executivos (Sem contagem de pacotes)
    k1, k2, k3, k4, k5 = st.columns(5)
    with k1:
        st.markdown(
            '<div class="metric-card-gerencial">'
            '<div style="font-size: 0.76rem; color: #AAAAAA !important; font-weight: 700;">ROTAS NO PERÍODO</div>'
            f'<div class="metric-num" style="color: #EE4D2D !important;">{total_rotas:,}</div>'
            '</div>'.replace(",", "."),
            unsafe_allow_html=True
        )
    with k2:
        st.markdown(
            '<div class="metric-card-gerencial" style="animation-delay: 0.1s;">'
            '<div style="font-size: 0.76rem; color: #AAAAAA !important; font-weight: 700;">OFERTA DE FROTA</div>'
            f'<div class="metric-num" style="color: #00E676 !important;">{total_oferta:,}</div>'
            '</div>'.replace(",", "."),
            unsafe_allow_html=True
        )
    with k3:
        st.markdown(
            '<div class="metric-card-gerencial" style="animation-delay: 0.2s;">'
            '<div style="font-size: 0.76rem; color: #AAAAAA !important; font-weight: 700;">SALDO LÍQUIDO</div>'
            f'<div class="metric-num" style="color: {cor_saldo} !important;">{saldo_geral:+,}</div>'
            '</div>'.replace(",", "."),
            unsafe_allow_html=True
        )
    with k4:
        st.markdown(
            '<div class="metric-card-gerencial" style="animation-delay: 0.3s;">'
            '<div style="font-size: 0.76rem; color: #AAAAAA !important; font-weight: 700;">ROTAS EM GARGALO</div>'
            f'<div class="metric-num" style="color: {cor_deficit} !important;">{total_deficit:,}</div>'
            '</div>'.replace(",", "."),
            unsafe_allow_html=True
        )
    with k5:
        st.markdown(
            '<div class="metric-card-gerencial" style="animation-delay: 0.4s;">'
            '<div style="font-size: 0.76rem; color: #AAAAAA !important; font-weight: 700;">REGIÕES C/ GARGALO</div>'
            f'<div class="metric-num" style="color: #FFB74D !important;">{regioes_gargalo} ({cobertura_macro:.0f}%)</div>'
            '</div>'.replace(",", "."),
            unsafe_allow_html=True
        )

    # Visão Macro de Gargalos (Onde há menos modais disponíveis do que rotas)
    st.markdown('<div class="section-banner">🚨 Diagnóstico de Gargalos — Regiões &amp; Modais com Menor Disponibilidade que Rotas</div>', unsafe_allow_html=True)

    g_col1, g_col2 = st.columns([1.25, 1.35])
    with g_col1:
        if not gargalos_df.empty:
            fig_bar, ax_bar = plt.subplots(figsize=(6.5, 4.2))
            fig_bar.patch.set_facecolor("#1A1A1A")
            ax_bar.set_facecolor("#1A1A1A")

            top_chart = gargalos_df.head(10)
            rotulos_bar = [
                f"{str(c)} • {str(m)}"
                for c, m in zip(top_chart["Cluster"].tolist(), top_chart["Modal"].tolist())
            ][::-1]
            valores_bar = [float(v) for v in top_chart["Deficit_Rotas"].tolist()][::-1]

            ax_bar.barh(rotulos_bar, valores_bar, color="#EE4D2D", height=0.6)
            ax_bar.set_title("Top 10 Gargalos (Rotas Sem Cobertura de Frota)", color="#FFFFFF", fontsize=10.5, fontweight="bold")
            ax_bar.set_xlabel("Rotas Descobertas (Déficit)", color="#CCCCCC", fontsize=9)
            ax_bar.tick_params(colors="#EEEEEE", labelsize=8.5)
            for s in ["top", "right"]:
                ax_bar.spines[s].set_visible(False)
            for s in ["bottom", "left"]:
                ax_bar.spines[s].set_color("#3D3D3D")
            plt.tight_layout()
            st.pyplot(fig_bar, use_container_width=True)
            plt.close(fig_bar)
        else:
            st.success("Nenhum gargalo identificado no filtro selecionado.")

    with g_col2:
        if not gargalos_df.empty:
            cols_gargalo = [c for c in ["Data", "Cluster", "Modal", "Qtd_Rotas", col_oferta, "Deficit_Rotas", "Cobertura_Pct", "Status"] if c in gargalos_df.columns]
            st.dataframe(gargalos_df[cols_gargalo], use_container_width=True, hide_index=True, height=340)
        else:
            st.info("Todas as regiões e modais possuem disponibilidade igual ou superior ao volume de rotas.")

    # Tabela Consolidada Geral
    st.markdown('<div class="section-banner">📊 Tabela Gerencial Consolidada — Rotas vs. Disponibilidade</div>', unsafe_allow_html=True)
    st.dataframe(df_filtrado, use_container_width=True, hide_index=True)

    # Exportação complementar em Excel
    excel_path = os.path.join(tempfile.gettempdir(), "confronto_gerencial_rotas_vs_frota.xlsx")
    df_filtrado.to_excel(excel_path, index=False)
    with open(excel_path, "rb") as f:
        st.download_button(
            label="📥 BAIXAR TABELA EM EXCEL (.XLSX)",
            data=f,
            file_name="confronto_gerencial_rotas_vs_frota.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            type="secondary"
        )
Aqui está o código completo em Python (app.py) já com a correção do TypeError no gráfico de barras do Matplotlib (tanto na geração do PDF quanto no painel) e integrado com a imagem enviada (Formula 1_2.jpg) na tela de abertura flutuante, na barra lateral e no cabeçalho.

Certifique-se de manter o arquivo Formula 1_2.jpg na mesma pasta do app.py (ou dentro de uma subpasta assets/, images/ ou img/ no repositório) para que ele seja carregado automaticamente.

Python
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

# Configuração da página
st.set_page_config(
    page_title="Confronto Logístico | Rotas vs Frota",
    page_icon="Formula 1_2.jpg" if Path("Formula 1_2.jpg").exists() else "🚚",
    layout="wide"
)

# ==============================================================================
# CSS CUSTOMIZADO (IDENTIDADE VISUAL DARK / SHOPEE NEON + ANIMAÇÕES)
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
        box-shadow: 4px 0 20px rgba(238, 77, 45, 0.25) !important;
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
    }

    label, p, span, h1, h2, h3, h4 {
        color: #EEEEEE !important;
    }

    /* ==========================================================================
       ANIMAÇÕES DE ENTRADA FLUTUANTE E FLUTUAÇÃO CONTÍNUA
       ========================================================================== */
    @keyframes floatIdle {
        0%, 100% {
            transform: translateY(0px) rotate(0deg);
        }
        50% {
            transform: translateY(-7px) rotate(0.6deg);
        }
    }

    @keyframes floatCardEntrance {
        0% {
            opacity: 0;
            transform: translateY(26px) scale(0.97);
            filter: blur(3px);
        }
        100% {
            opacity: 1;
            transform: translateY(0px) scale(1);
            filter: blur(0px);
        }
    }

    @keyframes introSplashFadeOut {
        0% {
            opacity: 1;
            visibility: visible;
            backdrop-filter: blur(10px);
        }
        78% {
            opacity: 1;
            visibility: visible;
            backdrop-filter: blur(10px);
        }
        100% {
            opacity: 0;
            visibility: hidden;
            pointer-events: none;
            backdrop-filter: blur(0px);
        }
    }

    @keyframes introBoxFloatIn {
        0% {
            opacity: 0;
            transform: translateY(34px) scale(0.93);
        }
        20% {
            opacity: 1;
            transform: translateY(0px) scale(1);
        }
        80% {
            opacity: 1;
            transform: translateY(-6px) scale(1);
        }
        100% {
            opacity: 0;
            transform: translateY(-22px) scale(0.97);
        }
    }

    @keyframes pulseGlow {
        0%, 100% {
            box-shadow: 0 0 14px rgba(238, 77, 45, 0.30);
        }
        50% {
            box-shadow: 0 0 26px rgba(255, 87, 34, 0.58);
        }
    }

    .intro-floating-overlay {
        position: fixed;
        inset: 0;
        z-index: 999999;
        background: radial-gradient(circle at 50% 45%, rgba(38, 12, 6, 0.94) 0%, rgba(12, 12, 12, 0.98) 100%);
        display: flex;
        align-items: center;
        justify-content: center;
        animation: introSplashFadeOut 3.4s cubic-bezier(0.22, 1, 0.36, 1) forwards;
    }

    .intro-floating-card {
        background: linear-gradient(145deg, #1E1E1E 0%, #141414 100%);
        border: 2px solid #EE4D2D;
        border-radius: 22px;
        padding: 34px 42px;
        text-align: center;
        max-width: 540px;
        width: 90%;
        box-shadow: 0 20px 50px rgba(0, 0, 0, 0.75), 0 0 32px rgba(238, 77, 45, 0.45);
        animation: introBoxFloatIn 3.4s cubic-bezier(0.22, 1, 0.36, 1) forwards;
    }

    .intro-sprites {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 24px;
        margin: 18px 0 14px 0;
    }

    .float-slow {
        animation: floatIdle 3.4s ease-in-out infinite;
    }

    .float-delayed {
        animation: floatIdle 3.4s ease-in-out 1.2s infinite;
    }

    .floating-stage {
        animation: floatCardEntrance 0.85s cubic-bezier(0.22, 1, 0.36, 1) both;
    }

    .sidebar-neon-card {
        background: linear-gradient(145deg, #1E1E1E 0%, #151211 100%);
        border: 1px solid var(--shopee-orange);
        border-radius: 14px;
        padding: 16px 12px;
        margin-bottom: 16px;
        text-align: center;
        animation: floatCardEntrance 0.75s ease-out both, pulseGlow 4s ease-in-out infinite;
    }

    .shopee-brand-row {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 8px;
        margin-bottom: 10px;
    }

    .shopee-brand-text {
        font-size: 1.25rem;
        font-weight: 800;
        color: #EE4D2D !important;
        letter-spacing: -0.3px;
    }

    .sidebar-title {
        color: #FFFFFF !important;
        font-weight: 800;
        font-size: 0.98rem;
        letter-spacing: 0.4px;
    }

    .sidebar-badge-prod {
        background: linear-gradient(90deg, #00C853 0%, #00E676 100%);
        color: #121212 !important;
        font-size: 0.70rem;
        font-weight: 800;
        padding: 3px 10px;
        border-radius: 6px;
        display: inline-block;
        margin-top: 6px;
        box-shadow: 0 0 8px rgba(0, 230, 118, 0.35);
    }

    .shopito-showcase {
        background: #1A1A1A;
        border: 1px solid #2E2E2E;
        border-radius: 12px;
        padding: 12px;
        margin-top: 14px;
        text-align: center;
        animation: floatCardEntrance 0.95s ease-out both;
    }

    .shopito-caption {
        font-size: 0.74rem;
        color: #BBBBBB !important;
        margin-top: 8px;
        font-weight: 600;
    }

    .metric-card-gerencial {
        background: #1E1E1E;
        border: 1px solid #2D2D2D;
        border-radius: 12px;
        padding: 14px 16px;
        text-align: center;
        box-shadow: 0 4px 12px rgba(0,0,0,0.3);
        transition: transform 0.25s ease, border-color 0.25s ease, box-shadow 0.25s ease;
        animation: floatCardEntrance 0.7s ease-out both, floatIdle 4.2s ease-in-out infinite;
    }
    .metric-card-gerencial:hover {
        border-color: var(--shopee-orange);
        transform: translateY(-6px) !important;
        box-shadow: 0 10px 22px rgba(238, 77, 45, 0.25);
    }

    .metric-num {
        font-size: 1.65rem;
        font-weight: 800;
        margin-top: 4px;
    }

    .section-banner {
        background: linear-gradient(90deg, rgba(238,77,45,0.16) 0%, rgba(30,30,30,0.92) 70%);
        border-left: 4px solid #EE4D2D;
        border-radius: 8px;
        padding: 10px 14px;
        margin: 16px 0 12px 0;
        font-weight: 700;
        font-size: 1.02rem;
    }
</style>
""", unsafe_allow_html=True)

# ==============================================================================
# CARREGAMENTO DE IMAGENS EM CACHE (BASE64)
# ==============================================================================
@st.cache_data(show_spinner=False, max_entries=10, ttl=3600)
def get_base64_image_cached(image_filename):
    base_dir = Path(__file__).resolve().parent
    possible_paths = [
        base_dir / image_filename,
        Path(image_filename),
        base_dir / "assets" / image_filename,
        base_dir / "images" / image_filename,
        base_dir / "img" / image_filename,
    ]
    if base_dir.exists():
        for f in base_dir.iterdir():
            if f.is_file() and f.name.lower() == image_filename.lower():
                possible_paths.insert(0, f)

    for path in possible_paths:
        if path.exists():
            ext = path.suffix.lower().replace('.', '')
            mime = 'gif' if ext == 'gif' else ('png' if ext == 'png' else 'jpeg')
            with open(path, 'rb') as img_file:
                encoded = base64.b64encode(img_file.read()).decode('utf-8')
                return f"data:image/{mime};base64,{encoded}"
    return ''


img_formula1 = (
    get_base64_image_cached('Formula 1_2.jpg')
    or get_base64_image_cached('Formula 1.jpg')
)
img_shopito_confuso = (
    get_base64_image_cached('Shopito Notebook - Confuso_2.png')
    or get_base64_image_cached('Shopito Notebook - Confuso.png')
    or img_formula1
)
img_shopito_entregador = (
    img_formula1
    or get_base64_image_cached('GIF-21-entregador_2.jpg')
    or get_base64_image_cached('GIF-21-entregador.jpg')
)

SHOPEE_BAG_SVG = (
    '<svg width="28" height="30" viewBox="0 0 28 30" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<path d="M8.5 7.5C8.5 4.46243 10.9624 2 14 2C17.0376 2 19.5 4.46243 19.5 7.5" stroke="#EE4D2D" stroke-width="2.4" stroke-linecap="round"/>'
    '<path d="M3 8.5C3 7.94772 3.44772 7.5 4 7.5H24C24.5523 7.5 25 7.94772 25 8.5L23.6 25.8C23.52 26.8 22.68 27.57 21.68 27.57H6.32C5.32 27.57 4.48 26.8 4.4 25.8L3 8.5Z" fill="#EE4D2D"/>'
    '<path d="M16.8 13.6C16.8 12.2 15.6 11.4 14.1 11.4C12.5 11.4 11.3 12.3 11.3 13.7C11.3 15.1 12.6 15.8 14.2 16.4C15.9 17.0 17.2 17.9 17.2 19.8C17.2 21.7 15.6 22.9 13.7 22.9C11.7 22.9 10.3 21.8 10.1 20.1" stroke="#FFFFFF" stroke-width="2.1" stroke-linecap="round"/>'
    '</svg>'
)

# ==============================================================================
# INTRODUÇÃO FLUTUANTE AO ACESSAR O SITE (RODA UMA VEZ POR SESSÃO)
# ==============================================================================
if "intro_exibida" not in st.session_state:
    st.session_state["intro_exibida"] = True
    intro_f1_tag = (
        f'<img src="{img_formula1}" class="float-slow" '
        f'style="max-height: 122px; border-radius: 14px; border: 2px solid #EE4D2D; background: #121212; padding: 4px;">'
        if img_formula1 else ''
    )
    intro_confuso_tag = (
        f'<img src="{img_shopito_confuso}" class="float-delayed" '
        f'style="max-height: 112px; border-radius: 12px; background: #121212; padding: 4px; border: 1px solid #333333;">'
        if img_shopito_confuso and img_shopito_confuso != img_formula1 else ''
    )
    intro_html = (
        '<div class="intro-floating-overlay">'
        '<div class="intro-floating-card">'
        f'<div class="shopee-brand-row">{SHOPEE_BAG_SVG}<span class="shopee-brand-text">Shopee Logistics</span></div>'
        '<div style="font-size: 1.35rem; font-weight: 800; color: #FFFFFF !important; margin-top: 6px;">'
        'CONFRONTO DE <span style="color: #EE4D2D !important;">ROTAS &amp; FROTA</span>'
        '</div>'
        '<div style="font-size: 0.86rem; color: #CCCCCC !important; margin-top: 6px;">'
        'Acelerando a análise de capacidade, gargalos e frota...'
        '</div>'
        f'<div class="intro-sprites">{intro_f1_tag}{intro_confuso_tag}</div>'
        '<div class="sidebar-badge-prod">INICIANDO PAINEL FLUTUANTE</div>'
        '</div>'
        '</div>'
    )
    st.markdown(intro_html, unsafe_allow_html=True)

# ==============================================================================
# TRATAMENTO DA PLANILHA DE DISPONIBILIDADE (WORK PREFERENCE XLSX)
# ==============================================================================
def processar_disponibilidade_xlsx(caminho_xlsx):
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
    modal_series = df_exploded['Vehicle Type'].astype(str).str.strip().str.upper()
    df_exploded['modal'] = np.where(
        modal_series.isin(['', 'NAN', 'NONE', 'NÃO INFORMADO', 'NAO INFORMADO']),
        'Motorista Sinergia',
        modal_series
    )
    df_exploded['data_ref'] = pd.to_datetime(df_exploded['Data_Ref']).dt.strftime('%Y-%m-%d')
    
    df_exploded = df_exploded[df_exploded['cluster'] != '']
    return df_exploded[['Driver ID', 'data_ref', 'cluster', 'modal']]

# ==============================================================================
# GERADOR DE RELATÓRIO GERENCIAL EM PDF (PAISAGEM / EXECUTIVO)
# ==============================================================================
def gerar_pdf_gerencial(df_filtrado, df_res, visao_cruzamento, filtro_cluster, filtro_modal, filtro_status):
    buf = io.BytesIO()
    total_rotas = int(df_filtrado["Qtd_Rotas"].sum())
    col_oferta = "Motoristas_Disponiveis" if "Motoristas_Disponiveis" in df_filtrado.columns else "Diarias_Disponiveis_Periodo"
    total_oferta = int(df_filtrado[col_oferta].sum())
    saldo_geral = total_oferta - total_rotas

    gargalos_df = df_filtrado[df_filtrado["Deficit_Rotas"] > 0].sort_values("Deficit_Rotas", ascending=False)
    total_deficit = int(gargalos_df["Deficit_Rotas"].sum()) if not gargalos_df.empty else 0
    regioes_gargalo = int(gargalos_df["Cluster"].nunique()) if not gargalos_df.empty else 0
    cobertura_pct = (min(100.0, (total_oferta / total_rotas) * 100.0)) if total_rotas > 0 else 100.0

    with PdfPages(buf) as pdf:
        # Página 1: Resumo Executivo + Ranking de Gargalos
        fig = plt.figure(figsize=(11.69, 8.27))
        fig.patch.set_facecolor("#121212")

        ax_header = fig.add_axes([0.04, 0.84, 0.92, 0.12])
        ax_header.set_facecolor("#1A1A1A")
        ax_header.set_xticks([])
        ax_header.set_yticks([])
        for sp in ax_header.spines.values():
            sp.set_edgecolor("#EE4D2D")
            sp.set_linewidth(1.5)
        ax_header.text(0.02, 0.62, "SHOPEE LOGISTICS — RELATÓRIO GERENCIAL DE CAPACIDADE (ROTAS VS. FROTA)",
                       color="#FFFFFF", fontsize=14, fontweight="bold", va="center")
        ax_header.text(0.02, 0.24, f"Granularidade: {visao_cruzamento}  |  Filtros: Cluster={filtro_cluster}, Modal={filtro_modal}, Status={filtro_status}",
                       color="#BBBBBB", fontsize=9.5, va="center")

        kpis = [
            ("ROTAS NO PERÍODO", f"{total_rotas:,}".replace(",", "."), "#EE4D2D"),
            ("OFERTA DE FROTA", f"{total_oferta:,}".replace(",", "."), "#00E676"),
            ("SALDO LÍQUIDO", f"{saldo_geral:+,}".replace(",", "."), "#00E676" if saldo_geral >= 0 else "#FF5252"),
            ("ROTAS EM GARGALO", f"{total_deficit:,}".replace(",", "."), "#FF5252" if total_deficit > 0 else "#00E676"),
            ("REGIÕES C/ GARGALO", f"{regioes_gargalo} ({cobertura_pct:.0f}%)", "#FFB74D"),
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
            ax_k.text(0.5, 0.30, val, color=cor, fontsize=14.5, fontweight="bold", ha="center", va="center")

        # Gráfico de gargalos por Região (Cluster) + Modal (listas puras de str e float)
        ax_chart = fig.add_axes([0.05, 0.12, 0.44, 0.50])
        ax_chart.set_facecolor("#1A1A1A")
        if not gargalos_df.empty:
            top_g = gargalos_df.head(10)
            labels_pdf = [
                f"{str(c)} ({str(m)})"
                for c, m in zip(top_g["Cluster"].tolist(), top_g["Modal"].tolist())
            ][::-1]
            valores_pdf = [float(v) for v in top_g["Deficit_Rotas"].tolist()][::-1]

            ax_chart.barh(labels_pdf, valores_pdf, color="#EE4D2D", height=0.62)
            ax_chart.set_title("Top Gargalos — Rotas Sem Cobertura de Frota", color="#FFFFFF", fontsize=10.5, fontweight="bold", pad=10)
            ax_chart.set_xlabel("Déficit de Rotas", color="#CCCCCC", fontsize=9)
            ax_chart.tick_params(colors="#DDDDDD", labelsize=8)
            for spine in ["top", "right"]:
                ax_chart.spines[spine].set_visible(False)
            for spine in ["bottom", "left"]:
                ax_chart.spines[spine].set_color("#444444")
        else:
            ax_chart.text(0.5, 0.5, "Sem gargalos críticos no recorte selecionado.",
                          color="#00E676", fontsize=11, fontweight="bold", ha="center", va="center")
            ax_chart.set_xticks([])
            ax_chart.set_yticks([])

        # Tabela de gargalos prioritários à direita
        ax_tbl = fig.add_axes([0.52, 0.12, 0.44, 0.50])
        ax_tbl.set_facecolor("#1A1A1A")
        ax_tbl.axis("off")
        ax_tbl.text(0.0, 0.98, "Ranking de Gargalos por Região e Modal", color="#FFFFFF", fontsize=10.5, fontweight="bold", va="top")

        if not gargalos_df.empty:
            cols_show = ["Cluster", "Modal", "Qtd_Rotas", col_oferta, "Deficit_Rotas"]
            tbl_data = gargalos_df[cols_show].head(12).copy()
            tbl_data.columns = ["Cluster", "Modal", "Rotas", "Oferta", "Déficit"]
            rows_vals = [[str(x) for x in row] for row in tbl_data.values.tolist()]
            table = ax_tbl.table(
                cellText=rows_vals,
                colLabels=[str(c) for c in tbl_data.columns.tolist()],
                loc="upper left",
                bbox=[0.0, 0.04, 1.0, 0.88],
                cellLoc="center"
            )
            table.auto_set_font_size(False)
            table.set_fontsize(7.8)
            for (r, c), cell in table.get_celld().items():
                cell.set_edgecolor("#2F2F2F")
                if r == 0:
                    cell.set_facecolor("#EE4D2D")
                    cell.set_text_props(color="#FFFFFF", fontweight="bold")
                else:
                    cell.set_facecolor("#1E1E1E" if r % 2 == 1 else "#171717")
                    cell.set_text_props(color="#FF8A80" if c == 4 else "#EEEEEE", fontweight="bold" if c == 4 else "normal")
        else:
            ax_tbl.text(0.0, 0.82, "Nenhuma região/modal com déficit no filtro atual.", color="#00E676", fontsize=9.5)

        fig.text(0.04, 0.03, "Gerado automaticamente pelo Painel Gerencial de Confronto Logístico • Shopee Logistics",
                 color="#888888", fontsize=8)
        pdf.savefig(fig, facecolor=fig.get_facecolor())
        plt.close(fig)

        # Página 2: Consolidado Geral (Ordenado por Maior Déficit / Menor Saldo)
        fig2 = plt.figure(figsize=(11.69, 8.27))
        fig2.patch.set_facecolor("#121212")
        ax_t2 = fig2.add_axes([0.04, 0.08, 0.92, 0.86])
        ax_t2.set_facecolor("#121212")
        ax_t2.axis("off")
        ax_t2.text(0.0, 0.98, "CONSOLIDADO GERENCIAL — ROTAS VS. DISPONIBILIDADE (PRIORIZADO POR GARGALO)",
                   color="#FFFFFF", fontsize=12.5, fontweight="bold", va="top")

        base_cols = [c for c in ["Data", "Cluster", "Modal", "Qtd_Rotas", col_oferta, "Saldo_Frota", "Deficit_Rotas", "Cobertura_Pct", "Status"] if c in df_filtrado.columns]
        consolidado_pdf = df_filtrado.sort_values(["Deficit_Rotas", "Saldo_Frota"], ascending=[False, True])[base_cols].head(26).copy()
        if "Cobertura_Pct" in consolidado_pdf.columns:
            consolidado_pdf["Cobertura_Pct"] = [f"{float(x):.1f}%" for x in consolidado_pdf["Cobertura_Pct"].tolist()]
        rename_map = {
            "Qtd_Rotas": "Rotas",
            col_oferta: "Oferta",
            "Saldo_Frota": "Saldo",
            "Deficit_Rotas": "Déficit",
            "Cobertura_Pct": "Cobertura"
        }
        consolidado_pdf = consolidado_pdf.rename(columns=rename_map)
        rows_t2 = [[str(x) for x in row] for row in consolidado_pdf.values.tolist()]
        tbl2 = ax_t2.table(
            cellText=rows_t2,
            colLabels=[str(c) for c in consolidado_pdf.columns.tolist()],
            loc="upper left",
            bbox=[0.0, 0.02, 1.0, 0.90],
            cellLoc="center"
        )
        tbl2.auto_set_font_size(False)
        tbl2.set_fontsize(7.5)
        for (r, c), cell in tbl2.get_celld().items():
            cell.set_edgecolor("#2C2C2C")
            if r == 0:
                cell.set_facecolor("#EE4D2D")
                cell.set_text_props(color="#FFFFFF", fontweight="bold")
            else:
                cell.set_facecolor("#1E1E1E" if r % 2 == 1 else "#161616")
                cell.set_text_props(color="#EEEEEE")

        pdf.savefig(fig2, facecolor=fig2.get_facecolor())
        plt.close(fig2)

    buf.seek(0)
    return buf.getvalue()

# ==============================================================================
# BARRA LATERAL: BRANDING & PARÂMETROS
# ==============================================================================
with st.sidebar:
    f1_sidebar_html = (
        f'<img src="{img_formula1}" class="float-slow" '
        f'style="max-width: 138px; border-radius: 12px; border: 1px solid #EE4D2D; background: #121212; padding: 4px; margin: 4px auto 8px auto; display: block;">'
        if img_formula1 else ''
    )
    sidebar_card_html = (
        '<div class="sidebar-neon-card">'
        f'<div class="shopee-brand-row">{SHOPEE_BAG_SVG}<span class="shopee-brand-text">Shopee</span></div>'
        f'{f1_sidebar_html}'
        '<div class="sidebar-title">CONFRONTO LOGÍSTICO</div>'
        '<div class="sidebar-badge-prod">VISÃO GERENCIAL ATIVA</div>'
        '</div>'
    )
    st.markdown(sidebar_card_html, unsafe_allow_html=True)

    st.markdown("### ⚙️ Parâmetros de Cruzamento")
    visao_cruzamento = st.radio(
        "Granularidade",
        options=["Consolidado (Período Total)", "Diário (Data + Cluster + Modal)"],
        index=0
    )

    regra_modal = st.radio(
        "Modal na Atribuição",
        options=["Veículo Executado (fallback Planejado)", "Apenas Veículo Planejado"],
        index=0,
        help="Usa 'Vehicle Type' e, se vazio, 'Planned Vehicle Type'. Sem modal vira 'Motorista Sinergia'."
    )

    with st.expander("🔧 Mapeamento Avançado (Colunas)", expanded=False):
        separador = st.selectbox("Separador CSV", options=[",", ";", "\t", "|"], index=0)
        col_id_rota = st.text_input("ID da Rota", value="Task ID")
        col_cluster_atrib = st.text_input("Cluster", value="Cluster")
        col_modal_atrib = st.text_input("Veículo Executado", value="Vehicle Type")
        col_modal_plan = st.text_input("Veículo Planejado", value="Planned Vehicle Type")
        col_data_atrib = st.text_input("Data de Entrega", value="Delivery Date")

    if img_shopito_entregador:
        entregador_sidebar_html = (
            '<div class="shopito-showcase">'
            f'<img src="{img_shopito_entregador}" class="float-delayed" style="max-width: 135px; border-radius: 10px; border: 1px solid #EE4D2D; background: #121212;">'
            '<div class="shopito-caption">Piloto &amp; Frota SPX</div>'
            '</div>'
        )
        st.markdown(entregador_sidebar_html, unsafe_allow_html=True)

# ==============================================================================
# CABEÇALHO PRINCIPAL & UPLOAD DOS ARQUIVOS (PALCO FLUTUANTE)
# ==============================================================================
st.markdown('<div class="floating-stage">', unsafe_allow_html=True)

col_titulo, col_masc = st.columns([6, 1.5])
with col_titulo:
    header_html = (
        '<div style="border-bottom: 2px solid #EE4D2D; padding-bottom: 12px; margin-bottom: 22px;">'
        '<div style="display: flex; align-items: center; gap: 10px; margin-bottom: 4px;">'
        f'{SHOPEE_BAG_SVG}'
        '<span style="font-size: 0.9rem; font-weight: 700; color: #EE4D2D !important; letter-spacing: 0.6px;">SHOPEE LOGISTICS • VISÃO GERENCIAL</span>'
        '</div>'
        '<h1 style="margin: 0; font-weight: 800; letter-spacing: -0.5px;">'
        'CONFRONTO DE <span style="color: #EE4D2D;">ROTAS vs. DISPONIBILIDADE</span>'
        '</h1>'
        '<p style="margin: 6px 0 0 0; color: #AAAAAA !important; font-size: 0.92rem;">'
        'Diagnóstico executivo de capacidade, gargalos por região/modal e exportação em PDF para gestão'
        '</p>'
        '</div>'
    )
    st.markdown(header_html, unsafe_allow_html=True)

with col_masc:
    masc_html = ""
    if img_formula1:
        masc_html += (
            f'<img src="{img_formula1}" class="float-slow" title="Acelerando na análise de frota..." '
            f'style="max-height: 76px; border-radius: 10px; border: 1.5px solid #EE4D2D; padding: 2px; background: #121212;">'
        )
    if img_shopito_confuso and img_shopito_confuso != img_formula1:
        masc_html += (
            f'<img src="{img_shopito_confuso}" class="float-delayed" title="Analisando gargalos..." '
            f'style="max-height: 72px; border-radius: 10px; border: 1px solid #2E2E2E; padding: 2px; background: #121212;">'
        )
    if masc_html:
        st.markdown(
            f'<div style="display: flex; align-items: center; justify-content: flex-end; gap: 8px; padding-top: 12px;">{masc_html}</div>',
            unsafe_allow_html=True
        )

col1, col2 = st.columns(2)
with col1:
    arq_atrib = st.file_uploader("1️⃣ Pasta ZIP — Atribuição de Entrega (br_assignment_task.zip)", type=["zip"])
with col2:
    arq_disp = st.file_uploader("2️⃣ Arquivo — Disponibilidade (work_preference_result.xlsx ou .zip)", type=["xlsx", "zip"])

st.markdown('</div>', unsafe_allow_html=True)

# ==============================================================================
# PROCESSAMENTO ANALÍTICO VIA DUCKDB
# ==============================================================================
if arq_atrib and arq_disp:
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("🚀 EXECUTAR CONFRONTO GERENCIAL", type="primary", use_container_width=True):
        with st.spinner("Extraindo bases, padronizando modais e calculando gargalos via DuckDB..."):
            try:
                with tempfile.TemporaryDirectory() as tmpdir:
                    dir_atrib = os.path.join(tmpdir, "atrib")
                    dir_disp = os.path.join(tmpdir, "disp")
                    os.makedirs(dir_atrib, exist_ok=True)
                    os.makedirs(dir_disp, exist_ok=True)

                    with zipfile.ZipFile(arq_atrib, 'r') as z1:
                        z1.extractall(dir_atrib)
                    path_atrib_glob = os.path.join(dir_atrib, "**", "*.csv")

                    if arq_disp.name.lower().endswith(".zip"):
                        with zipfile.ZipFile(arq_disp, 'r') as z2:
                            z2.extractall(dir_disp)
                        arquivos_xlsx = list(Path(dir_disp).rglob("*.xlsx"))
                        if not arquivos_xlsx:
                            raise FileNotFoundError("Nenhum arquivo .xlsx encontrado dentro do ZIP de disponibilidade.")
                        df_disp_tratado = pd.concat([processar_disponibilidade_xlsx(p) for p in arquivos_xlsx], ignore_index=True)
                    else:
                        df_disp_tratado = processar_disponibilidade_xlsx(arq_disp)

                    db_path = os.path.join(tmpdir, "confronto.duckdb")
                    con = duckdb.connect(database=db_path)
                    con.register("tbl_disponibilidade", df_disp_tratado)

                    if regra_modal == "Veículo Executado (fallback Planejado)":
                        expr_modal_bruto = f"""COALESCE(NULLIF(TRIM(CAST("{col_modal_atrib}" AS VARCHAR)), ''), TRIM(CAST("{col_modal_plan}" AS VARCHAR)), 'Motorista Sinergia')"""
                    else:
                        expr_modal_bruto = f"""COALESCE(NULLIF(TRIM(CAST("{col_modal_plan}" AS VARCHAR)), ''), 'Motorista Sinergia')"""

                    expr_modal_limpo = f"""
                        CASE 
                            WHEN UPPER(TRIM(REPLACE(REPLACE({expr_modal_bruto}, 'ZOF-', ''), '-AR', ''))) IN ('', 'NAN', 'NONE', 'NÃO INFORMADO', 'NAO INFORMADO', 'MOTORISTA SINERGIA')
                            THEN 'Motorista Sinergia'
                            ELSE UPPER(TRIM(REPLACE(REPLACE({expr_modal_bruto}, 'ZOF-', ''), '-AR', '')))
                        END
                    """

                    expr_data_iso = f"""
                        COALESCE(
                            STRFTIME(TRY_STRPTIME(SUBSTR(TRIM(CAST("{col_data_atrib}" AS VARCHAR)), 1, 10), '%d-%m-%Y'), '%Y-%m-%d'),
                            SUBSTR(TRIM(CAST("{col_data_atrib}" AS VARCHAR)), 1, 10)
                        )
                    """

                    if visao_cruzamento == "Diário (Data + Cluster + Modal)":
                        query = f"""
                        WITH base_limpa AS (
                            SELECT 
                                "{col_id_rota}" AS task_id,
                                {expr_data_iso} AS data_ref,
                                UPPER(TRIM(CAST("{col_cluster_atrib}" AS VARCHAR))) AS cluster,
                                {expr_modal_limpo} AS modal
                            FROM read_csv_auto('{path_atrib_glob}', delim='{separador}', all_varchar=True)
                            WHERE "{col_id_rota}" IS NOT NULL AND TRIM(CAST("{col_id_rota}" AS VARCHAR)) <> ''
                        ),
                        demanda_rotas AS (
                            SELECT 
                                data_ref,
                                cluster,
                                modal,
                                COUNT(DISTINCT task_id) AS qtd_rotas
                            FROM base_limpa
                            GROUP BY 1, 2, 3
                        ),
                        oferta_motoristas AS (
                            SELECT 
                                data_ref,
                                cluster,
                                modal,
                                COUNT(DISTINCT "Driver ID") AS qtd_motoristas
                            FROM tbl_disponibilidade
                            GROUP BY 1, 2, 3
                        )
                        SELECT 
                            COALESCE(d.data_ref, o.data_ref) AS Data,
                            COALESCE(d.cluster, o.cluster) AS Cluster,
                            COALESCE(d.modal, o.modal) AS Modal,
                            COALESCE(d.qtd_rotas, 0) AS Qtd_Rotas,
                            COALESCE(o.qtd_motoristas, 0) AS Motoristas_Disponiveis,
                            (COALESCE(o.qtd_motoristas, 0) - COALESCE(d.qtd_rotas, 0)) AS Saldo_Frota,
                            GREATEST(0, COALESCE(d.qtd_rotas, 0) - COALESCE(o.qtd_motoristas, 0)) AS Deficit_Rotas,
                            CASE 
                                WHEN COALESCE(d.qtd_rotas, 0) = 0 THEN 100.0
                                ELSE ROUND(LEAST(100.0, (COALESCE(o.qtd_motoristas, 0) * 100.0) / COALESCE(d.qtd_rotas, 0)), 1)
                            END AS Cobertura_Pct,
                            CASE 
                                WHEN COALESCE(o.qtd_motoristas, 0) = 0 AND COALESCE(d.qtd_rotas, 0) > 0 THEN 'SEM FROTA'
                                WHEN COALESCE(d.qtd_rotas, 0) > COALESCE(o.qtd_motoristas, 0) THEN 'GARGALO'
                                ELSE 'COBERTO'
                            END AS Status
                        FROM demanda_rotas d
                        FULL OUTER JOIN oferta_motoristas o 
                            ON d.data_ref = o.data_ref AND d.cluster = o.cluster AND d.modal = o.modal
                        ORDER BY Deficit_Rotas DESC, Saldo_Frota ASC, Data, Cluster, Modal;
                        """
                    else:
                        query = f"""
                        WITH base_limpa AS (
                            SELECT 
                                "{col_id_rota}" AS task_id,
                                UPPER(TRIM(CAST("{col_cluster_atrib}" AS VARCHAR))) AS cluster,
                                {expr_modal_limpo} AS modal
                            FROM read_csv_auto('{path_atrib_glob}', delim='{separador}', all_varchar=True)
                            WHERE "{col_id_rota}" IS NOT NULL AND TRIM(CAST("{col_id_rota}" AS VARCHAR)) <> ''
                        ),
                        demanda_rotas AS (
                            SELECT 
                                cluster,
                                modal,
                                COUNT(DISTINCT task_id) AS qtd_rotas
                            FROM base_limpa
                            GROUP BY 1, 2
                        ),
                        oferta_motoristas AS (
                            SELECT 
                                cluster,
                                modal,
                                COUNT(DISTINCT "Driver ID") AS qtd_motoristas_unicos,
                                COUNT(*) AS qtd_diarias_ofertadas
                            FROM tbl_disponibilidade
                            GROUP BY 1, 2
                        )
                        SELECT 
                            COALESCE(d.cluster, o.cluster) AS Cluster,
                            COALESCE(d.modal, o.modal) AS Modal,
                            COALESCE(d.qtd_rotas, 0) AS Qtd_Rotas,
                            COALESCE(o.qtd_motoristas_unicos, 0) AS Motoristas_Unicos,
                            COALESCE(o.qtd_diarias_ofertadas, 0) AS Diarias_Disponiveis_Periodo,
                            (COALESCE(o.qtd_diarias_ofertadas, 0) - COALESCE(d.qtd_rotas, 0)) AS Saldo_Frota,
                            GREATEST(0, COALESCE(d.qtd_rotas, 0) - COALESCE(o.qtd_diarias_ofertadas, 0)) AS Deficit_Rotas,
                            CASE 
                                WHEN COALESCE(d.qtd_rotas, 0) = 0 THEN 100.0
                                ELSE ROUND(LEAST(100.0, (COALESCE(o.qtd_diarias_ofertadas, 0) * 100.0) / COALESCE(d.qtd_rotas, 0)), 1)
                            END AS Cobertura_Pct,
                            CASE 
                                WHEN COALESCE(o.qtd_diarias_ofertadas, 0) = 0 AND COALESCE(d.qtd_rotas, 0) > 0 THEN 'SEM FROTA'
                                WHEN COALESCE(d.qtd_rotas, 0) > COALESCE(o.qtd_diarias_ofertadas, 0) THEN 'GARGALO'
                                ELSE 'COBERTO'
                            END AS Status
                        FROM demanda_rotas d
                        FULL OUTER JOIN oferta_motoristas o 
                            ON d.cluster = o.cluster AND d.modal = o.modal
                        ORDER BY Deficit_Rotas DESC, Saldo_Frota ASC, Cluster, Modal;
                        """

                    df_resultado = con.execute(query).df()
                    con.close()

                st.session_state["df_confronto"] = df_resultado
                st.session_state["visao_cruzamento"] = visao_cruzamento

            except Exception as e:
                st.error(f"❌ Erro ao processar os arquivos. Detalhe técnico: {e}")

# ==============================================================================
# DASHBOARD GERENCIAL MACRO & EXPORTAÇÃO EM PDF
# ==============================================================================
if "df_confronto" in st.session_state:
    df_res = st.session_state["df_confronto"]
    visao_atual = st.session_state.get("visao_cruzamento", visao_cruzamento)

    st.markdown("---")
    st.markdown('<div class="section-banner">🎯 Filtros Executivos &amp; Exportação para Gestão</div>', unsafe_allow_html=True)

    f1, f2, f3, f4 = st.columns([2, 2, 2, 2])
    with f1:
        clusters_disponiveis = ["TODOS"] + sorted(df_res["Cluster"].dropna().unique().tolist())
        filtro_cluster = st.selectbox("Região / Cluster", clusters_disponiveis)
    with f2:
        modais_disponiveis = ["TODOS"] + sorted(df_res["Modal"].dropna().unique().tolist())
        filtro_modal = st.selectbox("Modal / Veículo", modais_disponiveis)
    with f3:
        status_disponiveis = ["TODOS", "GARGALO", "SEM FROTA", "COBERTO"]
        filtro_status = st.selectbox("Status de Capacidade", status_disponiveis)
    with f4:
        st.markdown("<div style='padding-top: 26px;'></div>", unsafe_allow_html=True)

    df_filtrado = df_res.copy()
    if filtro_cluster != "TODOS":
        df_filtrado = df_filtrado[df_filtrado["Cluster"] == filtro_cluster]
    if filtro_modal != "TODOS":
        df_filtrado = df_filtrado[df_filtrado["Modal"] == filtro_modal]
    if filtro_status != "TODOS":
        df_filtrado = df_filtrado[df_filtrado["Status"] == filtro_status]

    total_rotas = int(df_filtrado["Qtd_Rotas"].sum())
    col_oferta = "Motoristas_Disponiveis" if "Motoristas_Disponiveis" in df_filtrado.columns else "Diarias_Disponiveis_Periodo"
    total_oferta = int(df_filtrado[col_oferta].sum())
    saldo_geral = total_oferta - total_rotas

    gargalos_df = df_filtrado[df_filtrado["Deficit_Rotas"] > 0].sort_values("Deficit_Rotas", ascending=False)
    total_deficit = int(gargalos_df["Deficit_Rotas"].sum()) if not gargalos_df.empty else 0
    regioes_gargalo = int(gargalos_df["Cluster"].nunique()) if not gargalos_df.empty else 0
    cobertura_macro = min(100.0, (total_oferta / total_rotas) * 100.0) if total_rotas > 0 else 100.0
    cor_saldo = "#00E676" if saldo_geral >= 0 else "#FF5252"
    cor_deficit = "#FF5252" if total_deficit > 0 else "#00E676"

    with f4:
        pdf_bytes = gerar_pdf_gerencial(
            df_filtrado, df_res, visao_atual, filtro_cluster, filtro_modal, filtro_status
        )
        st.download_button(
            label="📄 EXPORTAR RELATÓRIO PDF (GESTÃO)",
            data=pdf_bytes,
            file_name="relatorio_gerencial_rotas_vs_frota.pdf",
            mime="application/pdf",
            type="primary",
            use_container_width=True
        )

    # 5 KPIs Executivos (Sem contagem de pacotes)
    k1, k2, k3, k4, k5 = st.columns(5)
    with k1:
        st.markdown(
            '<div class="metric-card-gerencial">'
            '<div style="font-size: 0.76rem; color: #AAAAAA !important; font-weight: 700;">ROTAS NO PERÍODO</div>'
            f'<div class="metric-num" style="color: #EE4D2D !important;">{total_rotas:,}</div>'
            '</div>'.replace(",", "."),
            unsafe_allow_html=True
        )
    with k2:
        st.markdown(
            '<div class="metric-card-gerencial" style="animation-delay: 0.1s;">'
            '<div style="font-size: 0.76rem; color: #AAAAAA !important; font-weight: 700;">OFERTA DE FROTA</div>'
            f'<div class="metric-num" style="color: #00E676 !important;">{total_oferta:,}</div>'
            '</div>'.replace(",", "."),
            unsafe_allow_html=True
        )
    with k3:
        st.markdown(
            '<div class="metric-card-gerencial" style="animation-delay: 0.2s;">'
            '<div style="font-size: 0.76rem; color: #AAAAAA !important; font-weight: 700;">SALDO LÍQUIDO</div>'
            f'<div class="metric-num" style="color: {cor_saldo} !important;">{saldo_geral:+,}</div>'
            '</div>'.replace(",", "."),
            unsafe_allow_html=True
        )
    with k4:
        st.markdown(
            '<div class="metric-card-gerencial" style="animation-delay: 0.3s;">'
            '<div style="font-size: 0.76rem; color: #AAAAAA !important; font-weight: 700;">ROTAS EM GARGALO</div>'
            f'<div class="metric-num" style="color: {cor_deficit} !important;">{total_deficit:,}</div>'
            '</div>'.replace(",", "."),
            unsafe_allow_html=True
        )
    with k5:
        st.markdown(
            '<div class="metric-card-gerencial" style="animation-delay: 0.4s;">'
            '<div style="font-size: 0.76rem; color: #AAAAAA !important; font-weight: 700;">REGIÕES C/ GARGALO</div>'
            f'<div class="metric-num" style="color: #FFB74D !important;">{regioes_gargalo} ({cobertura_macro:.0f}%)</div>'
            '</div>'.replace(",", "."),
            unsafe_allow_html=True
        )

    # Visão Macro de Gargalos (Onde há menos modais disponíveis do que rotas)
    st.markdown('<div class="section-banner">🚨 Diagnóstico de Gargalos — Regiões &amp; Modais com Menor Disponibilidade que Rotas</div>', unsafe_allow_html=True)

    g_col1, g_col2 = st.columns([1.25, 1.35])
    with g_col1:
        if not gargalos_df.empty:
            fig_bar, ax_bar = plt.subplots(figsize=(6.5, 4.2))
            fig_bar.patch.set_facecolor("#1A1A1A")
            ax_bar.set_facecolor("#1A1A1A")

            top_chart = gargalos_df.head(10)
            rotulos_bar = [
                f"{str(c)} • {str(m)}"
                for c, m in zip(top_chart["Cluster"].tolist(), top_chart["Modal"].tolist())
            ][::-1]
            valores_bar = [float(v) for v in top_chart["Deficit_Rotas"].tolist()][::-1]

            ax_bar.barh(rotulos_bar, valores_bar, color="#EE4D2D", height=0.6)
            ax_bar.set_title("Top 10 Gargalos (Rotas Sem Cobertura de Frota)", color="#FFFFFF", fontsize=10.5, fontweight="bold")
            ax_bar.set_xlabel("Rotas Descobertas (Déficit)", color="#CCCCCC", fontsize=9)
            ax_bar.tick_params(colors="#EEEEEE", labelsize=8.5)
            for s in ["top", "right"]:
                ax_bar.spines[s].set_visible(False)
            for s in ["bottom", "left"]:
                ax_bar.spines[s].set_color("#3D3D3D")
            plt.tight_layout()
            st.pyplot(fig_bar, use_container_width=True)
            plt.close(fig_bar)
        else:
            st.success("Nenhum gargalo identificado no filtro selecionado.")

    with g_col2:
        if not gargalos_df.empty:
            cols_gargalo = [c for c in ["Data", "Cluster", "Modal", "Qtd_Rotas", col_oferta, "Deficit_Rotas", "Cobertura_Pct", "Status"] if c in gargalos_df.columns]
            st.dataframe(gargalos_df[cols_gargalo], use_container_width=True, hide_index=True, height=340)
        else:
            st.info("Todas as regiões e modais possuem disponibilidade igual ou superior ao volume de rotas.")

    # Tabela Consolidada Geral
    st.markdown('<div class="section-banner">📊 Tabela Gerencial Consolidada — Rotas vs. Disponibilidade</div>', unsafe_allow_html=True)
    st.dataframe(df_filtrado, use_container_width=True, hide_index=True)

    # Exportação complementar em Excel
    excel_path = os.path.join(tempfile.gettempdir(), "confronto_gerencial_rotas_vs_frota.xlsx")
    df_filtrado.to_excel(excel_path, index=False)
    with open(excel_path, "rb") as f:
        st.download_button(
            label="📥 BAIXAR TABELA EM EXCEL (.XLSX)",
            data=f,
            file_name="confronto_gerencial_rotas_vs_frota.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            type="secondary"
        )
