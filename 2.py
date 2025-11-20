import streamlit as st
import pandas as pd
import numpy as np
import yfinance as yf
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
from scipy import stats
from statsmodels.tsa.stattools import adfuller
from statsmodels.stats.diagnostic import acorr_ljungbox
import warnings
warnings.filterwarnings('ignore')

# =====================================================================
# CONFIGURACIÓN DE PÁGINA
# =====================================================================
st.set_page_config(
    page_title="Análisis de Portafolios - USTA",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================================
# CSS PERSONALIZADO
# =====================================================================
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
    
    * {
        font-family: 'Inter', sans-serif;
    }
    
    :root {
        --usta-blue: #002D72;
        --usta-gold: #FDB813;
        --usta-light: #F8FAFC;
        --usta-dark: #1A1A1A;
        --success: #10B981;
        --warning: #F59E0B;
        --danger: #EF4444;
        --info: #3B82F6;
    }

    .main-header {
        background: linear-gradient(135deg, var(--usta-blue) 0%, #003C91 100%);
        padding: 2.5rem;
        border-radius: 15px;
        margin-bottom: 2rem;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
        text-align: center;
        position: relative;
        overflow: hidden;
    }
    
    .main-header::before {
        content: '';
        position: absolute;
        top: -50%;
        right: -50%;
        width: 200%;
        height: 200%;
        background: radial-gradient(circle, rgba(255,255,255,0.1) 0%, transparent 70%);
        animation: pulse 15s ease-in-out infinite;
    }
    
    @keyframes pulse {
        0%, 100% { transform: scale(1); opacity: 0.5; }
        50% { transform: scale(1.1); opacity: 0.8; }
    }

    .main-title {
        color: #FFFFFF !important;
        font-size: 2.8rem;
        font-weight: 800;
        margin: 0;
        text-transform: uppercase;
        letter-spacing: 2px;
        position: relative;
        z-index: 1;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
    }

    .subtitle {
        color: #E2E8F0;
        font-size: 1.2rem;
        font-weight: 400;
        margin-top: 0.5rem;
        position: relative;
        z-index: 1;
    }

    .metric-card {
        background: white;
        padding: 1.5rem;
        border-radius: 12px;
        border-left: 5px solid var(--usta-gold);
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        transition: all 0.3s ease;
        text-align: center;
        height: 100%;
    }

    .metric-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 8px 25px rgba(0,0,0,0.15);
        border-left-width: 8px;
    }

    .metric-value {
        font-size: 2.5rem;
        font-weight: 800;
        color: var(--usta-blue);
        margin: 0.5rem 0;
        line-height: 1;
    }

    .metric-label {
        font-size: 0.9rem;
        color: #64748B;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-bottom: 0.5rem;
    }

    .metric-sublabel {
        font-size: 0.85rem;
        color: #94A3B8;
        font-weight: 500;
        margin-top: 0.5rem;
    }

    .kpi-box {
        background: linear-gradient(135deg, #ffffff 0%, #f7fafc 100%);
        padding: 1.5rem;
        border-radius: 12px;
        border: 2px solid #E2E8F0;
        text-align: center;
        transition: all 0.3s ease;
        height: 100%;
    }

    .kpi-box:hover {
        border-color: var(--usta-gold);
        transform: translateY(-3px);
        box-shadow: 0 6px 20px rgba(253, 184, 19, 0.3);
    }

    .kpi-value {
        font-size: 2rem;
        font-weight: 800;
        color: var(--usta-blue);
        margin: 0.5rem 0;
    }

    .kpi-label {
        font-size: 0.85rem;
        color: #475569;
        font-weight: 600;
        text-transform: uppercase;
    }

    .insight-box {
        background: linear-gradient(135deg, #EBF8FF 0%, #E0F2FE 100%);
        padding: 1.5rem;
        border-radius: 12px;
        border-left: 5px solid var(--info);
        margin: 1.5rem 0;
        box-shadow: 0 4px 10px rgba(59, 130, 246, 0.1);
    }

    .insight-title {
        color: var(--usta-blue);
        font-weight: 700;
        font-size: 1.15rem;
        margin-bottom: 0.8rem;
        display: flex;
        align-items: center;
    }

    .insight-text {
        color: #1E293B;
        font-size: 0.95rem;
        line-height: 1.7;
    }

    .insight-box.success {
        background: linear-gradient(135deg, #D1FAE5 0%, #A7F3D0 100%);
        border-left-color: var(--success);
    }

    .insight-box.warning {
        background: linear-gradient(135deg, #FEF3C7 0%, #FDE68A 100%);
        border-left-color: var(--warning);
    }

    .insight-box.danger {
        background: linear-gradient(135deg, #FEE2E2 0%, #FECACA 100%);
        border-left-color: var(--danger);
    }

    .section-divider {
        height: 3px;
        background: linear-gradient(90deg, var(--usta-blue) 0%, var(--usta-gold) 50%, var(--usta-blue) 100%);
        margin: 2rem 0;
        border-radius: 10px;
    }

    .stats-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
        gap: 1rem;
        margin: 1.5rem 0;
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #F8FAFC 0%, #EFF6FF 100%);
        border-right: 3px solid #E2E8F0;
    }

    .sidebar-logo {
        text-align: center;
        padding: 1rem;
        margin-bottom: 1rem;
    }

    .stButton>button {
        background: linear-gradient(135deg, var(--usta-gold) 0%, #E0A600 100%);
        color: var(--usta-blue);
        border-radius: 8px;
        border: none;
        padding: 0.75rem 1.5rem;
        font-weight: 700;
        font-size: 0.95rem;
        transition: all 0.3s ease;
        width: 100%;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        box-shadow: 0 4px 10px rgba(253, 184, 19, 0.3);
    }

    .stButton>button:hover {
        background: linear-gradient(135deg, #E0A600 0%, #C79100 100%);
        color: white;
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(253, 184, 19, 0.5);
    }

    [data-baseweb="tag"] {
        background-color: rgba(0, 45, 114, 0.75) !important;
        color: #FFFFFF !important;
        border-radius: 6px !important;
        padding: 0.25rem 0.75rem !important;
        font-weight: 600 !important;
    }

    h1, h2, h3, h4 {
        color: var(--usta-blue) !important;
        font-weight: 700 !important;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 0.5rem;
    }

    .stTabs [data-baseweb="tab"] {
        background-color: #F1F5F9;
        border-radius: 8px 8px 0 0;
        padding: 0.75rem 1.5rem;
        font-weight: 600;
        transition: all 0.3s ease;
    }

    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, var(--usta-blue) 0%, #003C91 100%);
        color: white !important;
    }

    .dataframe-container {
        background: white;
        padding: 1rem;
        border-radius: 12px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.08);
        margin: 1rem 0;
    }

    .recommendation-box {
        background: linear-gradient(135deg, #FEF3C7 0%, #FDE68A 100%);
        border: 3px solid var(--warning);
        border-radius: 15px;
        padding: 2rem;
        margin: 2rem 0;
        box-shadow: 0 8px 25px rgba(245, 158, 11, 0.2);
    }

    .recommendation-title {
        color: #92400E;
        font-size: 1.5rem;
        font-weight: 800;
        margin-bottom: 1rem;
        text-transform: uppercase;
    }

    .recommendation-text {
        color: #78350F;
        font-size: 1.05rem;
        line-height: 1.8;
    }

    .portfolio-card {
        background: white;
        border-radius: 15px;
        padding: 2rem;
        box-shadow: 0 4px 20px rgba(0,0,0,0.1);
        margin: 1rem 0;
        transition: all 0.3s ease;
    }

    .portfolio-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 8px 30px rgba(0,0,0,0.15);
    }

    .portfolio-header {
        font-size: 1.5rem;
        font-weight: 800;
        color: var(--usta-blue);
        margin-bottom: 1.5rem;
        padding-bottom: 0.5rem;
        border-bottom: 3px solid var(--usta-gold);
    }

    .comparison-table {
        background: white;
        border-radius: 12px;
        overflow: hidden;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
    }

    .loading-spinner {
        text-align: center;
        padding: 3rem;
        color: var(--usta-blue);
        font-size: 1.2rem;
    }

    .footer {
        text-align: center;
        color: #64748B;
        padding: 3rem 1rem;
        margin-top: 4rem;
        border-top: 2px solid #E2E8F0;
        background: linear-gradient(180deg, transparent 0%, #F8FAFC 100%);
    }

    .footer-title {
        font-weight: 700;
        font-size: 1.1rem;
        color: var(--usta-blue);
        margin-bottom: 0.5rem;
    }

    .badge {
        display: inline-block;
        padding: 0.35rem 0.75rem;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }

    .badge-success {
        background-color: #D1FAE5;
        color: #065F46;
    }

    .badge-warning {
        background-color: #FEF3C7;
        color: #92400E;
    }

    .badge-danger {
        background-color: #FEE2E2;
        color: #991B1B;
    }

    .badge-info {
        background-color: #DBEAFE;
        color: #1E40AF;
    }
    </style>
""", unsafe_allow_html=True)

# =====================================================================
# FUNCIONES DE UTILIDAD
# =====================================================================
@st.cache_data
def cargar_datos(tickers, start_date, end_date):
    """Descarga datos históricos de Yahoo Finance"""
    try:
        data = yf.download(tickers, start=start_date, end=end_date, progress=False)["Close"]
        data = data.dropna()
        return data
    except Exception as e:
        st.error(f"Error al descargar datos: {e}")
        return None

@st.cache_data
def calcular_metricas(raw_data):
    """Calcula rendimientos y estadísticos anualizados"""
    returns = raw_data.pct_change().dropna()
    mean_annual = returns.mean() * 252
    std_annual = returns.std() * np.sqrt(252)
    cov_annual = returns.cov() * 252
    return returns, mean_annual, std_annual, cov_annual

def calcular_portafolio(returns, assets, weights):
    """Calcula métricas de un portafolio"""
    ret_port = returns[assets].dot(weights)
    mean_port = ret_port.mean() * 252
    std_port = ret_port.std() * np.sqrt(252)
    var_port = ret_port.var() * 252
    return ret_port, mean_port, std_port, var_port

def calcular_frontera_eficiente(assets, mean_returns, cov_matrix, n=501):
    """Calcula la frontera eficiente para dos activos"""
    w1 = np.linspace(0, 1, n)
    rendimientos = []
    riesgos = []
    sharpe_ratios = []
    
    for weight in w1:
        weights = np.array([weight, 1-weight])
        # mean_returns[assets] devolverá una Serie con 2 elementos
        ret = np.dot(weights, mean_returns[assets])
        risk = np.sqrt(np.dot(weights.T, np.dot(cov_matrix.loc[assets, assets], weights)))
        sharpe = ret / risk if risk > 0 else 0
        
        rendimientos.append(ret)
        riesgos.append(risk)
        sharpe_ratios.append(sharpe)
    
    return np.array(riesgos), np.array(rendimientos), np.array(sharpe_ratios), w1

def calcular_var_cvar(returns, confidence_level=0.95):
    """Calcula Value at Risk y Conditional VaR (diario)"""
    var = np.percentile(returns, (1 - confidence_level) * 100)
    cvar = returns[returns <= var].mean() if np.any(returns <= var) else var
    return var, cvar

def test_normalidad(serie, nombre):
    """Realiza pruebas de normalidad"""
    from scipy.stats import jarque_bera, shapiro
    
    jb_stat, jb_pvalue = jarque_bera(serie)
    
    return {
        'nombre': nombre,
        'jarque_bera_stat': jb_stat,
        'jarque_bera_pvalue': jb_pvalue,
        'es_normal': jb_pvalue > 0.05
    }

def calcular_drawdown(returns):
    """Calcula el drawdown máximo"""
    cumulative = (1 + returns).cumprod()
    running_max = cumulative.expanding().max()
    drawdown = (cumulative - running_max) / running_max
    max_drawdown = drawdown.min()
    return drawdown, max_drawdown

def safe_div(a, b):
    return a / b if b and b != 0 else np.nan

# =====================================================================
# HEADER
# =====================================================================
st.markdown("""
<div class="main-header">
    <h1 class="main-title">Análisis de Portafolios de Inversión</h1>
    <p class="subtitle">Acciones Colombianas EC, AVAL, CIB | Período 2017-2021 | Universidad Santo Tomás</p>
</div>
""", unsafe_allow_html=True)

# =====================================================================
# SIDEBAR
# =====================================================================
st.sidebar.markdown("""
<div class="sidebar-logo">
    <h2 style="color: var(--usta-blue); margin: 0;">USTA</h2>
    <p style="color: #64748B; font-size: 0.85rem; margin: 0;">Teoria de Riesgo</p>
</div>
""", unsafe_allow_html=True)

st.sidebar.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

st.sidebar.markdown("### CONFIGURACIÓN DEL ANÁLISIS")

# Selección de fechas
col1, col2 = st.sidebar.columns(2)
with col1:
    start_date = st.date_input(
        "Fecha Inicio",
        value=datetime(2017, 1, 1),
        min_value=datetime(2015, 1, 1),
        max_value=datetime(2021, 12, 31)
    )

with col2:
    end_date = st.date_input(
        "Fecha Fin",
        value=datetime(2021, 12, 31),
        min_value=datetime(2015, 1, 1),
        max_value=datetime(2023, 12, 31)
    )

st.sidebar.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

# Configuración de portafolios
st.sidebar.markdown("### COMPOSICIÓN DE PORTAFOLIOS")

st.sidebar.markdown("**Portafolio I: EC + AVAL**")
peso_ec_p1 = st.sidebar.slider(
    "Peso EC (%)",
    min_value=0,
    max_value=100,
    value=70,
    step=5,
    key="p1"
)
st.sidebar.caption(f"AVAL: {100-peso_ec_p1}%")

st.sidebar.markdown("**Portafolio II: EC + CIB**")
peso_ec_p2 = st.sidebar.slider(
    "Peso EC (%)",
    min_value=0,
    max_value=100,
    value=40,
    step=5,
    key="p2"
)
st.sidebar.caption(f"CIB: {100-peso_ec_p2}%")

st.sidebar.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

# Parámetros avanzados
with st.sidebar.expander("PARÁMETROS AVANZADOS"):
    tasa_libre_riesgo = st.number_input(
        "Tasa Libre de Riesgo Anual",
        min_value=0.0,
        max_value=0.10,
        value=0.0125,
        step=0.0025,
        format="%.4f"
    )
    
    nivel_confianza_var = st.slider(
        "Nivel de Confianza VaR (%)",
        min_value=90,
        max_value=99,
        value=95,
        step=1
    )
    
    puntos_frontera = st.slider(
        "Resolución Frontera Eficiente",
        min_value=100,
        max_value=1000,
        value=501,
        step=100
    )

st.sidebar.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

if st.sidebar.button("ACTUALIZAR DATOS", use_container_width=True):
    st.cache_data.clear()
    st.rerun()

# =====================================================================
# CARGA Y PROCESAMIENTO DE DATOS
# =====================================================================
tickers = ["EC", "AVAL", "CIB"]

with st.spinner("Descargando datos de mercado..."):
    try:
        raw_all = yf.download(tickers, start=start_date, end=end_date)

        if raw_all is None or raw_all.empty:
            st.error("❌ No se pudieron cargar los datos de Yahoo Finance.")
            st.stop()

        # 🔥 Nos quedamos SOLO con los precios de cierre
        raw_data = raw_all["Close"].dropna()

        if raw_data.empty:
            st.error("❌ Los datos descargados no contienen precios de cierre.")
            st.stop()

        st.success("Datos cargados correctamente ✔")

    except Exception as e:
        st.error("❌ Error inesperado al intentar cargar datos")
        st.write(e)
        st.stop()

if raw_data is not None and not raw_data.empty:
    # Calcular métricas base
    returns, mean_annual, std_annual, cov_annual = calcular_metricas(raw_data)
    
    # Calcular portafolios
    w1 = np.array([peso_ec_p1/100, (100-peso_ec_p1)/100])
    w2 = np.array([peso_ec_p2/100, (100-peso_ec_p2)/100])
    
    ret_port1, mean_port1, std_port1, var_port1 = calcular_portafolio(returns, ["EC", "AVAL"], w1)
    ret_port2, mean_port2, std_port2, var_port2 = calcular_portafolio(returns, ["EC", "CIB"], w2)
    
    # Calcular Sharpe Ratios (proteger división por cero)
    sharpe_p1 = safe_div((mean_port1 - tasa_libre_riesgo), std_port1)
    sharpe_p2 = safe_div((mean_port2 - tasa_libre_riesgo), std_port2)
    
    # Calcular VaR y CVaR
    var_p1, cvar_p1 = calcular_var_cvar(ret_port1, nivel_confianza_var/100)
    var_p2, cvar_p2 = calcular_var_cvar(ret_port2, nivel_confianza_var/100)
    
    # Calcular drawdowns
    dd_p1, max_dd_p1 = calcular_drawdown(ret_port1)
    dd_p2, max_dd_p2 = calcular_drawdown(ret_port2)
    
    # Calcular retornos acumulados
    cumulative_ret1 = (1 + ret_port1).cumprod()
    cumulative_ret2 = (1 + ret_port2).cumprod()
    
    # =====================================================================
    # TABS PRINCIPALES
    # =====================================================================
    tabs = st.tabs([
    " Resumen Ejecutivo",
    " Activos Individuales",
    " Análisis de Portafolios",
    " Frontera Eficiente",
    " Análisis de Riesgo",
    " Modelo CAPM",
    " Pruebas Estadísticas",
    " Modelo GARCH",
    " Recomendaciones"
])
    
    # =====================================================================
    # TAB 1: RESUMEN EJECUTIVO
    # =====================================================================
    with tabs[0]:
        st.markdown("## PANEL DE INDICADORES CLAVE")
        
        # KPIs Principales
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            dias_analisis = (end_date - start_date).days
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Período de Análisis</div>
                <div class="metric-value">{dias_analisis}</div>
                <div class="metric-sublabel">días de mercado</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Activos en Análisis</div>
                <div class="metric-value">{len(tickers)}</div>
                <div class="metric-sublabel">EC | AVAL | CIB</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            mejor_activo = mean_annual.idxmax()
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Mayor Rendimiento</div>
                <div class="metric-value">{mean_annual.max()*100:.2f}%</div>
                <div class="metric-sublabel">{mejor_activo}</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            menor_riesgo = std_annual.idxmin()
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Menor Volatilidad</div>
                <div class="metric-value">{std_annual.min()*100:.2f}%</div>
                <div class="metric-sublabel">{menor_riesgo}</div>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
        
        # Comparación de Portafolios
        st.markdown("## COMPARACIÓN DE PORTAFOLIOS")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown('<div class="portfolio-card">', unsafe_allow_html=True)
            st.markdown(f'<div class="portfolio-header">PORTAFOLIO I: EC-AVAL ({peso_ec_p1}/{100-peso_ec_p1})</div>', unsafe_allow_html=True)
            
            subcol1, subcol2, subcol3 = st.columns(3)
            
            with subcol1:
                st.markdown(f"""
                <div class="kpi-box">
                    <div class="kpi-label">Rendimiento</div>
                    <div class="kpi-value">{mean_port1*100:.2f}%</div>
                </div>
                """, unsafe_allow_html=True)
            
            with subcol2:
                st.markdown(f"""
                <div class="kpi-box">
                    <div class="kpi-label">Volatilidad</div>
                    <div class="kpi-value">{std_port1*100:.2f}%</div>
                </div>
                """, unsafe_allow_html=True)
            
            with subcol3:
                st.markdown(f"""
                <div class="kpi-box">
                    <div class="kpi-label">Sharpe</div>
                    <div class="kpi-value">{(sharpe_p1 if not np.isnan(sharpe_p1) else 0):.3f}</div>
                </div>
                """, unsafe_allow_html=True)
            
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col2:
            st.markdown('<div class="portfolio-card">', unsafe_allow_html=True)
            st.markdown(f'<div class="portfolio-header">PORTAFOLIO II: EC-CIB ({peso_ec_p2}/{100-peso_ec_p2})</div>', unsafe_allow_html=True)
            
            subcol1, subcol2, subcol3 = st.columns(3)
            
            with subcol1:
                st.markdown(f"""
                <div class="kpi-box">
                    <div class="kpi-label">Rendimiento</div>
                    <div class="kpi-value">{mean_port2*100:.2f}%</div>
                </div>
                """, unsafe_allow_html=True)
            
            with subcol2:
                st.markdown(f"""
                <div class="kpi-box">
                    <div class="kpi-label">Volatilidad</div>
                    <div class="kpi-value">{std_port2*100:.2f}%</div>
                </div>
                """, unsafe_allow_html=True)
            
            with subcol3:
                st.markdown(f"""
                <div class="kpi-box">
                    <div class="kpi-label">Sharpe</div>
                    <div class="kpi-value">{(sharpe_p2 if not np.isnan(sharpe_p2) else 0):.3f}</div>
                </div>
                """, unsafe_allow_html=True)
            
            st.markdown('</div>', unsafe_allow_html=True)
        
        st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
        
        # Gráfico comparativo principal
        st.markdown("## EVOLUCIÓN HISTÓRICA DE PORTAFOLIOS")
        
        fig_evol = go.Figure()
        
        fig_evol.add_trace(go.Scatter(
            x=cumulative_ret1.index,
            y=cumulative_ret1.values,
            mode='lines',
            name='Portafolio I',
            line=dict(color='#002D72', width=3),
            fill='tozeroy',
            fillcolor='rgba(0, 45, 114, 0.1)',
            hovertemplate='<b>Portafolio I</b><br>Fecha: %{x}<br>Valor: %{y:.3f}<extra></extra>'
        ))
        
        fig_evol.add_trace(go.Scatter(
            x=cumulative_ret2.index,
            y=cumulative_ret2.values,
            mode='lines',
            name='Portafolio II',
            line=dict(color='#10B981', width=3),
            fill='tozeroy',
            fillcolor='rgba(16, 185, 129, 0.1)',
            hovertemplate='<b>Portafolio II</b><br>Fecha: %{x}<br>Valor: %{y:.3f}<extra></extra>'
        ))
        
        fig_evol.update_layout(
            title="Retorno Acumulado (Base = 1)",
            xaxis_title="Fecha",
            yaxis_title="Valor Acumulado",
            height=500,
            hovermode='x unified',
            template='plotly_white',
            legend=dict(
                yanchor="top",
                y=0.99,
                xanchor="left",
                x=0.01,
                bgcolor="rgba(255, 255, 255, 0.9)"
            )
        )
        
        st.plotly_chart(fig_evol, use_container_width=True)
        
        # Insights clave
        st.markdown("## INSIGHTS PRINCIPALES")
        
        col1, col2 = st.columns(2)
        
        with col1:
            mejor_portafolio = "Portafolio I" if mean_port1 > mean_port2 else "Portafolio II"
            diferencia_rend = abs(mean_port1 - mean_port2) * 100
            
            badge_class = "success" if mejor_portafolio == "Portafolio I" else "info"
            
            st.markdown(f"""
            <div class="insight-box {badge_class}">
                <div class="insight-title">Portafolio Superior por Rendimiento</div>
                <div class="insight-text">
                    El <strong>{mejor_portafolio}</strong> genera un rendimiento superior de 
                    <strong>{diferencia_rend:.2f} puntos porcentuales</strong> anuales. 
                    Esta diferencia representa un impacto significativo en el valor del portafolio 
                    a largo plazo, especialmente cuando se considera el efecto del interés compuesto.
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            diferencia_riesgo = abs(std_port1 - std_port2) * 100
            riesgo_similar = diferencia_riesgo < 2.0
            
            badge_class = "success" if riesgo_similar else "warning"
            
            st.markdown(f"""
            <div class="insight-box {badge_class}">
                <div class="insight-title">Análisis de Volatilidad</div>
                <div class="insight-text">
                    Ambos portafolios presentan niveles de riesgo {'similares' if riesgo_similar else 'diferentes'}, 
                    con una diferencia de <strong>{diferencia_riesgo:.2f}%</strong> en volatilidad anual. 
                    Esto permite una comparación directa basada en rendimiento, ya que el riesgo asumido 
                    es prácticamente equivalente.
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        # Métricas adicionales
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown(f"""
            <div class="insight-box">
                <div class="insight-title">Valor Final Simulado</div>
                <div class="insight-text">
                    Una inversión inicial de <strong>$10,000</strong> habría crecido a:<br>
                    <span class="badge badge-info">Port I: ${cumulative_ret1.iloc[-1] * 10000:,.0f}</span><br>
                    <span class="badge badge-success">Port II: ${cumulative_ret2.iloc[-1] * 10000:,.0f}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class="insight-box">
                <div class="insight-title">Máxima Caída (Drawdown)</div>
                <div class="insight-text">
                    <strong>Portafolio I:</strong> {max_dd_p1*100:.2f}%<br>
                    <strong>Portafolio II:</strong> {max_dd_p2*100:.2f}%<br>
                    <span class="badge badge-warning">Pérdida máxima histórica</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown(f"""
            <div class="insight-box">
                <div class="insight-title">Eficiencia de Riesgo-Retorno</div>
                <div class="insight-text">
                    <strong>Ratio Sharpe Port I:</strong> {(sharpe_p1 if not np.isnan(sharpe_p1) else 0):.3f}<br>
                    <strong>Ratio Sharpe Port II:</strong> {(sharpe_p2 if not np.isnan(sharpe_p2) else 0):.3f}<br>
                    <span class="badge badge-info">Mayor es mejor</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    # =====================================================================
    # TAB 2: ACTIVOS INDIVIDUALES
    # =====================================================================
    with tabs[1]:
        st.markdown("## PERFIL DE ACTIVOS INDIVIDUALES")
        
        # Tabla comparativa
        df_activos = pd.DataFrame({
            'Activo': ['EC - Ecopetrol', 'AVAL - Grupo Aval', 'CIB - Bancolombia'],
            'Rendimiento Anual (%)': [mean_annual['EC']*100, mean_annual['AVAL']*100, mean_annual['CIB']*100],
            'Volatilidad (%)': [std_annual['EC']*100, std_annual['AVAL']*100, std_annual['CIB']*100],
            'Ratio Sharpe': [
                safe_div(mean_annual['EC']-tasa_libre_riesgo, std_annual['EC']),
                safe_div(mean_annual['AVAL']-tasa_libre_riesgo, std_annual['AVAL']),
                safe_div(mean_annual['CIB']-tasa_libre_riesgo, std_annual['CIB'])
            ],
            'Perfil': ['Agresivo', 'Conservador', 'Moderado']
        })
        
        st.markdown('<div class="dataframe-container">', unsafe_allow_html=True)
        st.dataframe(
            df_activos.style.format({
                'Rendimiento Anual (%)': '{:.2f}',
                'Volatilidad (%)': '{:.2f}',
                'Ratio Sharpe': '{:.3f}'
            }).background_gradient(subset=['Rendimiento Anual (%)'], cmap='RdYlGn')
            .background_gradient(subset=['Volatilidad (%)'], cmap='YlOrRd'),
            use_container_width=True,
            hide_index=True
        )
        st.markdown('</div>', unsafe_allow_html=True)
        
        st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
        
        # Gráfico Riesgo-Retorno
        st.markdown("## MAPA RIESGO-RETORNO")
        
        fig_scatter = go.Figure()
        
        colors = {'EC': '#002D72', 'AVAL': '#FDB813', 'CIB': '#10B981'}
        
        for ticker in tickers:
            fig_scatter.add_trace(go.Scatter(
                x=[std_annual[ticker]*100],
                y=[mean_annual[ticker]*100],
                mode='markers+text',
                name=ticker,
                text=[ticker],
                textposition="top center",
                textfont=dict(size=14, color=colors[ticker]),
                marker=dict(
                    size=25,
                    color=colors[ticker],
                    symbol='diamond',
                    line=dict(color='white', width=2)
                ),
                hovertemplate=f'<b>{ticker}</b><br>Riesgo: %{{x:.2f}}%<br>Rendimiento: %{{y:.2f}}%<extra></extra>'
            ))
        
        fig_scatter.update_layout(
            title="Perfil de Riesgo-Retorno por Activo",
            xaxis_title="Volatilidad Anual (%)",
            yaxis_title="Rendimiento Esperado Anual (%)",
            height=500,
            hovermode='closest',
            template='plotly_white',
            showlegend=True
        )
        
        st.plotly_chart(fig_scatter, use_container_width=True)
        
        # Serie temporal
        st.markdown("## EVOLUCIÓN DE RENDIMIENTOS DIARIOS")
        
        fig_time = go.Figure()
        
        for col in returns.columns:
            fig_time.add_trace(go.Scatter(
                x=returns.index,
                y=returns[col]*100,
                mode='lines',
                name=col,
                line=dict(width=1.5, color=colors[col]),
                opacity=0.8,
                hovertemplate=f'<b>{col}</b><br>%{{x}}<br>Retorno: %{{y:.3f}}%<extra></extra>'
            ))
        
        fig_time.update_layout(
            title="Rendimientos Diarios Históricos (2017-2021)",
            xaxis_title="Fecha",
            yaxis_title="Rendimiento Diario (%)",
            height=500,
            hovermode='x unified',
            template='plotly_white'
        )
        
        st.plotly_chart(fig_time, use_container_width=True)
        
        st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
        
        # Matriz de correlación
        st.markdown("## MATRIZ DE CORRELACIÓN")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            corr_matrix = returns.corr()
            
            fig_corr = go.Figure(data=go.Heatmap(
                z=corr_matrix.values,
                x=corr_matrix.columns,
                y=corr_matrix.columns,
                colorscale='RdBu_r',
                zmid=0,
                text=corr_matrix.values,
                texttemplate='%{text:.3f}',
                textfont={"size": 16, "color": "black"},
                colorbar=dict(title="Correlación"),
                hovertemplate='%{x} vs %{y}<br>Correlación: %{z:.3f}<extra></extra>'
            ))
            
            fig_corr.update_layout(
                title="Correlaciones entre Activos",
                height=400,
                template='plotly_white'
            )
            
            st.plotly_chart(fig_corr, use_container_width=True)
        
        with col2:
            st.markdown("""
            <div class="insight-box">
                <div class="insight-title">Interpretación</div>
                <div class="insight-text">
                    <strong>Correlaciones Positivas</strong><br>
                    Las tres acciones muestran correlaciones positivas entre 0.4 y 0.7, 
                    indicando que tienden a moverse en la misma dirección.<br><br>
                    
                    <strong>Implicaciones:</strong><br>
                    • Diversificación limitada dentro del mercado colombiano<br>
                    • Beneficios moderados al combinar activos<br>
                    • Riesgo sistemático compartido
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        # Distribuciones
        st.markdown("## DISTRIBUCIÓN DE RENDIMIENTOS")
        
        fig_dist = go.Figure()
        
        for ticker in tickers:
            fig_dist.add_trace(go.Histogram(
                x=returns[ticker]*100,
                name=ticker,
                opacity=0.6,
                nbinsx=50,
                histnorm='probability density'
            ))
        
        fig_dist.update_layout(
            title="Distribución de Rendimientos Diarios",
            xaxis_title="Rendimiento Diario (%)",
            yaxis_title="Densidad de Probabilidad",
            height=400,
            barmode='overlay',
            template='plotly_white'
        )
        
        st.plotly_chart(fig_dist, use_container_width=True)
    
    # =====================================================================
    # TAB 3: ANÁLISIS DE PORTAFOLIOS
    # =====================================================================
    with tabs[2]:
        st.markdown("## ANÁLISIS DETALLADO DE PORTAFOLIOS")
        
        col1, col2 = st.columns(2)
        
        # Portafolio I
        with col1:
            st.markdown('<div class="portfolio-card">', unsafe_allow_html=True)
            st.markdown(f'<div class="portfolio-header">PORTAFOLIO I</div>', unsafe_allow_html=True)
            
            # Composición
            fig_pie1 = go.Figure(data=[go.Pie(
                labels=['EC', 'AVAL'],
                values=[peso_ec_p1, 100-peso_ec_p1],
                hole=.5,
                marker=dict(colors=['#002D72', '#FDB813']),
                textinfo='label+percent',
                textfont_size=14,
                hovertemplate='<b>%{label}</b><br>%{percent}<extra></extra>'
            )])
            
            fig_pie1.update_layout(
                title=f"Composición: EC {peso_ec_p1}% | AVAL {100-peso_ec_p1}%",
                height=300,
                showlegend=True,
                template='plotly_white'
            )
            
            st.plotly_chart(fig_pie1, use_container_width=True)
            
            # Métricas
            st.markdown("#### Métricas de Desempeño")
            
            subcol1, subcol2 = st.columns(2)
            with subcol1:
                st.metric("Rendimiento Esperado", f"{mean_port1*100:.2f}%", 
                         delta=f"{(mean_port1-mean_port2)*100:.2f}% vs Port II")
                st.metric("Volatilidad Anual", f"{std_port1*100:.2f}%",
                         delta=f"{(std_port1-std_port2)*100:.2f}% vs Port II")
            
            with subcol2:
                st.metric("Ratio Sharpe", f"{(sharpe_p1 if not np.isnan(sharpe_p1) else 0):.3f}",
                         delta=f"{( (sharpe_p1 if not np.isnan(sharpe_p1) else 0) - (sharpe_p2 if not np.isnan(sharpe_p2) else 0) ):.3f} vs Port II")
                st.metric("Drawdown Máximo", f"{max_dd_p1*100:.2f}%",
                         delta=f"{(max_dd_p1-max_dd_p2)*100:.2f}% vs Port II")
            
            # Evolución
            fig_evol1 = go.Figure()
            
            fig_evol1.add_trace(go.Scatter(
                x=cumulative_ret1.index,
                y=cumulative_ret1.values,
                mode='lines',
                name='Valor Acumulado',
                line=dict(color='#002D72', width=3),
                fill='tozeroy',
                fillcolor='rgba(0, 45, 114, 0.1)'
            ))
            
            fig_evol1.update_layout(
                title="Evolución del Valor",
                xaxis_title="Fecha",
                yaxis_title="Valor (Base=1)",
                height=300,
                template='plotly_white',
                showlegend=False
            )
            
            st.plotly_chart(fig_evol1, use_container_width=True)
            
            st.markdown('</div>', unsafe_allow_html=True)
        
        # Portafolio II
        with col2:
            st.markdown('<div class="portfolio-card">', unsafe_allow_html=True)
            st.markdown(f'<div class="portfolio-header">PORTAFOLIO II</div>', unsafe_allow_html=True)
            
            # Composición
            fig_pie2 = go.Figure(data=[go.Pie(
                labels=['EC', 'CIB'],
                values=[peso_ec_p2, 100-peso_ec_p2],
                hole=.5,
                marker=dict(colors=['#002D72', '#10B981']),
                textinfo='label+percent',
                textfont_size=14,
                hovertemplate='<b>%{label}</b><br>%{percent}<extra></extra>'
            )])
            
            fig_pie2.update_layout(
                title=f"Composición: EC {peso_ec_p2}% | CIB {100-peso_ec_p2}%",
                height=300,
                showlegend=True,
                template='plotly_white'
            )
            
            st.plotly_chart(fig_pie2, use_container_width=True)
            
            # Métricas
            st.markdown("#### Métricas de Desempeño")
            
            subcol1, subcol2 = st.columns(2)
            with subcol1:
                st.metric("Rendimiento Esperado", f"{mean_port2*100:.2f}%",
                         delta=f"{(mean_port2-mean_port1)*100:.2f}% vs Port I")
                st.metric("Volatilidad Anual", f"{std_port2*100:.2f}%",
                         delta=f"{(std_port2-std_port1)*100:.2f}% vs Port I")
            
            with subcol2:
                st.metric("Ratio Sharpe", f"{(sharpe_p2 if not np.isnan(sharpe_p2) else 0):.3f}",
                         delta=f"{( (sharpe_p2 if not np.isnan(sharpe_p2) else 0) - (sharpe_p1 if not np.isnan(sharpe_p1) else 0) ):.3f} vs Port I")
                # CORRECCIÓN: antes restaba max_dd_p2 - max_dd_p2, lo corregí a max_dd_p2 - max_dd_p1
                st.metric("Drawdown Máximo", f"{max_dd_p2*100:.2f}%",
                         delta=f"{(max_dd_p2-max_dd_p1)*100:.2f}% vs Port I")
            
            # Evolución
            fig_evol2 = go.Figure()
            
            fig_evol2.add_trace(go.Scatter(
                x=cumulative_ret2.index,
                y=cumulative_ret2.values,
                mode='lines',
                name='Valor Acumulado',
                line=dict(color='#10B981', width=3),
                fill='tozeroy',
                fillcolor='rgba(16, 185, 129, 0.1)'
            ))
            
            fig_evol2.update_layout(
                title="Evolución del Valor",
                xaxis_title="Fecha",
                yaxis_title="Valor (Base=1)",
                height=300,
                template='plotly_white',
                showlegend=False
            )
            
            st.plotly_chart(fig_evol2, use_container_width=True)
            
            st.markdown('</div>', unsafe_allow_html=True)
        
        st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
        
        # Análisis de Drawdowns
        st.markdown("## ANÁLISIS DE DRAWDOWNS")
        
        fig_dd = go.Figure()
        
        fig_dd.add_trace(go.Scatter(
            x=dd_p1.index,
            y=dd_p1.values*100,
            mode='lines',
            name='Portafolio I',
            line=dict(color='#002D72', width=2),
            fill='tozeroy',
            fillcolor='rgba(0, 45, 114, 0.2)'
        ))
        
        fig_dd.add_trace(go.Scatter(
            x=dd_p2.index,
            y=dd_p2.values*100,
            mode='lines',
            name='Portafolio II',
            line=dict(color='#10B981', width=2),
            fill='tozeroy',
            fillcolor='rgba(16, 185, 129, 0.2)'
        ))
        
        fig_dd.update_layout(
            title="Drawdowns Históricos",
            xaxis_title="Fecha",
            yaxis_title="Drawdown (%)",
            height=400,
            hovermode='x unified',
            template='plotly_white'
        )
        
        st.plotly_chart(fig_dd, use_container_width=True)
        
        st.markdown(f"""
        <div class="insight-box warning">
            <div class="insight-title">Análisis de Máximas Caídas</div>
            <div class="insight-text">
                El <strong>Portafolio I</strong> experimentó una caída máxima de <strong>{max_dd_p1*100:.2f}%</strong>, 
                mientras que el <strong>Portafolio II</strong> tuvo un drawdown de <strong>{max_dd_p2*100:.2f}%</strong>. 
                Estas caídas máximas suelen ocurrir durante períodos de crisis de mercado, como la registrada en 2020 
                debido a la pandemia COVID-19.
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Tabla comparativa
        st.markdown("## TABLA COMPARATIVA COMPLETA")
        
        df_comp = pd.DataFrame({
            'Métrica': [
                'Rendimiento Anual (%)',
                'Volatilidad Anual (%)',
                'Ratio Sharpe',
                f'VaR ({nivel_confianza_var}%)',
                f'CVaR ({nivel_confianza_var}%)',
                'Drawdown Máximo (%)',
                'Valor Final ($1000)'
            ],
            'Portafolio I': [
                mean_port1*100,
                std_port1*100,
                (sharpe_p1 if not np.isnan(sharpe_p1) else 0),
                var_p1*100,
                cvar_p1*100,
                max_dd_p1*100,
                cumulative_ret1.iloc[-1] * 1000
            ],
            'Portafolio II': [
                mean_port2*100,
                std_port2*100,
                (sharpe_p2 if not np.isnan(sharpe_p2) else 0),
                var_p2*100,
                cvar_p2*100,
                max_dd_p2*100,
                cumulative_ret2.iloc[-1] * 1000
            ]
        })
        
        df_comp['Diferencia'] = df_comp['Portafolio I'] - df_comp['Portafolio II']
        
        st.markdown('<div class="dataframe-container">', unsafe_allow_html=True)
        st.dataframe(
            df_comp.style.format({
                'Portafolio I': '{:.2f}',
                'Portafolio II': '{:.2f}',
                'Diferencia': '{:.2f}'
            }).background_gradient(subset=['Diferencia'], cmap='RdYlGn', vmin=-5, vmax=5),
            use_container_width=True,
            hide_index=True
        )
        st.markdown('</div>', unsafe_allow_html=True)
    
    # =====================================================================
    # TAB 4: FRONTERA EFICIENTE
    # =====================================================================
    with tabs[3]:
        st.markdown("## FRONTERA EFICIENTE DE MARKOWITZ")
        
        # Calcular fronteras
        risk_I, ret_I, sharpe_I, w_I = calcular_frontera_eficiente(
            ["EC", "AVAL"], mean_annual, cov_annual, puntos_frontera
        )
        risk_II, ret_II, sharpe_II, w_II = calcular_frontera_eficiente(
            ["EC", "CIB"], mean_annual, cov_annual, puntos_frontera
        )
        
        # Encontrar puntos óptimos
        idx_min_var_I = np.argmin(risk_I)
        idx_max_sharpe_I = np.argmax(sharpe_I)
        
        idx_min_var_II = np.argmin(risk_II)
        idx_max_sharpe_II = np.argmax(sharpe_II)
        
        # Gráfico principal
        fig_frontera = go.Figure()
        
        # Frontera EC-AVAL
        fig_frontera.add_trace(go.Scatter(
            x=risk_I*100,
            y=ret_I*100,
            mode='lines',
            name='Frontera EC-AVAL',
            line=dict(color='royalblue', width=4),
            hovertemplate='Riesgo: %{x:.2f}%<br>Rendimiento: %{y:.2f}%<extra></extra>'
        ))
        
        # Frontera EC-CIB
        fig_frontera.add_trace(go.Scatter(
            x=risk_II*100,
            y=ret_II*100,
            mode='lines',
            name='Frontera EC-CIB',
            line=dict(color='green', width=4),
            hovertemplate='Riesgo: %{x:.2f}%<br>Rendimiento: %{y:.2f}%<extra></extra>'
        ))
        
        # Puntos de mínima varianza
        fig_frontera.add_trace(go.Scatter(
            x=[risk_I[idx_min_var_I]*100, risk_II[idx_min_var_II]*100],
            y=[ret_I[idx_min_var_I]*100, ret_II[idx_min_var_II]*100],
            mode='markers',
            name='Mínima Varianza',
            marker=dict(size=12, color='purple', symbol='circle', line=dict(color='white', width=2)),
            hovertemplate='<b>Mínima Varianza</b><br>Riesgo: %{x:.2f}%<br>Rendimiento: %{y:.2f}%<extra></extra>'
        ))
        
        # Puntos de máximo Sharpe
        fig_frontera.add_trace(go.Scatter(
            x=[risk_I[idx_max_sharpe_I]*100, risk_II[idx_max_sharpe_II]*100],
            y=[ret_I[idx_max_sharpe_I]*100, ret_II[idx_max_sharpe_II]*100],
            mode='markers',
            name='Máximo Sharpe',
            marker=dict(size=12, color='gold', symbol='star', line=dict(color='black', width=2)),
            hovertemplate='<b>Máximo Sharpe</b><br>Riesgo: %{x:.2f}%<br>Rendimiento: %{y:.2f}%<extra></extra>'
        ))
        
        # Portafolio I
        fig_frontera.add_trace(go.Scatter(
            x=[std_port1*100],
            y=[mean_port1*100],
            mode='markers',
            name='Portafolio I (Actual)',
            marker=dict(size=18, color='red', symbol='diamond', line=dict(color='white', width=3)),
            hovertemplate='<b>Portafolio I</b><br>Riesgo: %{x:.2f}%<br>Rendimiento: %{y:.2f}%<extra></extra>'
        ))
        
        # Portafolio II
        fig_frontera.add_trace(go.Scatter(
            x=[std_port2*100],
            y=[mean_port2*100],
            mode='markers',
            name='Portafolio II (Actual)',
            marker=dict(size=18, color='orange', symbol='diamond', line=dict(color='white', width=3)),
            hovertemplate='<b>Portafolio II</b><br>Riesgo: %{x:.2f}%<br>Rendimiento: %{y:.2f}%<extra></extra>'
        ))
        
        # Activos individuales
        for ticker in tickers:
            fig_frontera.add_trace(go.Scatter(
                x=[std_annual[ticker]*100],
                y=[mean_annual[ticker]*100],
                mode='markers+text',
                name=ticker,
                text=[ticker],
                textposition="top center",
                textfont=dict(size=12, color='black'),
                marker=dict(size=14, symbol='circle', line=dict(color='white', width=2)),
                hovertemplate=f'<b>{ticker}</b><br>Riesgo: %{{x:.2f}}%<br>Rendimiento: %{{y:.2f}}%<extra></extra>'
            ))
        
        fig_frontera.update_layout(
            title="Fronteras Eficientes y Portafolios Óptimos",
            xaxis_title="Riesgo Anual (Volatilidad %)",
            yaxis_title="Rendimiento Esperado Anual (%)",
            height=700,
            hovermode='closest',
            template='plotly_white',
            showlegend=True,
            legend=dict(
                yanchor="top",
                y=0.99,
                xanchor="right",
                x=0.99,
                bgcolor="rgba(255, 255, 255, 0.9)"
            )
        )
        
        st.plotly_chart(fig_frontera, use_container_width=True)
        
        st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
        
        # Puntos óptimos
        st.markdown("## PUNTOS ÓPTIMOS EN LAS FRONTERAS")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### Frontera EC-AVAL")
            
            subcol1, subcol2 = st.columns(2)
            
            with subcol1:
                st.markdown(f"""
                <div class="kpi-box">
                    <div class="kpi-label">Mínima Varianza</div>
                    <div class="kpi-value">{risk_I[idx_min_var_I]*100:.2f}%</div>
                    <div class="kpi-label">Riesgo | Rend: {ret_I[idx_min_var_I]*100:.2f}%</div>
                </div>
                """, unsafe_allow_html=True)
                
                st.caption(f"Pesos: EC {w_I[idx_min_var_I]*100:.1f}% | AVAL {(1-w_I[idx_min_var_I])*100:.1f}%")
            
            with subcol2:
                st.markdown(f"""
                <div class="kpi-box">
                    <div class="kpi-label">Máximo Sharpe</div>
                    <div class="kpi-value">{sharpe_I[idx_max_sharpe_I]:.3f}</div>
                    <div class="kpi-label">Riesgo: {risk_I[idx_max_sharpe_I]*100:.2f}% | Rend: {ret_I[idx_max_sharpe_I]*100:.2f}%</div>
                </div>
                """, unsafe_allow_html=True)
                
                st.caption(f"Pesos: EC {w_I[idx_max_sharpe_I]*100:.1f}% | AVAL {(1-w_I[idx_max_sharpe_I])*100:.1f}%")
        
        with col2:
            st.markdown("### Frontera EC-CIB")
            
            subcol1, subcol2 = st.columns(2)
            
            with subcol1:
                st.markdown(f"""
                <div class="kpi-box">
                    <div class="kpi-label">Mínima Varianza</div>
                    <div class="kpi-value">{risk_II[idx_min_var_II]*100:.2f}%</div>
                    <div class="kpi-label">Riesgo | Rend: {ret_II[idx_min_var_II]*100:.2f}%</div>
                </div>
                """, unsafe_allow_html=True)
                
                st.caption(f"Pesos: EC {w_II[idx_min_var_II]*100:.1f}% | CIB {(1-w_II[idx_min_var_II])*100:.1f}%")
            
            with subcol2:
                st.markdown(f"""
                <div class="kpi-box">
                    <div class="kpi-label">Máximo Sharpe</div>
                    <div class="kpi-value">{sharpe_II[idx_max_sharpe_II]:.3f}</div>
                    <div class="kpi-label">Riesgo: {risk_II[idx_max_sharpe_II]*100:.2f}% | Rend: {ret_II[idx_max_sharpe_II]*100:.2f}%</div>
                </div>
                """, unsafe_allow_html=True)
                
                st.caption(f"Pesos: EC {w_II[idx_max_sharpe_II]*100:.1f}% | CIB {(1-w_II[idx_max_sharpe_II])*100:.1f}%")
        
        # Interpretación
        st.markdown(f"""
        <div class="insight-box success">
            <div class="insight-title">Interpretación de la Frontera Eficiente</div>
            <div class="insight-text">
                La <strong>frontera EC-AVAL</strong> domina a la <strong>frontera EC-CIB</strong> en la mayor parte 
                del rango de riesgo relevante, ofreciendo mayor rendimiento para niveles similares de volatilidad. 
                Esto indica que la combinación con AVAL proporciona mejor diversificación que la combinación con CIB.
                <br><br>
                El <strong>Portafolio I</strong> se encuentra próximo a la frontera eficiente, mientras que el 
                <strong>Portafolio II</strong> está dominado por otras combinaciones posibles en su frontera, 
                lo que sugiere que podría mejorarse su composición.
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    # =====================================================================
    # TAB 5: ANÁLISIS DE RIESGO
    # =====================================================================
    with tabs[4]:
        st.markdown("## MEDIDAS DE RIESGO AVANZADAS")
        
        # VaR y CVaR
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### Value at Risk (VaR)")
            st.markdown(f"**Nivel de confianza:** {nivel_confianza_var}%")
            
            subcol1, subcol2 = st.columns(2)
            
            with subcol1:
                st.markdown(f"""
                <div class="kpi-box">
                    <div class="kpi-label">VaR Portafolio I</div>
                    <div class="kpi-value">{var_p1*100:.2f}%</div>
                    <div class="kpi-label">Pérdida máxima esperada diaria</div>
                </div>
                """, unsafe_allow_html=True)
            
            with subcol2:
                st.markdown(f"""
                <div class="kpi-box">
                    <div class="kpi-label">VaR Portafolio II</div>
                    <div class="kpi-value">{var_p2*100:.2f}%</div>
                    <div class="kpi-label">Pérdida máxima esperada diaria</div>
                </div>
                """, unsafe_allow_html=True)
        
        with col2:
            st.markdown("### Conditional VaR (CVaR)")
            st.markdown(f"**Pérdida promedio dado que se excede el VaR**")
            
            subcol1, subcol2 = st.columns(2)
            
            with subcol1:
                st.markdown(f"""
                <div class="kpi-box">
                    <div class="kpi-label">CVaR Portafolio I</div>
                    <div class="kpi-value">{cvar_p1*100:.2f}%</div>
                    <div class="kpi-label">Pérdida esperada en escenarios extremos</div>
                </div>
                """, unsafe_allow_html=True)
            
            with subcol2:
                st.markdown(f"""
                <div class="kpi-box">
                    <div class="kpi-label">CVaR Portafolio II</div>
                    <div class="kpi-value">{cvar_p2*100:.2f}%</div>
                    <div class="kpi-label">Pérdida esperada en escenarios extremos</div>
                </div>
                """, unsafe_allow_html=True)
        
        st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
        
        # Distribución de retornos con VaR
        st.markdown("## DISTRIBUCIÓN DE RETORNOS Y VaR")
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig_var1 = go.Figure()
            
            fig_var1.add_trace(go.Histogram(
                x=ret_port1*100,
                name='Retornos',
                nbinsx=50,
                marker_color='#002D72',
                opacity=0.7
            ))
            
            fig_var1.add_vline(
                x=var_p1*100,
                line_dash="dash",
                line_color="red",
                line_width=3,
                annotation_text=f"VaR {nivel_confianza_var}%",
                annotation_position="top"
            )
            
            fig_var1.update_layout(
                title="Portafolio I - Distribución y VaR",
                xaxis_title="Retorno Diario (%)",
                yaxis_title="Frecuencia",
                height=400,
                template='plotly_white'
            )
            
            st.plotly_chart(fig_var1, use_container_width=True)
        
        with col2:
            fig_var2 = go.Figure()
            
            fig_var2.add_trace(go.Histogram(
                x=ret_port2*100,
                name='Retornos',
                nbinsx=50,
                marker_color='#10B981',
                opacity=0.7
            ))
            
            fig_var2.add_vline(
                x=var_p2*100,
                line_dash="dash",
                line_color="red",
                line_width=3,
                annotation_text=f"VaR {nivel_confianza_var}%",
                annotation_position="top"
            )
            
            fig_var2.update_layout(
                title="Portafolio II - Distribución y VaR",
                xaxis_title="Retorno Diario (%)",
                yaxis_title="Frecuencia",
                height=400,
                template='plotly_white'
            )
            
            st.plotly_chart(fig_var2, use_container_width=True)
        
        st.markdown(f"""
        <div class="insight-box warning">
            <div class="insight-title">Interpretación del VaR y CVaR</div>
            <div class="insight-text">
                Con un nivel de confianza del <strong>{nivel_confianza_var}%</strong>, esperamos que las pérdidas 
                diarias no excedan el VaR en el {nivel_confianza_var}% de los días. Sin embargo, en el {100-nivel_confianza_var}% 
                restante de los casos más extremos, la pérdida promedio esperada es el CVaR.
                <br><br>
                El <strong>CVaR</strong> es particularmente útil para la gestión de riesgos, ya que captura la 
                severidad de las pérdidas en escenarios de cola (tail risk), mientras que el VaR solo indica un umbral.
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
        
        # Rolling Volatility
        st.markdown("## VOLATILIDAD MÓVIL (30 DÍAS)")
        
        rolling_vol_p1 = ret_port1.rolling(window=30).std() * np.sqrt(252) * 100
        rolling_vol_p2 = ret_port2.rolling(window=30).std() * np.sqrt(252) * 100
        
        fig_rolling = go.Figure()
        
        fig_rolling.add_trace(go.Scatter(
            x=rolling_vol_p1.index,
            y=rolling_vol_p1.values,
            mode='lines',
            name='Portafolio I',
            line=dict(color='#002D72', width=2)
        ))
        
        fig_rolling.add_trace(go.Scatter(
            x=rolling_vol_p2.index,
            y=rolling_vol_p2.values,
            mode='lines',
            name='Portafolio II',
            line=dict(color='#10B981', width=2)
        ))
        
        fig_rolling.update_layout(
            title="Volatilidad Anualizada Móvil (Ventana de 30 días)",
            xaxis_title="Fecha",
            yaxis_title="Volatilidad Anualizada (%)",
            height=500,
            hovermode='x unified',
            template='plotly_white'
        )
        
        st.plotly_chart(fig_rolling, use_container_width=True)
        
        st.markdown("""
        <div class="insight-box">
            <div class="insight-title">Clusters de Volatilidad</div>
            <div class="insight-text">
                Se observan períodos de <strong>volatilidad agrupada</strong> (clustering), donde episodios de alta 
                volatilidad tienden a ser seguidos por más volatilidad alta, y períodos tranquilos por más calma. 
                Este comportamiento es característico de los mercados financieros y sugiere la presencia de efectos ARCH/GARCH.
                <br><br>
                El pico más notable ocurre en <strong>marzo de 2020</strong>, coincidiendo con el inicio de la pandemia COVID-19, 
                cuando la volatilidad alcanzó niveles históricos.
            </div>
        </div>
        """, unsafe_allow_html=True)
    
# =====================================================================
# TAB 6: MODELO CAPM
# =====================================================================
with tabs[5]:
    st.markdown("## MODELO DE VALORACIÓN DE ACTIVOS DE CAPITAL (CAPM)")
    
    with st.spinner("Descargando datos del S&P 500..."):
        try:
            # Descargar datos del mercado
            market_data = yf.download("^GSPC", start=start_date, end=end_date, progress=False)
            
            # Asegurar que sea Serie 1D
            if "Close" in market_data.columns:
                market = market_data["Close"]
            else:
                market = market_data.squeeze()
            
            if isinstance(market, pd.DataFrame):
                market = market.iloc[:, 0]
            
            market = market.dropna()
            market.name = "Market"
            
            # Calcular rendimientos del mercado
            market_returns = market.pct_change().dropna()
            if isinstance(market_returns, pd.DataFrame):
                market_returns = market_returns.iloc[:, 0]
            market_returns = pd.Series(market_returns, name="Market")
            
            # Alinear con rendimientos de activos
            aligned = pd.concat([returns, market_returns], axis=1).dropna()
            
            # Parámetros del mercado
            Rm = aligned["Market"].mean() * 252
            Var_m = aligned["Market"].var() * 252
            
            # Calcular betas, alphas y R²
            betas = {}
            alphas = {}
            r_squared = {}
            
            for ticker in tickers:
                # Beta
                cov = np.cov(aligned[ticker], aligned["Market"])[0,1] * 252
                betas[ticker] = cov / Var_m if Var_m != 0 else np.nan
                
                # Regresión para alpha y R²
                from scipy.stats import linregress
                slope, intercept, r_value, p_value, std_err = linregress(aligned["Market"], aligned[ticker])
                alphas[ticker] = intercept * 252
                r_squared[ticker] = r_value**2
            
            # Betas de portafolios
            beta_port1 = w1[0]*betas["EC"] + w1[1]*betas["AVAL"]
            beta_port2 = w2[0]*betas["EC"] + w2[1]*betas["CIB"]
            
            # Rendimientos esperados CAPM
            ER_port1 = tasa_libre_riesgo + beta_port1 * (Rm - tasa_libre_riesgo)
            ER_port2 = tasa_libre_riesgo + beta_port2 * (Rm - tasa_libre_riesgo)
            
            # Tabla de betas
            st.markdown("## COEFICIENTES BETA Y ANÁLISIS")
            
            df_capm = pd.DataFrame({
                'Activo': ['EC', 'AVAL', 'CIB', f'Port I ({peso_ec_p1}/{100-peso_ec_p1})', f'Port II ({peso_ec_p2}/{100-peso_ec_p2})'],
                'Beta': [betas['EC'], betas['AVAL'], betas['CIB'], beta_port1, beta_port2],
                'Alpha Anual (%)': [alphas['EC']*100, alphas['AVAL']*100, alphas['CIB']*100, np.nan, np.nan],
                'R² con Mercado': [r_squared['EC'], r_squared['AVAL'], r_squared['CIB'], np.nan, np.nan],
                'Rendimiento CAPM (%)': [
                    (tasa_libre_riesgo + betas['EC'] * (Rm - tasa_libre_riesgo))*100,
                    (tasa_libre_riesgo + betas['AVAL'] * (Rm - tasa_libre_riesgo))*100,
                    (tasa_libre_riesgo + betas['CIB'] * (Rm - tasa_libre_riesgo))*100,
                    ER_port1*100,
                    ER_port2*100
                ],
                'Perfil': ['Agresivo (β>1)', 'Defensivo (β<1)', 'Moderado (β≈1)', 
                          'Agresivo (β>1)' if beta_port1 > 1 else 'Defensivo (β<1)', 
                          'Agresivo (β>1)' if beta_port2 > 1 else 'Defensivo (β<1)']
            })
            
            st.markdown('<div class="dataframe-container">', unsafe_allow_html=True)
            st.dataframe(
                df_capm.style.format({
                    'Beta': '{:.3f}',
                    'Alpha Anual (%)': '{:.2f}',
                    'R² con Mercado': '{:.3f}',
                    'Rendimiento CAPM (%)': '{:.2f}'
                }).background_gradient(subset=['Beta'], cmap='RdYlGn', vmin=0.5, vmax=1.5),
                use_container_width=True,
                hide_index=True
            )
            st.markdown('</div>', unsafe_allow_html=True)
            
            st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
            
            # Security Market Line
            st.markdown("## LÍNEA DE MERCADO DE VALORES (SML)")
            
            fig_sml = go.Figure()
            
            # Línea SML
            beta_range = np.linspace(0, 2.0, 100)
            sml_returns = tasa_libre_riesgo + beta_range * (Rm - tasa_libre_riesgo)
            
            fig_sml.add_trace(go.Scatter(
                x=beta_range,
                y=sml_returns*100,
                mode='lines',
                name='SML (Línea de Mercado)',
                line=dict(color='gray', width=3, dash='dash'),
                hovertemplate='Beta: %{x:.2f}<br>Rendimiento CAPM: %{y:.2f}%<extra></extra>'
            ))
            
            # Activos individuales
            colors_activos = {'EC': '#002D72', 'AVAL': '#FDB813', 'CIB': '#10B981'}
            for ticker in tickers:
                fig_sml.add_trace(go.Scatter(
                    x=[betas[ticker]],
                    y=[mean_annual[ticker]*100],
                    mode='markers+text',
                    name=ticker,
                    text=[ticker],
                    textposition="top center",
                    textfont=dict(size=14),
                    marker=dict(size=18, color=colors_activos[ticker], symbol='circle',
                              line=dict(color='white', width=2)),
                    hovertemplate=f'<b>{ticker}</b><br>Beta: %{{x:.3f}}<br>Rendimiento Real: %{{y:.2f}}%<extra></extra>'
                ))
            
            # Portafolios
            fig_sml.add_trace(go.Scatter(
                x=[beta_port1],
                y=[mean_port1*100],
                mode='markers+text',
                name='Portafolio I',
                text=['Port I'],
                textposition="top center",
                marker=dict(size=20, color='red', symbol='diamond', line=dict(color='white', width=2)),
                hovertemplate='<b>Portafolio I</b><br>Beta: %{x:.3f}<br>Rendimiento: %{y:.2f}%<extra></extra>'
            ))
            
            fig_sml.add_trace(go.Scatter(
                x=[beta_port2],
                y=[mean_port2*100],
                mode='markers+text',
                name='Portafolio II',
                text=['Port II'],
                textposition="bottom center",
                marker=dict(size=20, color='orange', symbol='diamond', line=dict(color='white', width=2)),
                hovertemplate='<b>Portafolio II</b><br>Beta: %{x:.3f}<br>Rendimiento: %{y:.2f}%<extra></extra>'
            ))
            
            # Punto de mercado
            fig_sml.add_trace(go.Scatter(
                x=[1.0],
                y=[Rm*100],
                mode='markers',
                name='Mercado (S&P 500)',
                marker=dict(size=20, color='black', symbol='x', line=dict(color='white', width=2)),
                hovertemplate='<b>Mercado</b><br>Beta: 1.0<br>Rendimiento: %{y:.2f}%<extra></extra>'
            ))
            
            fig_sml.update_layout(
                title="Security Market Line - Rendimiento vs Beta",
                xaxis_title="Beta (Sensibilidad al Mercado)",
                yaxis_title="Rendimiento Esperado Anual (%)",
                height=600,
                hovermode='closest',
                template='plotly_white',
                showlegend=True
            )
            
            st.plotly_chart(fig_sml, use_container_width=True)
            
            st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
            
            # Correlaciones con el mercado
            st.markdown("## CORRELACIÓN CON EL MERCADO")
            
            corr_data = []
            for ticker in tickers:
                corr = aligned[ticker].corr(aligned["Market"])
                p_value = stats.pearsonr(aligned[ticker], aligned["Market"])[1]
                corr_data.append({
                    'Activo': ticker,
                    'Correlación': corr,
                    'p-valor': p_value,
                    'Significativo': 'Sí' if p_value < 0.05 else 'No'
                })
            
            df_corr_market = pd.DataFrame(corr_data)
            
            col1, col2 = st.columns([2, 1])
            
            with col1:
                fig_corr_bar = go.Figure(data=[
                    go.Bar(
                        x=df_corr_market['Activo'],
                        y=df_corr_market['Correlación'],
                        marker_color=['#002D72', '#FDB813', '#10B981'],
                        text=df_corr_market['Correlación'].round(3),
                        textposition='auto',
                        textfont=dict(size=14, color='white'),
                        hovertemplate='<b>%{x}</b><br>Correlación: %{y:.3f}<extra></extra>'
                    )
                ])
                
                fig_corr_bar.update_layout(
                    title="Correlación de Activos con el S&P 500",
                    xaxis_title="Activo",
                    yaxis_title="Coeficiente de Correlación",
                    height=400,
                    yaxis_range=[0, 1],
                    template='plotly_white'
                )
                
                st.plotly_chart(fig_corr_bar, use_container_width=True)
            
            with col2:
                st.markdown('<div class="dataframe-container">', unsafe_allow_html=True)
                st.dataframe(
                    df_corr_market.style.format({
                        'Correlación': '{:.3f}',
                        'p-valor': '{:.4f}'
                    }),
                    use_container_width=True,
                    hide_index=True
                )
                st.markdown('</div>', unsafe_allow_html=True)
            
            # Interpretación CAPM
            st.markdown(f"""
            <div class="insight-box">
                <div class="insight-title">Interpretación del Análisis CAPM</div>
                <div class="insight-text">
                    <strong>Betas de Portafolios:</strong><br>
                    • <strong>Portafolio I</strong> (β={beta_port1:.3f}): {'Más sensible que el mercado' if beta_port1 > 1 else 'Menos sensible que el mercado'}, 
                    se espera que {'amplifique' if beta_port1 > 1 else 'amortigüe'} los movimientos del S&P 500 en un {abs((beta_port1-1)*100):.1f}%.<br>
                    • <strong>Portafolio II</strong> (β={beta_port2:.3f}): {'Más sensible que el mercado' if beta_port2 > 1 else 'Menos sensible que el mercado'}, 
                    {'ligeramente menos que el Portafolio I' if beta_port2 < beta_port1 else 'ligeramente más que el Portafolio I'}.<br><br>
                    
                    <strong>Rendimientos Esperados según CAPM:</strong><br>
                    Según el CAPM, el Portafolio I debería generar {ER_port1*100:.2f}% anual y el Portafolio II 
                    {ER_port2*100:.2f}% anual, dado su nivel de riesgo sistemático.<br><br>
                    
                    <strong>Riesgo Sistémico:</strong><br>
                    Las correlaciones positivas con el S&P 500 (EC={df_corr_market.loc[0,'Correlación']:.2f}, 
                    AVAL={df_corr_market.loc[1,'Correlación']:.2f}, CIB={df_corr_market.loc[2,'Correlación']:.2f}) 
                    indican que existe riesgo sistémico compartido. La diversificación frente al mercado estadounidense 
                    es moderada, lo que sugiere considerar activos de otras regiones o clases para verdadera diversificación global.
                </div>
            </div>
            """, unsafe_allow_html=True)
            
        except Exception as e:
            st.error(f"Error al calcular CAPM: {e}")
            st.info("No se pudo descargar información del S&P 500. Verifique su conexión a internet.")

    # =====================================================================
    # TAB 7: PRUEBAS ESTADÍSTICAS
    # =====================================================================
    with tabs[6]:
        st.markdown("## PRUEBAS ESTADÍSTICAS Y DIAGNÓSTICOS")
        
        # Test de normalidad
        st.markdown("### PRUEBAS DE NORMALIDAD")
        
        test_p1 = test_normalidad(ret_port1, "Portafolio I")
        test_p2 = test_normalidad(ret_port2, "Portafolio II")
        
        col1, col2 = st.columns(2)
        
        with col1:
            badge_class = "success" if test_p1['es_normal'] else "danger"
            resultado = "NORMAL" if test_p1['es_normal'] else "NO NORMAL"
            
            st.markdown(f"""
            <div class="insight-box {badge_class}">
                <div class="insight-title">Portafolio I - Test Jarque-Bera</div>
                <div class="insight-text">
                    <strong>Estadístico:</strong> {test_p1['jarque_bera_stat']:.4f}<br>
                    <strong>p-valor:</strong> {test_p1['jarque_bera_pvalue']:.4f}<br>
                    <strong>Resultado:</strong> <span class="badge badge-{badge_class}">{resultado}</span><br><br>
                    {'La distribución de retornos es aproximadamente normal.' if test_p1['es_normal'] else 
                    'La distribución de retornos NO es normal. Presenta colas pesadas y/o asimetría.'}
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            badge_class = "success" if test_p2['es_normal'] else "danger"
            resultado = "NORMAL" if test_p2['es_normal'] else "NO NORMAL"
            
            st.markdown(f"""
            <div class="insight-box {badge_class}">
                <div class="insight-title">Portafolio II - Test Jarque-Bera</div>
                <div class="insight-text">
                    <strong>Estadístico:</strong> {test_p2['jarque_bera_stat']:.4f}<br>
                    <strong>p-valor:</strong> {test_p2['jarque_bera_pvalue']:.4f}<br>
                    <strong>Resultado:</strong> <span class="badge badge-{badge_class}">{resultado}</span><br><br>
                    {'La distribución de retornos es aproximadamente normal.' if test_p2['es_normal'] else 
                    'La distribución de retornos NO es normal. Presenta colas pesadas y/o asimetría.'}
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
        
        from scipy.stats import skew, kurtosis
        
        stats_data = {
            'Métrica': [
                'Media Diaria (%)',
                'Asimetría (Skewness)',
                'Curtosis (Kurtosis)',
                'Mínimo (%)',
                'Máximo (%)'
            ],
            'Portafolio I': [
                ret_port1.mean()*100,
                skew(ret_port1),
                kurtosis(ret_port1),
                ret_port1.min()*100,
                ret_port1.max()*100
            ],
            'Portafolio II': [
                ret_port2.mean()*100,
                skew(ret_port2),
                kurtosis(ret_port2),
                ret_port2.min()*100,
                ret_port2.max()*100
            ]
        }
        
        df_stats = pd.DataFrame(stats_data)
        st.dataframe(df_stats, use_container_width=True, hide_index=True)

        # =====================================================================
        # TAB 8: MODELO GARCH
        # =====================================================================
        with tabs[7]:
            st.markdown("## MODELOS GARCH - PRONÓSTICO DE VOLATILIDAD")
            
            st.markdown("""
            <div class="insight-box">
                <div class="insight-title">¿Qué es el Modelo GARCH?</div>
                <div class="insight-text">
                    El modelo GARCH (Generalized Autoregressive Conditional Heteroskedasticity) permite modelar 
                    la <strong>volatilidad dinámica</strong> de los retornos. A diferencia del ARIMA que modela la media, 
                    GARCH captura la <strong>varianza condicional</strong> que cambia en el tiempo, identificando 
                    períodos de alta y baja volatilidad (clustering de volatilidad).
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            try:
                from arch import arch_model
                
                # Función para ajustar mejor modelo GARCH
                def ajustar_garch(serie, nombre, p_max=3, q_max=3):
                    mejor_aic = np.inf
                    mejor_bic = np.inf
                    mejor_modelo = None
                    mejor_orden = None
                    
                    for p in range(1, p_max + 1):
                        for q in range(1, q_max + 1):
                            try:
                                modelo = arch_model(serie, vol='Garch', p=p, q=q, rescale=False)
                                resultado = modelo.fit(disp='off', show_warning=False)
                                
                                if resultado.bic < mejor_bic:
                                    mejor_bic = resultado.bic
                                    mejor_aic = resultado.aic
                                    mejor_modelo = resultado
                                    mejor_orden = (p, q)
                            except:
                                continue
                    
                    return mejor_modelo, mejor_orden, mejor_aic, mejor_bic
                
                # Ajustar GARCH para ambos portafolios
                with st.spinner("Ajustando modelos GARCH..."):
                    modelo_garch1, orden1, aic1, bic1 = ajustar_garch(ret_port1.dropna()*100, "Portafolio I")
                    modelo_garch2, orden2, aic2, bic2 = ajustar_garch(ret_port2.dropna()*100, "Portafolio II")
                
                # Mostrar resultados
                st.markdown("## MODELOS SELECCIONADOS")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown(f"""
                    <div class="portfolio-card">
                        <div class="portfolio-header">PORTAFOLIO I - GARCH{orden1}</div>
                        <div class="kpi-box">
                            <div class="kpi-label">AIC</div>
                            <div class="kpi-value">{aic1:.2f}</div>
                        </div>
                        <div class="kpi-box">
                            <div class="kpi-label">BIC</div>
                            <div class="kpi-value">{bic1:.2f}</div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    params1 = modelo_garch1.params
                    st.markdown("**Parámetros del modelo:**")
                    st.dataframe(
                        pd.DataFrame({
                            'Parámetro': params1.index,
                            'Valor': params1.values
                        }).style.format({'Valor': '{:.6f}'}), 
                        use_container_width=True, 
                        hide_index=True
                    )
                
                with col2:
                    st.markdown(f"""
                    <div class="portfolio-card">
                        <div class="portfolio-header">PORTAFOLIO II - GARCH{orden2}</div>
                        <div class="kpi-box">
                            <div class="kpi-label">AIC</div>
                            <div class="kpi-value">{aic2:.2f}</div>
                        </div>
                        <div class="kpi-box">
                            <div class="kpi-label">BIC</div>
                            <div class="kpi-value">{bic2:.2f}</div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    params2 = modelo_garch2.params
                    st.markdown("**Parámetros del modelo:**")
                    st.dataframe(
                        pd.DataFrame({
                            'Parámetro': params2.index,
                            'Valor': params2.values
                        }).style.format({'Valor': '{:.6f}'}), 
                        use_container_width=True, 
                        hide_index=True
                    )
                
                st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
                
                # Pronóstico a 3 meses
                st.markdown("## PRONÓSTICO DE VOLATILIDAD - 3 MESES")
                
                dias_pronostico = 63
                pronostico1 = modelo_garch1.forecast(horizon=dias_pronostico)
                pronostico2 = modelo_garch2.forecast(horizon=dias_pronostico)
                
                vol_pred1 = np.sqrt(pronostico1.variance.values[-1, :])
                vol_pred2 = np.sqrt(pronostico2.variance.values[-1, :])
                
                fig_garch = go.Figure()
                dias_array = np.arange(1, dias_pronostico + 1)
                
                fig_garch.add_trace(go.Scatter(
                    x=dias_array, y=vol_pred1, mode='lines', name='Portafolio I',
                    line=dict(color='#002D72', width=3), fill='tozeroy',
                    fillcolor='rgba(0, 45, 114, 0.1)'
                ))
                
                fig_garch.add_trace(go.Scatter(
                    x=dias_array, y=vol_pred2, mode='lines', name='Portafolio II',
                    line=dict(color='#10B981', width=3), fill='tozeroy',
                    fillcolor='rgba(16, 185, 129, 0.1)'
                ))
                
                for mes in [21, 42]:
                    fig_garch.add_vline(x=mes, line_dash="dash", line_color="red",
                        opacity=0.5, annotation_text=f"Mes {mes//21 + 1}")
                
                fig_garch.update_layout(
                    title="Pronóstico de Volatilidad Diaria - Próximos 3 Meses",
                    xaxis_title="Días Hábiles", yaxis_title="Volatilidad Diaria (%)",
                    height=500, hovermode='x unified', template='plotly_white'
                )
                
                st.plotly_chart(fig_garch, use_container_width=True)
                
                st.markdown("## ESTADÍSTICAS DEL PRONÓSTICO")
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.markdown(f"""
                    <div class="kpi-box">
                        <div class="kpi-label">Volatilidad Promedio 3 Meses</div>
                        <div class="kpi-value">{vol_pred1.mean():.4f}%</div>
                        <div class="kpi-label">Portafolio I</div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    st.markdown(f"""
                    <div class="kpi-box">
                        <div class="kpi-label">Volatilidad Promedio 3 Meses</div>
                        <div class="kpi-value">{vol_pred2.mean():.4f}%</div>
                        <div class="kpi-label">Portafolio II</div>
                    </div>
                    """, unsafe_allow_html=True)
                
                with col2:
                    vol_anual1 = vol_pred1.mean() * np.sqrt(252)
                    vol_anual2 = vol_pred2.mean() * np.sqrt(252)
                    
                    st.markdown(f"""
                    <div class="kpi-box">
                        <div class="kpi-label">Volatilidad Anualizada</div>
                        <div class="kpi-value">{vol_anual1:.2f}%</div>
                        <div class="kpi-label">Portafolio I</div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    st.markdown(f"""
                    <div class="kpi-box">
                        <div class="kpi-label">Volatilidad Anualizada</div>
                        <div class="kpi-value">{vol_anual2:.2f}%</div>
                        <div class="kpi-label">Portafolio II</div>
                    </div>
                    """, unsafe_allow_html=True)
                
                with col3:
                    st.markdown(f"""
                    <div class="kpi-box">
                        <div class="kpi-label">Rango Port I</div>
                        <div class="kpi-value">{vol_pred1.min():.4f}% - {vol_pred1.max():.4f}%</div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    st.markdown(f"""
                    <div class="kpi-box">
                        <div class="kpi-label">Rango Port II</div>
                        <div class="kpi-value">{vol_pred2.min():.4f}% - {vol_pred2.max():.4f}%</div>
                    </div>
                    """, unsafe_allow_html=True)
                
                portafolio_menos_volatil = "I" if vol_pred1.mean() < vol_pred2.mean() else "II"
                diferencia_vol = abs(vol_pred1.mean() - vol_pred2.mean())
                
                st.markdown(f"""
                <div class="insight-box {'success' if portafolio_menos_volatil == 'I' else 'info'}">
                    <div class="insight-title">Interpretación del Pronóstico GARCH</div>
                    <div class="insight-text">
                        El <strong>Portafolio {portafolio_menos_volatil}</strong> presenta menor volatilidad 
                        esperada para los próximos 3 meses, con una diferencia promedio de 
                        <strong>{diferencia_vol:.4f}%</strong>.
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
            except ImportError:
                st.error("⚠️ El paquete 'arch' no está instalado. Ejecute: pip install arch")
            except Exception as e:
                st.error(f"Error al ajustar modelos GARCH: {e}")

        # =====================================================================
        # TAB 9: RECOMENDACIONES
        # =====================================================================
        with tabs[8]:
            st.markdown("## TABLA COMPARATIVA COMPLETA")

            from scipy.optimize import minimize

            def sharpe_neg(weights, returns, cov, rf=tasa_libre_riesgo):
                r = np.dot(weights, returns)
                v = np.sqrt(np.dot(weights.T, np.dot(cov, weights)))
                return -(r - rf) / v if v > 0 else 0

            x0 = np.array([0.5, 0.5])
            bounds = [(0, 1), (0, 1)]
            cons = {'type': 'eq', 'fun': lambda x: np.sum(x) - 1}

            res_I = minimize(sharpe_neg, x0,
                args=(mean_annual[["EC", "AVAL"]].values, 
                    cov_annual.loc[["EC", "AVAL"], ["EC", "AVAL"]].values),
                bounds=bounds, constraints=cons)

            res_II = minimize(sharpe_neg, x0,
                args=(mean_annual[["EC", "CIB"]].values,
                    cov_annual.loc[["EC", "CIB"], ["EC", "CIB"]].values),
                bounds=bounds, constraints=cons)

            w_opt_I = res_I.x if res_I.success else np.array([0.5, 0.5])
            w_opt_II = res_II.x if res_II.success else np.array([0.5, 0.5])

            ret_opt_I = np.dot(w_opt_I, mean_annual[["EC", "AVAL"]].values)
            ret_opt_II = np.dot(w_opt_II, mean_annual[["EC", "CIB"]].values)
            vol_opt_I = np.sqrt(np.dot(w_opt_I.T, np.dot(cov_annual.loc[["EC", "AVAL"], ["EC", "AVAL"]].values, w_opt_I)))
            vol_opt_II = np.sqrt(np.dot(w_opt_II.T, np.dot(cov_annual.loc[["EC", "CIB"], ["EC", "CIB"]].values, w_opt_II)))
            sharpe_opt_I = safe_div(ret_opt_I - tasa_libre_riesgo, vol_opt_I)
            sharpe_opt_II = safe_div(ret_opt_II - tasa_libre_riesgo, vol_opt_II)

            df_comparativa = pd.DataFrame({
                'Portafolio': [
                    f'I Actual ({peso_ec_p1}/{100-peso_ec_p1})',
                    f'II Actual ({peso_ec_p2}/{100-peso_ec_p2})',
                    'I Óptimo (Max Sharpe)',
                    'II Óptimo (Max Sharpe)',
                    'EC 100%', 'AVAL 100%', 'CIB 100%'
                ],
                'Rendimiento Anual (%)': [
                    mean_port1*100, mean_port2*100, ret_opt_I*100, ret_opt_II*100,
                    mean_annual['EC']*100, mean_annual['AVAL']*100, mean_annual['CIB']*100
                ],
                'Volatilidad Anual (%)': [
                    std_port1*100, std_port2*100, vol_opt_I*100, vol_opt_II*100,
                    std_annual['EC']*100, std_annual['AVAL']*100, std_annual['CIB']*100
                ],
                'Ratio Sharpe': [
                    sharpe_p1 if not np.isnan(sharpe_p1) else 0,
                    sharpe_p2 if not np.isnan(sharpe_p2) else 0,
                    sharpe_opt_I if not np.isnan(sharpe_opt_I) else 0,
                    sharpe_opt_II if not np.isnan(sharpe_opt_II) else 0,
                    safe_div(mean_annual['EC'] - tasa_libre_riesgo, std_annual['EC']),
                    safe_div(mean_annual['AVAL'] - tasa_libre_riesgo, std_annual['AVAL']),
                    safe_div(mean_annual['CIB'] - tasa_libre_riesgo, std_annual['CIB'])
                ]
            })

            st.dataframe(
                df_comparativa.style.format({
                    'Rendimiento Anual (%)': '{:.2f}',
                    'Volatilidad Anual (%)': '{:.2f}',
                    'Ratio Sharpe': '{:.3f}'
                }).background_gradient(subset=['Ratio Sharpe'], cmap='RdYlGn'),
                use_container_width=True, hide_index=True
            )

            st.markdown("## 🎯 RECOMENDACIONES FINALES")

            best_sharpe = df_comparativa.loc[df_comparativa['Ratio Sharpe'].idxmax()]

            st.markdown(f"""
            <div class="recommendation-box">
                <div class="recommendation-title">🏆 MEJOR PORTAFOLIO</div>
                <div class="recommendation-text">
                    <strong>{best_sharpe['Portafolio']}</strong><br>
                    Sharpe Ratio: {best_sharpe['Ratio Sharpe']:.3f}<br>
                    Rendimiento: {best_sharpe['Rendimiento Anual (%)']:.2f}%<br>
                    Volatilidad: {best_sharpe['Volatilidad Anual (%)']:.2f}%
                </div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("""
            <div class="insight-box success">
                <div class="insight-title">📌 Conclusiones Finales</div>
                <div class="insight-text">
                    Los portafolios óptimos maximizan la eficiencia ajustada por riesgo. 
                    Se recomienda rebalancear periódicamente y monitorear la volatilidad con modelos GARCH.
                </div>
            </div>
            """, unsafe_allow_html=True)

    # =====================================================================
    # FOOTER
    # =====================================================================
    st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

    st.markdown("""
    <div class="footer">
        <div class="footer-title">Universidad Santo Tomás - Facultad de Economía</div>
        <p><strong>Análisis de Portafolios</strong> | EC, AVAL, CIB (2017-2021)</p>
        <p style="font-size: 0.85rem; color: #94A3B8;">
            <strong>⚠️ Disclaimer:</strong> Análisis académico. No constituye asesoría financiera.
        </p>
        <p style="font-size: 0.8rem; color: #CBD5E1;">
            🛠️ Streamlit | Plotly | Python | © 2025
        </p>
    </div>
    """, unsafe_allow_html=True)