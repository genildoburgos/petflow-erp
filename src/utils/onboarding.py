import streamlit as st


@st.dialog("Guia Rápido — Como usar o PetFlow ERP", width="large")
def show_onboarding_dialog():
    """
    Modal interativo de Onboarding explicando o fluxo operacional completo da clínica.
    """
    st.markdown(
        """
        <div style="background: #F1F5F2; border-left: 4px solid #235347; border-radius: 8px; padding: 12px 16px; margin-bottom: 16px;">
            <div style="font-weight: 700; color: #122B23; font-size: 14px;">Fluxo integrado em 4 etapas</div>
            <div style="color: #5C6B64; font-size: 13px; margin-top: 2px;">
                Cada módulo conversa automaticamente com o estoque e o financeiro da unidade.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns(2)
    with col1:
        with st.container(border=True):
            st.markdown("#### 1. Cadastros & Equipe")
            st.caption(
                "Cadastre **Tutores**, **Pets**, **Serviços** (banho, tosa, consulta) e **Produtos** "
                "de revenda ou insumos. Os dados alimentam todo o ERP."
            )
        with st.container(border=True):
            st.markdown("#### 3. Frente de Caixa (PDV)")
            st.caption(
                "Clique em qualquer **serviço pronto** (Banho/Tosa ou Consulta) para puxar o tutor "
                "automaticamente, adicione produtos, aplique desconto em **R$ ou %** e confirme o recebimento."
            )

    with col2:
        with st.container(border=True):
            st.markdown("#### 2. Atendimento Clínico & Estética")
            st.caption(
                "Use **`+ Novo Check-in de Entrada`** para receber o pet na esteira Kanban e avance "
                "as etapas com 1 clique. Na aba **Consultório**, registre prontuários e prescrições."
            )
        with st.container(border=True):
            st.markdown("#### 4. Compras, Estoque & Financeiro")
            st.caption(
                "Lance notas fiscais em **Compras** para repor estoque e gerar contas a pagar. "
                "Acompanhe alertas de reposição em **Estoque** e o fluxo de caixa em **Financeiro**."
            )

    st.write("")
    if st.button("Entendi, começar a usar", type="primary", use_container_width=True):
        st.session_state["onboarding_dismissed"] = True
        st.rerun()


def render_onboarding_banner():
    """
    Exibe um cartão discreto de primeiros passos no Painel Executivo (dispensável).
    """
    if st.session_state.get("onboarding_dismissed", False):
        return

    with st.container(border=True):
        c_text, c_btn1, c_btn2 = st.columns([4, 1.4, 1])
        with c_text:
            st.markdown("**Primeira vez no PetFlow?** Conheça o fluxo rápido: *Cadastro → Check-in → Caixa → Financeiro*.")
        with c_btn1:
            if st.button("Ver Guia Rápido", type="primary", use_container_width=True, key="btn_home_open_onboarding"):
                show_onboarding_dialog()
        with c_btn2:
            if st.button("Ocultar", use_container_width=True, key="btn_home_dismiss_onboarding"):
                st.session_state["onboarding_dismissed"] = True
                st.rerun()
