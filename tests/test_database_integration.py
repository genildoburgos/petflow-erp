import unittest

from sqlalchemy import text

from src.database.connection import get_engine, test_connection
from src.services.atendimento_service import AtendimentoService
from src.services.cadastro_service import CadastroService
from src.services.compra_service import CompraService
from src.services.estoque_service import EstoqueService
from src.services.financeiro_service import FinanceiroService
from src.services.venda_service import VendaService


class TestDatabaseIntegration(unittest.TestCase):
    """
    Testes de integração contra o PostgreSQL (Supabase).
    Executa verificações de saúde, schema, queries dos 6 serviços e teste transacional com ROLLBACK.
    """

    def test_01_connection_and_pooler(self):
        ok, msg = test_connection()
        self.assertTrue(ok, f"Falha na conexão com o banco: {msg}")

        # Executa múltiplas queries seguidas para garantir compatibilidade com Transaction Pooler (porta 6543)
        engine = get_engine()
        with engine.connect() as conn:
            for i in range(5):
                val = conn.execute(text("SELECT :n AS n"), {"n": i}).scalar()
                self.assertEqual(val, i)

    def test_02_core_tables_exist(self):
        expected_tables = {
            "colaboradores",
            "tutores",
            "animais",
            "produtos",
            "servicos",
            "vendas",
            "compras",
            "movimentacoes_estoque",
            "financeiro_lancamentos",
        }
        engine = get_engine()
        with engine.connect() as conn:
            rows = conn.execute(
                text(
                    "SELECT table_name FROM information_schema.tables "
                    "WHERE table_schema = 'public'"
                )
            ).scalars().all()
        existing = set(rows)
        missing = expected_tables - existing
        self.assertFalse(missing, f"Tabelas ausentes no schema public: {sorted(missing)}")

    def test_03_authorized_colaboradores_active(self):
        engine = get_engine()
        with engine.connect() as conn:
            emails = conn.execute(
                text(
                    "SELECT LOWER(COALESCE(auth_email, email)) FROM colaboradores WHERE ativo = TRUE"
                )
            ).scalars().all()
        self.assertIn("assuero.ximenes@ufape.edu.br", emails)
        self.assertIn("gnldburgos@gmail.com", emails)

    def test_04_service_layer_read_queries(self):
        # Valida que todas as queries de leitura dos 6 serviços executam sem erro de SQL/schema
        self.assertIsInstance(CadastroService.listar_especies(), list)
        self.assertIsInstance(CadastroService.listar_tutores(), list)
        self.assertIsInstance(CadastroService.listar_animais(), list)
        self.assertIsInstance(CadastroService.listar_colaboradores(), list)
        self.assertIsInstance(CadastroService.listar_produtos(), list)
        self.assertIsInstance(CadastroService.listar_servicos(), list)
        self.assertIsInstance(EstoqueService.listar_posicao_estoque(), list)
        self.assertIsInstance(EstoqueService.listar_movimentacoes(limit=5), list)
        self.assertIsInstance(FinanceiroService.obter_resumo_caixa(), dict)
        self.assertIsInstance(FinanceiroService.listar_lancamentos(), list)
        self.assertIsInstance(AtendimentoService.listar_atendimentos_estetica_dia(), list)
        self.assertIsInstance(AtendimentoService.listar_consultas_recentes(limit=5), list)
        self.assertIsInstance(CompraService.listar_compras_recentes(limit=5), list)
        self.assertIsInstance(VendaService.listar_vendas_recentes(limit=5), list)

    def test_05_transactional_write_with_rollback(self):
        """
        Valida escrita e constraint em transação isolada com ROLLBACK garantido (zero sujeira no banco).
        """
        engine = get_engine()
        with engine.connect() as conn:
            trans = conn.begin()
            try:
                inserted_id = conn.execute(
                    text("INSERT INTO especies (nome) VALUES (:nome) RETURNING id"),
                    {"nome": "__teste_integracao_rollback__"},
                ).scalar()
                self.assertIsNotNone(inserted_id)
            finally:
                trans.rollback()

            still_exists = conn.execute(
                text("SELECT COUNT(*) FROM especies WHERE nome = :nome"),
                {"nome": "__teste_integracao_rollback__"},
            ).scalar()
            self.assertEqual(still_exists, 0)


if __name__ == "__main__":
    unittest.main()
