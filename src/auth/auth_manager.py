import streamlit as st
from sqlalchemy import text
from src.database.connection import get_engine


class AuthManager:
    @staticmethod
    def get_google_sso_email() -> str | None:
        """
        Retorna o e-mail do usuário autenticado nativamente via Google OIDC (st.user).
        Retorna None caso o usuário não esteja autenticado.
        """
        try:
            user_obj = getattr(st, "user", None)
            if user_obj is not None and getattr(user_obj, "is_logged_in", False) is True:
                email_val = getattr(user_obj, "email", None)
                if email_val:
                    return str(email_val).strip().lower()
        except Exception:
            pass

        return None

    @staticmethod
    def is_oidc_configured() -> bool:
        """
        Verifica se a seção [auth] e [auth.google] estão configuradas nos secrets do Streamlit.
        """
        try:
            auth_sec = st.secrets.get("auth")
            if not auth_sec:
                return False
            google_sec = auth_sec.get("google", {})
            return bool(
                auth_sec.get("redirect_uri")
                and auth_sec.get("cookie_secret")
                and google_sec.get("client_id")
                and google_sec.get("client_secret")
            )
        except Exception:
            return False

    @staticmethod
    def authenticate_google_user() -> tuple[dict | None, str | None]:
        """
        Valida o usuário autenticado via Google OIDC contra a tabela `colaboradores`.
        Retorna (colaborador_dict, None) em caso de sucesso, ou (None, mensagem_erro).
        """
        email = AuthManager.get_google_sso_email()
        if not email:
            return None, None

        cached = st.session_state.get("current_user")
        if cached and cached.get("auth_email", "").lower() == email:
            return cached, None

        try:
            engine = get_engine()
            with engine.connect() as conn:
                query = text("""
                    SELECT id, nome, cargo, crmv, percentual_comissao,
                           COALESCE(auth_email, email) AS auth_email
                    FROM colaboradores
                    WHERE (LOWER(auth_email) = LOWER(:email) OR LOWER(email) = LOWER(:email))
                      AND ativo = TRUE
                    LIMIT 1
                """)
                result = conn.execute(query, {"email": email}).mappings().first()
                if result:
                    res_dict = dict(result)
                    st.session_state["current_user"] = res_dict
                    st.session_state["authenticated"] = True
                    return res_dict, None

                return None, (
                    f"A conta **{email}** foi autenticada pelo Google, mas não possui "
                    "cadastro ativo na tabela de colaboradores. Solicite liberação ao administrador."
                )
        except Exception as exc:
            return None, f"Não foi possível validar suas credenciais no banco de dados: {exc}"

    @staticmethod
    def get_current_colaborador() -> dict | None:
        """
        Retorna o colaborador autenticado na sessão atual, ou None se não autorizado.
        """
        cached = st.session_state.get("current_user")
        if cached:
            return cached

        colaborador, _ = AuthManager.authenticate_google_user()
        return colaborador

    @staticmethod
    def logout():
        """
        Limpa a sessão local e encerra a sessão OIDC do Streamlit.
        """
        st.session_state["authenticated"] = False
        st.session_state["current_user"] = None
        try:
            st.logout()
        except Exception:
            st.rerun()

    @staticmethod
    def render_user_badge():
        """
        Renderiza o card de operador conectado e botão de encerramento de sessão na barra lateral.
        """
        user = AuthManager.get_current_colaborador()
        if not user:
            return None

        cargo_label = {
            "VETERINARIO": f"Médica Veterinária ({user.get('crmv') or 'CRMV Ativo'})",
            "GERENTE": "Gestor Geral da Unidade",
            "TOSADOR": "Especialista em Estética Pet",
            "BANHISTA": "Operador de Banho & Higiene",
            "RECEPCIONISTA": "Atendimento & Frente de Loja",
        }.get(user.get("cargo", "GERENTE"), user.get("cargo", "Operador"))

        with st.sidebar:
            st.markdown(
                f"""
                <div style="background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 10px; padding: 14px 16px; margin-bottom: 16px;">
                    <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 6px;">
                        <span style="font-size: 11px; font-weight: 700; color: #0D9488; text-transform: uppercase; letter-spacing: 0.5px;">● Operador Ativo</span>
                        <span style="font-size: 11px; color: #64748B;">ID #{user.get('id', 1):03d}</span>
                    </div>
                    <div style="font-size: 14px; font-weight: 700; color: #0F172A; line-height: 1.3;">{user['nome']}</div>
                    <div style="font-size: 12px; color: #475569; margin-top: 2px;">{cargo_label}</div>
                    <div style="font-size: 11px; color: #94A3B8; margin-top: 4px; overflow: hidden; text-overflow: ellipsis;">{user.get('auth_email', '')}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            if st.button("🚪 Encerrar Sessão", use_container_width=True, key="btn_logout_sidebar"):
                AuthManager.logout()

        return user
