"""Visita las apps de Streamlit con un navegador real para que no se duerman.

Si la app está en reposo, pulsa el botón "Yes, get this app back up!".
URLs: variable APP_URLS (separadas por espacios o saltos de línea).
"""
import os
import sys

from playwright.sync_api import sync_playwright

URLS = os.environ.get("APP_URLS", "https://prestamos-m3k.streamlit.app").split()
BOTON = "button:has-text('get this app back up'), button:has-text('Wake up')"


def visitar(browser, url):
    page = browser.new_page()
    try:
        page.goto(url, wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(8000)
        despertada = False
        boton = page.locator(BOTON)
        if boton.count():
            boton.first.click()
            despertada = True
            page.wait_for_timeout(45000)
        # La app real vive en un iframe; basta con que haya cargado la página.
        print(f"OK {url} (estaba dormida: {despertada})")
        return True
    except Exception as exc:  # noqa: BLE001
        print(f"FALLO {url}: {exc}")
        return False
    finally:
        page.close()


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        resultados = [visitar(browser, u) for u in URLS]
        browser.close()
    sys.exit(0 if all(resultados) else 1)


main()
