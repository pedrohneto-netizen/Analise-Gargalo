import streamlit as st
import zipfile
import os
import tempfile
import base64
from pathlib import Path
import duckdb
import pandas as pd

# Configuração da página
st.set_page_config(
    page_title="Confronto Logístico | Rotas vs Frota",
    page_icon="🚚",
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
            transform: translateY(-8px) rotate(0.8deg);
        }
    }

    @keyframes floatCardEntrance {
        0% {
            opacity: 0;
            transform: translateY(28px) scale(0.96);
            filter: blur(4px);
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
            transform: translateY(36px) scale(0.92);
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
            transform: translateY(-24px) scale(0.97);
        }
    }

    @keyframes pulseGlow {
        0%, 100% {
            box-shadow: 0 0 14px rgba(238, 77, 45, 0.30);
        }
        50% {
            box-shadow: 0 0 26px rgba(255, 87, 34, 0.60);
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
        padding: 14px 18px;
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
        font-size: 1.8rem;
        font-weight: 800;
        margin-top: 4px;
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


img_shopito_confuso = (
    get_base64_image_cached('Shopito Notebook - Confuso_2.png')
    or get_base64_image_cached('Shopito Notebook - Confuso.png')
)
img_shopito_entregador = (
    get_base64_image_cached('GIF-21-entregador_2.jpg')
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
    intro_confuso_tag = (
        f'<img src="{img_shopito_confuso}" class="float-slow" '
        f'style="max-height: 115px; border-radius: 12px; background: #FFFFFF; padding: 6px;">'
        if img_shopito_confuso else ''
    )
    intro_entregador_tag = (
        f'<img src="{img_shopito_entregador}" class="float-delayed" '
        f'style="max-height: 115px; border-radius: 12px; border: 1px solid #EE4D2D;">'
        if img_shopito_entregador else ''
    )
    intro_html = (
        '<div class="intro-floating-overlay">'
        '<div class="intro-floating-card">'
        f'<div class="shopee-brand-row">{SHOPEE_BAG_SVG}<span class="shopee-brand-text">Shopee Logistics</span></div>'
        '<div style="font-size: 1.35rem; font-weight: 800; color: #FFFFFF !important; margin-top: 6px;">'
        'CONFRONTO DE <span style="color: #EE4D2D !important;">ROTAS &amp; FROTA</span>'
        '</div>'
        '<div style="font-size: 0.86rem; color: #CCCCCC !important; margin-top: 6px;">'
        'Sincronizando bases massivas por Cluster e Modal...'
        '</div>'
        f'<div class="intro-sprites">{intro_confuso_tag}{intro_entregador_tag}</div>'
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
    df_exploded['modal'] = df_exploded['Vehicle Type'].astype(str).str.strip().str.upper()
    df_exploded['data_ref'] = pd.to_datetime(df_exploded['Data_Ref']).dt.strftime('%Y-%m-%d')
    
    df_exploded = df_exploded[df_exploded['cluster'] != '']
    return df_exploded[['Driver ID', 'data_ref', 'cluster', 'modal']]

# ==============================================================================
# BARRA LATERAL: BRANDING & PARÂMETROS
# ==============================================================================
with st.sidebar:
    confuso_html = (
        f'<img src="{img_shopito_confuso}" class="float-slow" '
        f'style="max-width: 120px; border-radius: 10px; background: #FFFFFF; padding: 4px; margin: 4px auto 8px auto; display: block;">'
        if img_shopito_confuso else ''
    )
    sidebar_card_html = (
        '<div class="sidebar-neon-card">'
        f'<div class="shopee-brand-row">{SHOPEE_BAG_SVG}<span class="shopee-brand-text">Shopee</span></div>'
        f'{confuso_html}'
        '<div class="sidebar-title">CONFRONTO LOGÍSTICO</div>'
        '<div class="sidebar-badge-prod">MOTOR DUCKDB ATIVO</div>'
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
        help="Usa 'Vehicle Type' e, se estiver vazio, assume 'Planned Vehicle Type'."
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
            f'<img src="{img_shopito_entregador}" class="float-delayed" style="max-width: 135px; border-radius: 10px; border: 1px solid #EE4D2D;">'
            '<div class="shopito-caption">Frota &amp; Expedição SPX</div>'
            '</div>'
        )
        st.markdown(entregador_sidebar_html, unsafe_allow_html=True)

# ==============================================================================
# CABEÇALHO PRINCIPAL & UPLOAD DOS ARQUIVOS (PALCO FLUTUANTE)
# ==============================================================================
st.markdown('<div class="floating-stage">', unsafe_allow_html=True)

col_titulo, col_masc = st.columns([6, 1.4])
with col_titulo:
    header_html = (
        '<div style="border-bottom: 2px solid #EE4D2D; padding-bottom: 12px; margin-bottom: 24px;">'
        '<div style="display: flex; align-items: center; gap: 10px; margin-bottom: 4px;">'
        f'{SHOPEE_BAG_SVG}'
        '<span style="font-size: 0.9rem; font-weight: 700; color: #EE4D2D !important; letter-spacing: 0.6px;">SHOPEE LOGISTICS • OPERAÇÕES</span>'
        '</div>'
        '<h1 style="margin: 0; font-weight: 800; letter-spacing: -0.5px;">'
        'CONFRONTO DE <span style="color: #EE4D2D;">ATRIBUIÇÃO vs. DISPONIBILIDADE</span>'
        '</h1>'
        '<p style="margin: 6px 0 0 0; color: #AAAAAA !important; font-size: 0.92rem;">'
        'Análise massiva de rotas expedidas (<code>br_assignment_task</code>) contra a disponibilidade de frota (<code>work_preference</code>)'
        '</p>'
        '</div>'
    )
    st.markdown(header_html, unsafe_allow_html=True)

with col_masc:
    masc_html = ""
    if img_shopito_confuso:
        masc_html += (
            f'<img src="{img_shopito_confuso}" class="float-slow" title="Analisando bases..." '
            f'style="max-height: 70px; border-radius: 8px; border: 1px solid #2E2E2E; padding: 2px; background: #FFFFFF;">'
        )
    if img_shopito_entregador:
        masc_html += (
            f'<img src="{img_shopito_entregador}" class="float-delayed" title="Disponibilidade de frota" '
            f'style="max-height: 70px; border-radius: 8px; border: 1px solid #EE4D2D; padding: 2px; background: #1A1A1A;">'
        )
    if masc_html:
        st.markdown(
            f'<div style="display: flex; align-items: center; justify-content: flex-end; gap: 8px; padding-top: 14px;">{masc_html}</div>',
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
    if st.button("🚀 EXECUTAR CONFRONTO DE BASES", type="primary", use_container_width=True):
        with st.spinner("Extraindo CSVs gigantes, normalizando modais e cruzando bases via DuckDB..."):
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
                        expr_modal_bruto = f"""COALESCE(NULLIF(TRIM(CAST("{col_modal_atrib}" AS VARCHAR)), ''), TRIM(CAST("{col_modal_plan}" AS VARCHAR)), 'NÃO INFORMADO')"""
                    else:
                        expr_modal_bruto = f"""COALESCE(NULLIF(TRIM(CAST("{col_modal_plan}" AS VARCHAR)), ''), 'NÃO INFORMADO')"""

                    expr_modal_limpo = f"""REPLACE(REPLACE(UPPER({expr_modal_bruto}), 'ZOF-', ''), '-AR', '')"""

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
                                COUNT(DISTINCT task_id) AS qtd_rotas,
                                COUNT(*) AS qtd_pacotes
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
                            COALESCE(d.qtd_pacotes, 0) AS Total_Pacotes,
                            COALESCE(o.qtd_motoristas, 0) AS Motoristas_Disponiveis,
                            (COALESCE(o.qtd_motoristas, 0) - COALESCE(d.qtd_rotas, 0)) AS Saldo_Frota,
                            CASE 
                                WHEN COALESCE(o.qtd_motoristas, 0) = 0 THEN 'SEM MOTORISTA'
                                WHEN COALESCE(d.qtd_rotas, 0) > COALESCE(o.qtd_motoristas, 0) THEN 'DEFICIT'
                                ELSE 'OK'
                            END AS Status
                        FROM demanda_rotas d
                        FULL OUTER JOIN oferta_motoristas o 
                            ON d.data_ref = o.data_ref AND d.cluster = o.cluster AND d.modal = o.modal
                        ORDER BY Data, Cluster, Modal;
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
                                COUNT(DISTINCT task_id) AS qtd_rotas,
                                COUNT(*) AS qtd_pacotes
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
                            COALESCE(d.qtd_pacotes, 0) AS Total_Pacotes,
                            COALESCE(o.qtd_motoristas_unicos, 0) AS Motoristas_Unicos_Atendem,
                            COALESCE(o.qtd_diarias_ofertadas, 0) AS Diarias_Disponiveis_Periodo,
                            (COALESCE(o.qtd_diarias_ofertadas, 0) - COALESCE(d.qtd_rotas, 0)) AS Saldo_Frota,
                            CASE 
                                WHEN COALESCE(o.qtd_motoristas_unicos, 0) = 0 THEN 'SEM MOTORISTA'
                                WHEN COALESCE(d.qtd_rotas, 0) > COALESCE(o.qtd_diarias_ofertadas, 0) THEN 'DEFICIT'
                                ELSE 'OK'
                            END AS Status
                        FROM demanda_rotas d
                        FULL OUTER JOIN oferta_motoristas o 
                            ON d.cluster = o.cluster AND d.modal = o.modal
                        ORDER BY Cluster, Modal;
                        """

                    df_resultado = con.execute(query).df()
                    con.close()

                st.session_state["df_confronto"] = df_resultado

            except Exception as e:
                st.error(f"❌ Erro ao processar os arquivos. Detalhe técnico: {e}")

# ==============================================================================
# PAINEL GERENCIAL DE RESULTADOS
# ==============================================================================
if "df_confronto" in st.session_state:
    df_res = st.session_state["df_confronto"]
    st.markdown("---")

    f1, f2, f3 = st.columns(3)
    with f1:
        clusters_disponiveis = ["TODOS"] + sorted(df_res["Cluster"].dropna().unique().tolist())
        filtro_cluster = st.selectbox("Filtrar por Cluster", clusters_disponiveis)
    with f2:
        modais_disponiveis = ["TODOS"] + sorted(df_res["Modal"].dropna().unique().tolist())
        filtro_modal = st.selectbox("Filtrar por Modal", modais_disponiveis)
    with f3:
        status_disponiveis = ["TODOS", "DEFICIT", "SEM MOTORISTA", "OK"]
        filtro_status = st.selectbox("Filtrar por Status", status_disponiveis)

    df_filtrado = df_res.copy()
    if filtro_cluster != "TODOS":
        df_filtrado = df_filtrado[df_filtrado["Cluster"] == filtro_cluster]
    if filtro_modal != "TODOS":
        df_filtrado = df_filtrado[df_filtrado["Modal"] == filtro_modal]
    if filtro_status != "TODOS":
        df_filtrado = df_filtrado[df_filtrado["Status"] == filtro_status]

    total_rotas = int(df_filtrado["Qtd_Rotas"].sum())
    total_pacotes = int(df_filtrado["Total_Pacotes"].sum())
    col_mot_kpi = "Motoristas_Disponiveis" if "Motoristas_Disponiveis" in df_filtrado.columns else "Diarias_Disponiveis_Periodo"
    total_motoristas = int(df_filtrado[col_mot_kpi].sum())
    saldo_geral = int(df_filtrado["Saldo_Frota"].sum())
    cor_saldo = "#00E676" if saldo_geral >= 0 else "#FF5252"

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(
            '<div class="metric-card-gerencial">'
            '<div style="font-size: 0.82rem; color: #AAAAAA !important; font-weight: 600;">ROTAS EXPEDIDAS (TASK ID)</div>'
            f'<div class="metric-num" style="color: #EE4D2D !important;">{total_rotas:,}</div>'
            '</div>'.replace(",", "."),
            unsafe_allow_html=True
        )
    with k2:
        st.markdown(
            '<div class="metric-card-gerencial" style="animation-delay: 0.15s;">'
            '<div style="font-size: 0.82rem; color: #AAAAAA !important; font-weight: 600;">PACOTES EXPEDIDOS</div>'
            f'<div class="metric-num" style="color: #FFFFFF !important;">{total_pacotes:,}</div>'
            '</div>'.replace(",", "."),
            unsafe_allow_html=True
        )
    with k3:
        st.markdown(
            '<div class="metric-card-gerencial" style="animation-delay: 0.3s;">'
            '<div style="font-size: 0.82rem; color: #AAAAAA !important; font-weight: 600;">OFERTA DE FROTA</div>'
            f'<div class="metric-num" style="color: #00E676 !important;">{total_motoristas:,}</div>'
            '</div>'.replace(",", "."),
            unsafe_allow_html=True
        )
    with k4:
        st.markdown(
            '<div class="metric-card-gerencial" style="animation-delay: 0.45s;">'
            '<div style="font-size: 0.82rem; color: #AAAAAA !important; font-weight: 600;">SALDO DE FROTA</div>'
            f'<div class="metric-num" style="color: {cor_saldo} !important;">{saldo_geral:+,}</div>'
            '</div>'.replace(",", "."),
            unsafe_allow_html=True
        )

    st.markdown("<br>", unsafe_allow_html=True)
    st.dataframe(df_filtrado, use_container_width=True, hide_index=True)

    excel_path = os.path.join(tempfile.gettempdir(), "confronto_rotas_vs_disponibilidade.xlsx")
    df_filtrado.to_excel(excel_path, index=False)

    with open(excel_path, "rb") as f:
        st.download_button(
            label="📥 BAIXAR CONSOLIDADO EM EXCEL (.XLSX)",
            data=f,
            file_name="confronto_rotas_vs_disponibilidade.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            type="secondary"
        )
