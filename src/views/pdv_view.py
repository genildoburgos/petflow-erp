import streamlit as st
import pandas as pd
from src.auth.auth_manager import AuthManager
from src.services.venda_service import VendaService, EstoqueInsuficienteError
from src.services.cadastro_service import CadastroService
from src.services.atendimento_service import AtendimentoService


def _fmt_qtd(val) -> str:
    f = float(val or 0)
    return str(int(f)) if f.is_integer() else f"{f:.2f}".replace(".", ",")


def _fmt_brl(val: float) -> str:
    return f"R$ {val:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


@st.dialog("Histórico de Vendas Recentes", width="large")
def _modal_historico_vendas():
    try:
        vendas = VendaService.listar_vendas_recentes(limit=15)
        if not vendas:
            st.info("Nenhuma venda registrada recentemente.")
            return
        df_v = pd.DataFrame(
            [
                {
                    "Venda": v["numero_venda"],
                    "Data/Hora": pd.to_datetime(v["data_venda"]).strftime("%d/%m/%Y %H:%M"),
                    "Cliente/Tutor": v["tutor_nome"],
                    "Operador": v["operador_caixa"],
                    "Pagamento": v["forma_pagamento"],
                    "Total": _fmt_brl(float(v["valor_total"])),
                    "Status": v["status"],
                }
                for v in vendas
            ]
        )
        st.dataframe(df_v, use_container_width=True, hide_index=True)
    except Exception as e:
        st.error(f"Erro ao carregar histórico de vendas: {e}")


