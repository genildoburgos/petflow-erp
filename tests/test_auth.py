import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import streamlit as st

from src.auth.auth_manager import AuthManager


class TestAuthManager(unittest.TestCase):
    def setUp(self):
        st.session_state.clear()

    def test_unauthenticated_user_returns_none(self):
        fake_user = SimpleNamespace(is_logged_in=False, email=None)
        with patch.object(st, "user", fake_user, create=True):
            colaborador, err = AuthManager.authenticate_google_user()
        self.assertIsNone(colaborador)
        self.assertIsNone(err)

    def test_authorized_google_user_in_colaboradores(self):
        fake_user = SimpleNamespace(is_logged_in=True, email="assuero.ximenes@ufape.edu.br")
        expected_row = {
            "id": 1,
            "nome": "Prof. Dr. Assuero Ximenes",
            "cargo": "GERENTE",
            "crmv": None,
            "percentual_comissao": 0.0,
            "auth_email": "assuero.ximenes@ufape.edu.br",
        }

        mock_conn = MagicMock()
        mock_conn.execute.return_value.mappings.return_value.first.return_value = expected_row
        mock_engine = MagicMock()
        mock_engine.connect.return_value.__enter__.return_value = mock_conn

        with patch.object(st, "user", fake_user, create=True), patch(
            "src.auth.auth_manager.get_engine", return_value=mock_engine
        ):
            colaborador, err = AuthManager.authenticate_google_user()

        self.assertIsNone(err)
        self.assertEqual(colaborador["nome"], "Prof. Dr. Assuero Ximenes")
        self.assertEqual(colaborador["cargo"], "GERENTE")
        self.assertTrue(st.session_state.get("authenticated"))

    def test_unauthorized_google_user_is_denied_without_fallback(self):
        fake_user = SimpleNamespace(is_logged_in=True, email="intruso@gmail.com")

        mock_conn = MagicMock()
        mock_conn.execute.return_value.mappings.return_value.first.return_value = None
        mock_engine = MagicMock()
        mock_engine.connect.return_value.__enter__.return_value = mock_conn

        with patch.object(st, "user", fake_user, create=True), patch(
            "src.auth.auth_manager.get_engine", return_value=mock_engine
        ):
            colaborador, err = AuthManager.authenticate_google_user()

        self.assertIsNone(colaborador)
        self.assertIsNotNone(err)
        self.assertIn("intruso@gmail.com", err)
        self.assertFalse(st.session_state.get("authenticated", False))


if __name__ == "__main__":
    unittest.main()
