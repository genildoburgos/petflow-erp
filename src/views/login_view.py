import streamlit as st
from src.auth.auth_manager import AuthManager


def render_login_view():
    """
    Tela de autenticação corporativa PetFlow ERP.
    Layout split-screen orgânico com login obrigatório via Google OAuth/OIDC.
    """
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

        /* Oculta sidebar, header e padding padrão na tela de login */
        [data-testid="stSidebar"],
        [data-testid="collapsedControl"],
        header[data-testid="stHeader"] {
            display: none !important;
        }

        .stApp {
            background-color: #FAF9F6 !important;
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
        }

        .block-container {
            padding: 0 !important;
            max-width: 100% !important;
        }

        .login-left-panel {
            padding: 48px 56px 32px 56px;
            max-width: 460px;
            margin: 0 auto;
        }

        .brand-row {
            display: flex;
            align-items: center;
            gap: 10px;
            margin-bottom: 56px;
        }

        .brand-title {
            font-size: 24px;
            font-weight: 800;
            color: #1B4332;
            letter-spacing: -0.6px;
        }

        .login-heading {
            font-size: 30px;
            font-weight: 800;
            color: #122B23;
            letter-spacing: -0.6px;
            margin-bottom: 8px;
            line-height: 1.2;
        }

        .login-subheading {
            font-size: 14px;
            color: #5C6B64;
            margin-bottom: 32px;
            line-height: 1.5;
        }

        .login-footer-minimal {
            margin-top: 64px;
            font-size: 12px;
            color: #8A9690;
            font-weight: 500;
        }

        /* Estilização do botão principal Google */
        div[data-testid="stButton"] > button[kind="primary"] {
            background-color: #2D5A4C !important;
            color: #FFFFFF !important;
            border: none !important;
            border-radius: 10px !important;
            padding: 14px 20px !important;
            font-weight: 600 !important;
            font-size: 15px !important;
            box-shadow: 0 4px 12px rgba(45, 90, 76, 0.18) !important;
            transition: all 0.2s ease !important;
        }

        div[data-testid="stButton"] > button[kind="primary"]:hover {
            background-color: #23473C !important;
            transform: translateY(-1px);
        }

        div[data-testid="stButton"] > button[kind="secondary"] {
            background-color: #FFFFFF !important;
            color: #122B23 !important;
            border: 1px solid #D5DDD9 !important;
            border-radius: 10px !important;
            padding: 12px 20px !important;
            font-weight: 600 !important;
            font-size: 14px !important;
        }

        .organic-art-container {
            width: 100%;
            height: 100vh;
            overflow: hidden;
            display: flex;
            align-items: stretch;
            justify-content: flex-end;
            background-color: #FAF9F6;
        }

        @media (max-width: 900px) {
            .organic-art-container {
                display: none !important;
            }
            .login-left-panel {
                padding: 36px 24px;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    col_left, col_right = st.columns([1, 1.15], gap="small")

    with col_left:
        st.markdown(
            """
            <div class="login-left-panel">
                <div class="brand-row">
                    <svg width="32" height="32" viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <circle cx="9.5" cy="11.5" r="2.6" fill="#2D5A4C"/>
                        <circle cx="16" cy="8.5" r="2.6" fill="#2D5A4C"/>
                        <circle cx="22.5" cy="11.5" r="2.6" fill="#2D5A4C"/>
                        <path d="M16 14.5C11.8 14.5 8.5 18 8.5 21.8C8.5 24.4 10.6 26 13.2 26C14.5 26 15.3 25.5 16 25.5C16.7 25.5 17.5 26 18.8 26C21.4 26 23.5 24.4 23.5 21.8C23.5 18 20.2 14.5 16 14.5Z" fill="#2D5A4C"/>
                    </svg>
                    <span class="brand-title">PetFlow</span>
                </div>
                <div class="login-heading">Bem-vindo de volta</div>
                <div class="login-subheading">
                    Entre com sua conta Google corporativa para acessar o painel da clínica.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Container alinhado ao painel esquerdo para os widgets nativos
        _, form_col, _ = st.columns([0.14, 0.72, 0.14])
        with form_col:
            auth_error = st.session_state.get("auth_error")
            if auth_error:
                st.error(auth_error)
                if st.button("Tentar com outra conta Google", type="secondary", use_container_width=True):
                    st.session_state.pop("auth_error", None)
                    AuthManager.logout()
            else:
                oidc_ready = AuthManager.is_oidc_configured()
                if st.button(
                    "Continuar com Google",
                    type="primary",
                    use_container_width=True,
                    disabled=not oidc_ready,
                ):
                    st.login("google")

                if not oidc_ready:
                    st.caption(
                        "Configuração OAuth pendente: adicione a seção `[auth]` no "
                        "`.streamlit/secrets.toml` (local) ou nos Secrets do Streamlit Cloud."
                    )

            st.markdown(
                '<div class="login-footer-minimal">PetFlow</div>',
                unsafe_allow_html=True,
            )

    with col_right:
        st.markdown(
            """
            <div class="organic-art-container">
                <svg viewBox="0 0 800 900" preserveAspectRatio="none" style="width: 100%; height: 100%;">
                    <rect width="800" height="900" fill="#FAF9F6"/>
                    <path d="M 320,0 C 180,140 240,340 130,520 C 50,650 110,790 0,900 L 800,900 L 800,0 Z" fill="#235347"/>
                    <path d="M 800,260 C 660,300 620,450 510,560 C 410,660 360,790 220,900 L 800,900 Z" fill="#A8C3B4"/>
                    <path d="M 800,480 C 690,520 670,660 570,740 C 490,805 450,860 360,900 L 800,900 Z" fill="#142822"/>
                    <path d="M 800,640 C 710,690 700,770 610,830 C 550,870 500,890 450,900 L 800,900 Z" fill="#E2B06F"/>
                </svg>
            </div>
            """,
            unsafe_allow_html=True,
        )