def render_pdv_view():
    hdr_left, hdr_right = st.columns([3.5, 1.2])
    with hdr_left:
        st.title("Frente de Caixa (PDV)")
        st.caption("Faturamento rápido de serviços de estética, consultas e produtos da clínica.")
    with hdr_right:
        st.write("")
        if st.button("Histórico de Vendas", use_container_width=True, key="btn_open_hist_vendas"):
            _modal_historico_vendas()

    # Estado do carrinho
    if "pdv_carrinho" not in st.session_state:
        st.session_state.pdv_carrinho = []
    if "pdv_servico_vinculado" not in st.session_state:
        st.session_state.pdv_servico_vinculado = None
    if "pdv_tutor_auto_id" not in st.session_state:
        st.session_state.pdv_tutor_auto_id = None

    operador_atual = AuthManager.get_current_colaborador() or {
        "id": 1,
        "nome": "Operador",
        "cargo": "GERENTE",
    }

    # Carrega dados mestres
    try:
        tutores = CadastroService.listar_tutores()
        produtos = CadastroService.listar_produtos(apenas_revenda=True)
        estetica_pendente = AtendimentoService.listar_estetica_pendente_pagamento()
        consultas_pendente = AtendimentoService.listar_consultas_pendente_pagamento()
    except Exception as e:
        tutores, produtos, estetica_pendente, consultas_pendente = [], [], [], []
        st.error(f"Erro ao carregar dados do PDV: {e}")

    col_esquerda, col_direita = st.columns([3, 2], gap="large")

    with col_esquerda:
        # 1. Serviços Prontos para Faturamento (Cards clicáveis + Comanda Automática)
        st.subheader("1. Serviços Prontos para Faturamento")
        total_servicos_prontos = len(estetica_pendente) + len(consultas_pendente)

        if total_servicos_prontos == 0:
            st.caption("Nenhum banho/tosa ou consulta aguardando pagamento no momento.")
        else:
            cards_cols = st.columns(2)
            card_idx = 0

            for e in estetica_pendente:
                with cards_cols[card_idx % 2]:
                    with st.container(border=True):
                        st.markdown(f"**{e['servico_nome']}** `{e['numero_os']}`")
                        st.caption(f"Pet: {e['animal_nome']} • {_fmt_brl(float(e['valor_servico']))}")
                        ja_no_carrinho = bool(
                            st.session_state.pdv_servico_vinculado
                            and st.session_state.pdv_servico_vinculado["tipo"] == "ESTETICA"
                            and st.session_state.pdv_servico_vinculado["id"] == e["id"]
                        )
                        if st.button(
                            "✓ No Carrinho" if ja_no_carrinho else "+ Adicionar ao Carrinho",
                            type="secondary" if ja_no_carrinho else "primary",
                            use_container_width=True,
                            disabled=ja_no_carrinho,
                            key=f"pdv_add_est_{e['id']}",
                        ):
                            st.session_state.pdv_servico_vinculado = {
                                "tipo": "ESTETICA",
                                "id": e["id"],
                                "nome": f"{e['servico_nome']} ({e['animal_nome']})",
                                "valor": float(e["valor_servico"]),
                            }
                            if e.get("tutor_id"):
                                st.session_state.pdv_tutor_auto_id = e["tutor_id"]
                            st.rerun()
                card_idx += 1

            for c in consultas_pendente:
                with cards_cols[card_idx % 2]:
                    with st.container(border=True):
                        st.markdown(f"**Consulta Veterinária** `{c['numero_consulta']}`")
                        st.caption(
                            f"Pet: {c['animal_nome']} • Dr(a). {c['veterinario_nome']} • "
                            f"{_fmt_brl(float(c['valor_consulta']))}"
                        )
                        ja_no_carrinho = bool(
                            st.session_state.pdv_servico_vinculado
                            and st.session_state.pdv_servico_vinculado["tipo"] == "CLINICA"
                            and st.session_state.pdv_servico_vinculado["id"] == c["id"]
                        )
                        if st.button(
                            "✓ No Carrinho" if ja_no_carrinho else "+ Adicionar ao Carrinho",
                            type="secondary" if ja_no_carrinho else "primary",
                            use_container_width=True,
                            disabled=ja_no_carrinho,
                            key=f"pdv_add_cons_{c['id']}",
                        ):
                            st.session_state.pdv_servico_vinculado = {
                                "tipo": "CLINICA",
                                "id": c["id"],
                                "nome": f"Consulta {c['numero_consulta']} ({c['animal_nome']})",
                                "valor": float(c["valor_consulta"]),
                            }
                            if c.get("tutor_id"):
                                st.session_state.pdv_tutor_auto_id = c["tutor_id"]
                            st.rerun()
                card_idx += 1

        st.markdown("---")

        # 2. Cliente / Tutor e Operador travado
        st.subheader("2. Cliente / Tutor")
        dict_tutores = {"Cliente Balcão (Não identificado)": None}
        id_to_label = {None: "Cliente Balcão (Não identificado)"}
        for t in tutores:
            label = f"{t['nome']} ({t['telefone']})"
            dict_tutores[label] = t["id"]
            id_to_label[t["id"]] = label

        opcoes_tutores = list(dict_tutores.keys())
        default_tutor_label = id_to_label.get(
            st.session_state.pdv_tutor_auto_id, "Cliente Balcão (Não identificado)"
        )
        default_tutor_idx = (
            opcoes_tutores.index(default_tutor_label)
            if default_tutor_label in opcoes_tutores
            else 0
        )

        c_tut, c_op = st.columns([2, 1.2])
        with c_tut:
            tutor_sel = st.selectbox(
                "Selecione ou busque o tutor",
                options=opcoes_tutores,
                index=default_tutor_idx,
            )
        with c_op:
            st.text_input(
                "Operador de Caixa",
                value=f"{operador_atual['nome']} ({operador_atual['cargo']})",
                disabled=True,
            )

        st.markdown("---")

        # 3. Adicionar Produtos & Medicamentos
        st.subheader("3. Adicionar Produtos & Medicamentos")
        dict_prods = {}
        for p in produtos:
            qtd_fmt = _fmt_qtd(p["estoque_atual"])
            alerta = " [Estoque baixo]" if float(p["estoque_atual"] or 0) <= float(p.get("estoque_minimo") or 0) else ""
            label = (
                f"{p['nome']} • Estoque: {qtd_fmt} {p['unidade_medida']}{alerta} — "
                f"{_fmt_brl(float(p['preco_venda']))}"
            )
            dict_prods[label] = p

        col_p1, col_p2, col_p3 = st.columns([3.2, 1, 1.1])
        with col_p1:
            prod_sel = (
                st.selectbox("Buscar produto por nome", options=list(dict_prods.keys()))
                if dict_prods
                else None
            )
        with col_p2:
            qtd_item = st.number_input("Qtd", min_value=1, value=1, step=1)
        with col_p3:
            st.write("")
            st.write("")
            if st.button("+ Adicionar", type="secondary", use_container_width=True):
                if prod_sel:
                    prod_info = dict_prods[prod_sel]
                    st.session_state.pdv_carrinho.append(
                        {
                            "produto_id": prod_info["id"],
                            "nome": prod_info["nome"],
                            "quantidade": float(qtd_item),
                            "preco_unitario": float(prod_info["preco_venda"]),
                            "subtotal": float(qtd_item) * float(prod_info["preco_venda"]),
                        }
                    )
                    st.rerun()

    # Coluna Direita: Resumo do Carrinho em card estruturado
    with col_direita:
        with st.container(border=True):
            st.subheader("Resumo do Carrinho")

            subtotal_servico = 0.0
            if st.session_state.pdv_servico_vinculado:
                srv = st.session_state.pdv_servico_vinculado
                subtotal_servico = srv["valor"]
                c_s1, c_s2 = st.columns([3, 1])
                with c_s1:
                    st.markdown(f"**{srv['nome']}**")
                    st.caption(f"Serviço • {_fmt_brl(srv['valor'])}")
                with c_s2:
                    if st.button("Remover", key="btn_rm_srv", use_container_width=True):
                        st.session_state.pdv_servico_vinculado = None
                        st.session_state.pdv_tutor_auto_id = None
                        st.rerun()

            subtotal_produtos = 0.0
            if st.session_state.pdv_carrinho:
                df_itens = []
                for item in st.session_state.pdv_carrinho:
                    subtotal_produtos += item["subtotal"]
                    df_itens.append(
                        {
                            "Item": item["nome"],
                            "Qtd": _fmt_qtd(item["quantidade"]),
                            "Unit.": _fmt_brl(item["preco_unitario"]),
                            "Total": _fmt_brl(item["subtotal"]),
                        }
                    )
                st.dataframe(pd.DataFrame(df_itens), use_container_width=True, hide_index=True)
                if st.button("Limpar produtos", use_container_width=True):
                    st.session_state.pdv_carrinho = []
                    st.rerun()
            elif not st.session_state.pdv_servico_vinculado:
                st.info("O carrinho está vazio. Selecione um serviço pronto ou adicione produtos.")

            subtotal_geral = subtotal_produtos + subtotal_servico
            st.markdown("---")

            tipo_desconto = st.radio(
                "Tipo de Desconto",
                options=["R$", "%"],
                horizontal=True,
                label_visibility="collapsed",
            )
            col_desc, col_pgto = st.columns(2)
            with col_desc:
                if tipo_desconto == "%":
                    perc_desc = st.number_input(
                        "Desconto (%)", min_value=0.0, max_value=100.0, value=0.0, step=5.0
                    )
                    desconto = round(subtotal_geral * (perc_desc / 100.0), 2)
                else:
                    desconto = st.number_input(
                        "Desconto (R$)",
                        min_value=0.0,
                        max_value=float(subtotal_geral) if subtotal_geral > 0 else 0.0,
                        value=0.0,
                        step=1.0,
                    )
            with col_pgto:
                forma_pgto = st.selectbox(
                    "Forma de Pagamento *",
                    ["PIX", "CARTAO_CREDITO", "CARTAO_DEBITO", "DINHEIRO", "FIADO_PARCELADO"],
                )

            valor_total = max(0.0, subtotal_geral - desconto)

            st.metric(
                label="VALOR TOTAL A PAGAR",
                value=_fmt_brl(valor_total),
                help=f"Subtotal: {_fmt_brl(subtotal_geral)} • Desconto: {_fmt_brl(desconto)}",
            )

            obs_venda = st.text_input("Observações da Venda (Opcional)")

            btn_label = f"Confirmar Recebimento — {_fmt_brl(valor_total)}"
            if st.button(btn_label, type="primary", use_container_width=True):
                if subtotal_geral <= 0:
                    st.error("Adicione ao menos um produto ou serviço ao carrinho.")
                else:
                    try:
                        atendimento_id = (
                            st.session_state.pdv_servico_vinculado["id"]
                            if st.session_state.pdv_servico_vinculado
                            and st.session_state.pdv_servico_vinculado["tipo"] == "ESTETICA"
                            else None
                        )
                        consulta_id = (
                            st.session_state.pdv_servico_vinculado["id"]
                            if st.session_state.pdv_servico_vinculado
                            and st.session_state.pdv_servico_vinculado["tipo"] == "CLINICA"
                            else None
                        )

                        res_venda = VendaService.finalizar_venda(
                            colaborador_caixa_id=operador_atual["id"],
                            forma_pagamento=forma_pgto,
                            itens_produtos=st.session_state.pdv_carrinho,
                            tutor_id=dict_tutores[tutor_sel],
                            atendimento_estetica_id=atendimento_id,
                            consulta_id=consulta_id,
                            desconto=desconto,
                            observacoes=obs_venda,
                        )

                        st.success(
                            f"Venda **{res_venda['numero_venda']}** confirmada! "
                            "Estoque atualizado e receita registrada no financeiro."
                        )
                        st.session_state.pdv_carrinho = []
                        st.session_state.pdv_servico_vinculado = None
                        st.session_state.pdv_tutor_auto_id = None
                    except EstoqueInsuficienteError as ee:
                        st.error(f"Estoque insuficiente: {ee}")
                    except Exception as e:
                        st.error(f"Erro ao confirmar recebimento: {e}")


if __name__ == "__main__":
    render_pdv_view()
