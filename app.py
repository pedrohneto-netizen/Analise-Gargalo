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
# CSS CUSTOMIZADO (IDENTIDADE VISUAL DARK / SHOPEE NEON)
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

    /* Oculta o botão "Manage app" e a barra superior do Streamlit Cloud */
    [data-testid="manage-app-button"],
    .stAppDeployButton,
    button[kind="manageApp"],
    #MainMenu,
    [data-testid="stToolbar"],
    [data-testid="stHeaderActionElements"] {
        display: none !important;
        visibility: hidden !important;
    }

    /* Menu Lateral Dark */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #161616 0%, #0A0A0A 100%) !important;
        border-right: 2px solid var(--shopee-orange) !important;
        box-shadow: 4px 0 20px rgba(238, 77, 45, 0.25) !important;
    }

    /* Força Full Dark em Inputs, Selectbox, DateInput e Pop-ups (Modais) */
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

    /* Menu suspenso (Dropdowns abertos) e Janela Modal (@st.dialog) */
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

    /* Botão Primário Laranja Neon */
    button[kind="primary"] {
        background: linear-gradient(90deg, #EE4D2D 0%, #FF5722 100%) !important;
        color: #FFFFFF !important;
        border: none !important;
        font-weight: 700 !important;
        box-shadow: 0 0 15px rgba(238, 77, 45, 0.45) !important;
        transition: all 0.2s ease-in-out !important;
    }
    button[kind="primary"]:hover {
        box-shadow: 0 0 24px rgba(255, 87, 34, 0.75) !important;
        transform: translateY(-1px);
    }

    /* Botões secundários (Filtros KPI, Reset, Download) */
    button[kind="secondary"] {
        background-color: #1E1E1E !important;
        color: #FFFFFF !important;
        border: 1px solid #3A3A3A !important;
    }
    button[kind="secondary"]:hover {
        border-color: #EE4D2D !important;
        color: #EE4D2D !important;
    }

    /* Expanders e Alertas */
    [data-testid="stExpander"] {
        background-color: #1A1A1A !important;
        border: 1px solid #2E2E2E !important;
        border-radius: 10px !important;
    }

    /* Labels e textos */
    label, p, span, h1, h2, h3, h4 {
        color: #EEEEEE !important;
    }

    .sidebar-neon-card {
        background: #1E1E1E;
        border: 1px solid var(--shopee-orange);
        border-radius: 12px;
        padding: 14px;
        margin-bottom: 16px;
        box-shadow: 0 0 12px rgba(238, 77, 45, 0.35);
        text-align: center;
    }

    .sidebar-title {
        color: #FFFFFF !important;
        font-weight: 800;
        font-size: 1.05rem;
    }

    .sidebar-badge-prod {
        background: linear-gradient(90deg, #00C853 0%, #00E676 100%);
        color: #121212 !important;
        font-size: 0.72rem;
        font-weight: 800;
        padding: 3px 10px;
        border-radius: 6px;
        display: inline-block;
        margin-top: 4px;
        box-shadow: 0 0 8px rgba(0, 230, 118, 0.4);
    }

    .metric-card-gerencial {
        background: #1E1E1E;
        border: 1px solid #2D2D2D;
        border-radius: 12px;
        padding: 14px 18px;
        text-align: center;
        box-shadow: 0 4px 12px rgba(0,0,0,0.3);
        transition: border-color 0.2s ease;
    }
    .metric-card-gerencial:hover {
        border-color: var(--shopee-orange);
    }

    .metric-num {
        font-size: 1.8rem;
        font-weight: 800;
        margin-top: 4px;
    }

    .login-box {
        background: linear-gradient(135deg, #1A1A1A 0%, #260A02 100%);
        border: 2px solid #EE4D2D;
        border-radius: 18px;
        padding: 32px;
        box-shadow: 0 0 30px rgba(238, 77, 45, 0.35);
        margin-top: 30px;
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


img_logo_oficial = (
    get_base64_image_cached('Formula 1_2_2.jpg')
    or get_base64_image_cached('Formula 1_2.jpg')
    or get_base64_image_cached('formula_1_2_2.jpg')
)
img_shopito_entregador = (
    get_base64_image_cached('GIF-21-entregador.jpg')
    or get_base64_image_cached('GIF-21-entregador.png')
)

# ==============================================================================
# BARRA LATERAL: BRANDING & MAPEAMENTO DE COLUNAS
# ==============================================================================
with st.sidebar:
    logo_html = f'<img src="{img_logo_oficial}" style="max-width: 100%; border-radius: 8px; margin-bottom: 10px;">' if img_logo_oficial else ''
    st.markdown(f"""
    <div class="sidebar-neon-card">
        {logo_html}
        <div class="sidebar-title">CONFRONTO LOGÍSTICO</div>
        <div class="sidebar-badge-prod">MOTOR DUCKDB ATIVO</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### ⚙️ Parâmetros dos CSVs")
    separador = st.selectbox("Separador dos arquivos", options=[";", ",", "\t", "|"], index=0)

    with st.expander("📦 Colunas: Atribuição (Rotas)", expanded=True):
        col_id_rota = st.text_input("ID da Rota", value="id_rota")
        col_cluster_atrib = st.text_input("Cluster / Região", value="cluster")
        col_modal_atrib = st.text_input("Tipo de Veículo / Modal", value="tipo_veiculo")

    with st.expander("🚚 Colunas: Disponibilidade (Frota)", expanded=True):
        col_id_mot = st.text_input("ID do Motorista / Placa", value="id_motorista")
        col_cluster_disp = st.text_input("Região Atendida", value="regiao")
        col_modal_disp = st.text_input("Modal / Veículo", value="modal")

    if img_shopito_entregador:
        st.markdown(f"""
        <div style="text-align: center; margin-top: 20px;">
            <img src="{img_shopito_entregador}" style="max-width: 130px; border-radius: 12px; border: 1px solid #EE4D2D;">
        </div>
        """, unsafe_allow_html=True)

# ==============================================================================
# CABEÇALHO PRINCIPAL & UPLOAD DOS ARQUIVOS
# ==============================================================================
st.markdown("""
<div style="border-bottom: 2px solid #EE4D2D; padding-bottom: 12px; margin-bottom: 24px;">
    <h1 style="margin: 0; font-weight: 800; letter-spacing: -0.5px;">
        CONFRONTO DE <span style="color: #EE4D2D;">ATRIBUIÇÃO vs. DISPONIBILIDADE</span>
    </h1>
    <p style="margin: 4px 0 0 0; color: #AAAAAA !important; font-size: 0.92rem;">
        Cruzamento massivo por <b>Cluster</b> e <b>Tipo de Veículo (Modal)</b> diretamente de pastas compactadas (.zip)
    </p>
</div>
""", unsafe_allow_html=True)

col1, col2 = st.columns(2)
with col1:
    zip_atrib = st.file_uploader("1️⃣ Pasta ZIP — Atribuição de Entrega (Rotas/Pacotes)", type=["zip"])
with col2:
    zip_disp = st.file_uploader("2️⃣ Pasta ZIP — Disponibilidade (Motoristas)", type=["zip"])

# ==============================================================================
# PROCESSAMENTO ANALÍTICO VIA DUCKDB
# ==============================================================================
if zip_atrib and zip_disp:
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("🚀 EXECUTAR CONFRONTO DE BASES", type="primary", use_container_width=True):
        with st.spinner("Extraindo arquivos ZIP e cruzando milhões de registros via DuckDB..."):
            try:
                with tempfile.TemporaryDirectory() as tmpdir:
                    dir_atrib = os.path.join(tmpdir, "atrib")
                    dir_disp = os.path.join(tmpdir, "disp")
                    os.makedirs(dir_atrib, exist_ok=True)
                    os.makedirs(dir_disp, exist_ok=True)

                    with zipfile.ZipFile(zip_atrib, 'r') as z1:
                        z1.extractall(dir_atrib)

                    with zipfile.ZipFile(zip_disp, 'r') as z2:
                        z2.extractall(dir_disp)

                    path_atrib_glob = os.path.join(dir_atrib, "**", "*.csv")
                    path_disp_glob = os.path.join(dir_disp, "**", "*.csv")

                    # Conecta em disco temporário para processar bases gigantes sem estourar RAM
                    db_path = os.path.join(tmpdir, "confronto.duckdb")
                    con = duckdb.connect(database=db_path)

                    query = f"""
                    WITH demanda_rotas AS (
                        SELECT 
                            UPPER(TRIM(CAST("{col_cluster_atrib}" AS VARCHAR))) AS cluster,
                            UPPER(TRIM(CAST("{col_modal_atrib}" AS VARCHAR))) AS modal,
                            COUNT(DISTINCT "{col_id_rota}") AS qtd_rotas,
                            COUNT(*) AS qtd_pacotes
                        FROM read_csv_auto('{path_atrib_glob}', delim='{separador}', all_varchar=True)
                        GROUP BY 1, 2
                    ),
                    oferta_motoristas AS (
                        SELECT 
                            UPPER(TRIM(CAST("{col_cluster_disp}" AS VARCHAR))) AS cluster,
                            UPPER(TRIM(CAST("{col_modal_disp}" AS VARCHAR))) AS modal,
                            COUNT(DISTINCT "{col_id_mot}") AS qtd_motoristas
                        FROM read_csv_auto('{path_disp_glob}', delim='{separador}', all_varchar=True)
                        GROUP BY 1, 2
                    )
                    SELECT 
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
                        ON d.cluster = o.cluster AND d.modal = o.modal
                    ORDER BY Cluster, Modal;
                    """

                    df_resultado = con.execute(query).df()
                    con.close()

                # Salva o resultado no session_state para permitir filtros sem reprocessar os ZIPs
                st.session_state["df_confronto"] = df_resultado

            except Exception as e:
                st.error(f"❌ Erro ao processar os arquivos. Verifique os nomes das colunas na barra lateral. Detalhe técnico: {e}")

# ==============================================================================
# PAINEL GERENCIAL DE RESULTADOS (PERSISTENTE NA SESSÃO)
# ==============================================================================
if "df_confronto" in st.session_state:
    df_res = st.session_state["df_confronto"]

    st.markdown("---")
    
    # Filtros rápidos em tela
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

    # KPIs utilizando as classes .metric-card-gerencial do seu CSS
    total_rotas = int(df_filtrado["Qtd_Rotas"].sum())
    total_pacotes = int(df_filtrado["Total_Pacotes"].sum())
    total_motoristas = int(df_filtrado["Motoristas_Disponiveis"].sum())
    saldo_geral = int(df_filtrado["Saldo_Frota"].sum())
    cor_saldo = "#00E676" if saldo_geral >= 0 else "#FF5252"

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(f"""
        <div class="metric-card-gerencial">
            <div style="font-size: 0.82rem; color: #AAAAAA !important; font-weight: 600;">ROTAS NO PERÍODO</div>
            <div class="metric-num" style="color: #EE4D2D !important;">{total_rotas:,}</div>
        </div>
        """.replace(",", "."), unsafe_allow_html=True)
    with k2:
        st.markdown(f"""
        <div class="metric-card-gerencial">
            <div style="font-size: 0.82rem; color: #AAAAAA !important; font-weight: 600;">PACOTES EXPEDIDOS</div>
            <div class="metric-num" style="color: #FFFFFF !important;">{total_pacotes:,}</div>
        </div>
        """.replace(",", "."), unsafe_allow_html=True)
    with k3:
        st.markdown(f"""
        <div class="metric-card-gerencial">
            <div style="font-size: 0.82rem; color: #AAAAAA !important; font-weight: 600;">MOTORISTAS DISPONÍVEIS</div>
            <div class="metric-num" style="color: #00E676 !important;">{total_motoristas:,}</div>
        </div>
        """.replace(",", "."), unsafe_allow_html=True)
    with k4:
        st.markdown(f"""
        <div class="metric-card-gerencial">
            <div style="font-size: 0.82rem; color: #AAAAAA !important; font-weight: 600;">SALDO DE FROTA</div>
            <div class="metric-num" style="color: {cor_saldo} !important;">{saldo_geral:+,}</div>
        </div>
        """.replace(",", "."), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Tabela Consolidada
    st.dataframe(df_filtrado, use_container_width=True, hide_index=True)

    # Exportação para Excel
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
