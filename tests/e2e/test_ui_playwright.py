"""
Teste E2E com Playwright para o PetFlow ERP.
Uso:
    PETFLOW_URL="https://petflow-erp.streamlit.app/" python tests/e2e/test_ui_playwright.py
Opcional (para testar páginas autenticadas com sessão salva):
    PLAYWRIGHT_STORAGE_STATE="storage_state.json" python tests/e2e/test_ui_playwright.py
"""

import os
import sys

from playwright.sync_api import sync_playwright

APP_URL = os.getenv("PETFLOW_URL", "https://petflow-erp.streamlit.app/")
STORAGE_STATE = os.getenv("PLAYWRIGHT_STORAGE_STATE")


def run_e2e():
    console_errors: list[str] = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context_kwargs = {"viewport": {"width": 1366, "height": 900}}
        if STORAGE_STATE and os.path.exists(STORAGE_STATE):
            context_kwargs["storage_state"] = STORAGE_STATE

        context = browser.new_context(**context_kwargs)
        page = context.new_page()
        page.on(
            "console",
            lambda msg: console_errors.append(msg.text) if msg.type == "error" else None,
        )

        page.goto(APP_URL, wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(3000)

        # Garante ausência de exceções Streamlit
        exceptions = page.locator('[data-testid="stException"]').count()
        assert exceptions == 0, f"Encontradas {exceptions} exceções Streamlit na página inicial!"

        # Se estiver na tela de login, valida elementos esperados
        if page.get_by_text("Bem-vindo de volta").is_visible():
            assert page.get_by_role("button", name="Continuar com Google").is_visible()
            assert not page.locator('[data-testid="stSidebar"]').is_visible()
            print("[OK] Tela de login validada (split-screen + botão Google + sidebar oculta).")
        else:
            # Usuário autenticado: valida fechar e reabrir o menu lateral (regressão)
            sidebar = page.locator('[data-testid="stSidebar"]')
            assert sidebar.is_visible(), "Sidebar deveria estar visível após login."

            collapse_btn = page.locator('[data-testid="stSidebarCollapseButton"] button').first
            if collapse_btn.is_visible():
                collapse_btn.click()
                page.wait_for_timeout(600)

                expand_btn = page.locator(
                    '[data-testid="stExpandSidebarButton"], [data-testid="collapsedControl"]'
                ).first
                assert expand_btn.is_visible(), "Botão de reabrir o menu lateral não está visível!"
                expand_btn.click()
                page.wait_for_timeout(600)
                assert sidebar.is_visible(), "Sidebar não reabriu após clicar no botão de expandir!"
                print("[OK] Regressão do menu lateral (fechar e reabrir) validada.")

        browser.close()

    if console_errors:
        print(f"[AVISO] Erros de console capturados: {console_errors}")
        sys.exit(1)

    print("[OK] E2E Playwright concluído sem erros.")


if __name__ == "__main__":
    run_e2e()
