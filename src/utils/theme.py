import streamlit as st


def apply_enterprise_theme():
    """
    Injeta o Design System unificado PetFlow (Verde Floresta + Creme Orgânico).
    """
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

        /* Tipografia e fundo orgânico unificado com a tela de login */
        html, body, [class*="css"], .stApp {
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
            color: #122B23;
            background-color: #FAF9F6;
        }

        /* Espaçamento superior elegante */
        .block-container {
            padding-top: 1.75rem !important;
            padding-bottom: 3rem !important;
            max-width: 1320px;
        }

        /* Barra Lateral Moderna */
        [data-testid="stSidebar"] {
            background-color: #FFFFFF !important;
            border-right: 1px solid #E6EAE7 !important;
            box-shadow: 2px 0 12px rgba(18, 43, 35, 0.03) !important;
        }

        [data-testid="stSidebarNav"] {
            padding-top: 0.25rem !important;
        }

        /* Cards customizados PetFlow */
        .pf-metric-card {
            background: #FFFFFF;
            border: 1px solid #E6EAE7;
            border-radius: 12px;
            padding: 18px 20px;
            box-shadow: 0 1px 3px rgba(18, 43, 35, 0.04);
            transition: all 0.2s ease;
        }
        .pf-metric-card:hover {
            box-shadow: 0 6px 16px rgba(18, 43, 35, 0.07);
            border-color: #A8C3B4;
        }
        .pf-metric-label {
            font-size: 11px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.6px;
            color: #5C6B64;
            margin-bottom: 6px;
        }
        .pf-metric-value {
            font-size: 24px;
            font-weight: 800;
            color: #122B23;
            letter-spacing: -0.5px;
        }
        .pf-metric-helper {
            font-size: 12px;
            color: #235347;
            margin-top: 4px;
            font-weight: 600;
        }

        /* Botões customizados */
        .stButton > button {
            border-radius: 9px !important;
            font-weight: 600 !important;
            font-size: 14px !important;
            padding: 8px 16px !important;
            transition: all 0.15s ease !important;
            border: 1px solid #D5DDD9 !important;
            background-color: #FFFFFF !important;
            color: #122B23 !important;
        }
        .stButton > button:hover {
            border-color: #235347 !important;
            color: #235347 !important;
            transform: translateY(-1px);
        }
        .stButton > button[kind="primary"] {
            background: #235347 !important;
            color: #FFFFFF !important;
            border: none !important;
            box-shadow: 0 3px 10px rgba(35, 83, 71, 0.2) !important;
        }
        .stButton > button[kind="primary"]:hover {
            background: #1A3F36 !important;
            color: #FFFFFF !important;
            box-shadow: 0 5px 14px rgba(35, 83, 71, 0.28) !important;
        }

        /* Abas Elegantes */
        .stTabs [data-baseweb="tab-list"] {
            gap: 8px;
            border-bottom: 1px solid #E6EAE7;
            padding-bottom: 2px;
        }
        .stTabs [data-baseweb="tab"] {
            border-radius: 8px 8px 0 0 !important;
            padding: 8px 16px !important;
            font-weight: 600 !important;
            font-size: 13px !important;
            color: #5C6B64 !important;
            border: none !important;
            background-color: transparent !important;
        }
        .stTabs [aria-selected="true"] {
            color: #235347 !important;
            border-bottom: 2px solid #235347 !important;
            background-color: transparent !important;
        }

        /* Dataframes refinados */
        [data-testid="stDataFrame"] {
            border: 1px solid #E6EAE7 !important;
            border-radius: 10px !important;
            overflow: hidden !important;
            background: #FFFFFF !important;
        }

        /* Kanban e Badges Operacionais */
        .pf-kanban-header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            background: #F1F4F1;
            border: 1px solid #E2E8E4;
            border-radius: 10px;
            padding: 10px 14px;
            margin-bottom: 10px;
            font-size: 13px;
            font-weight: 700;
            color: #122B23;
        }
        .pf-kanban-count {
            background: #FFFFFF;
            color: #235347;
            border: 1px solid #D5DDD9;
            border-radius: 999px;
            padding: 2px 9px;
            font-size: 12px;
            font-weight: 700;
        }
        .badge-status, .pf-badge {
            display: inline-block;
            padding: 3px 8px;
            border-radius: 6px;
            font-size: 11px;
            font-weight: 600;
            margin-right: 4px;
            margin-bottom: 4px;
        }
        .badge-green, .pf-badge-forest { background: #E6F0EC; color: #235347; }
        .badge-blue, .pf-badge-sage { background: #EDF3F0; color: #2D5A4C; }
        .badge-yellow, .pf-badge-warn { background: #FDF3E3; color: #9A5B13; }
        .badge-purple { background: #F5F3FF; color: #6D28D9; }
        .badge-gray { background: #F1F4F1; color: #5C6B64; }

        /* Rodapé discreto */
        footer { visibility: hidden; }

        /* Mantém o header transparente sem bloquear cliques, preservando o botão de reabrir o menu lateral */
        header[data-testid="stHeader"] {
            background: transparent !important;
            pointer-events: none;
        }

        header[data-testid="stHeader"] [data-testid="stExpandSidebarButton"],
        header[data-testid="stHeader"] [data-testid="collapsedControl"],
        [data-testid="stExpandSidebarButton"],
        [data-testid="collapsedControl"] {
            visibility: visible !important;
            pointer-events: auto !important;
            background-color: #FFFFFF !important;
            border: 1px solid #D5DDD9 !important;
            border-radius: 8px !important;
            box-shadow: 0 2px 8px rgba(18, 43, 35, 0.08) !important;
            color: #122B23 !important;
        }

        [data-testid="stToolbar"],
        [data-testid="stDecoration"],
        #MainMenu {
            visibility: hidden !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
