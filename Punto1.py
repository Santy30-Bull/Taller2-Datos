from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
from pymongo import MongoClient
import time


client = MongoClient("mongodb://localhost:27017/")
db = client["mercadolibre"]
collection = db["productos"]

print("Conectado a Mongo:", db.list_collection_names())


# Configurar Selenium
service = Service('/usr/bin/chromedriver')
driver = webdriver.Chrome(service=service)
wait = WebDriverWait(driver, 10)

def scrape_search(keyword, max_pages=3):
    base_url = "https://www.mercadolibre.com.co/"
    driver.get(base_url)

    # Espera y escribe en el buscador
    search_box = wait.until(EC.presence_of_element_located((By.ID, "cb1-edit")))
    search_box.clear()
    search_box.send_keys(keyword)

    search_button = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, 'button.nav-search-btn')))
    search_button.click()

    page = 1
    while page <= max_pages:
        print(f"Scraping página {page} de '{keyword}'...")

        # Esperar a que carguen resultados
        wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, 'li.ui-search-layout__item')))
        time.sleep(2)  # pequeño delay por seguridad

        # Parsear
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        items = soup.select('li.ui-search-layout__item')

        for item in items:
            link = item.select_one('a.poly-component__title')
            if not link:
                continue

            url = link.get('href')

            # Entrar al artículo individual
            driver.execute_script("window.open(arguments[0]);", url)
            driver.switch_to.window(driver.window_handles[1])
            time.sleep(2)

            try:
                product_soup = BeautifulSoup(driver.page_source, 'html.parser')

                titulo = product_soup.select_one('h1.ui-pdp-title').get_text(strip=True)
                precio = product_soup.select_one('span.andes-money-amount__fraction')
                precio = int(precio.get_text(strip=True).replace(".", "")) if precio else None

                vendedor = product_soup.select_one('a.ui-pdp-media__action')
                vendedor = vendedor.get_text(strip=True) if vendedor else None

                ubicacion = product_soup.select_one('p.ui-pdp-seller__status-info')
                ubicacion = ubicacion.get_text(strip=True) if ubicacion else None

                data = {
                    "keyword": keyword,
                    "titulo": titulo,
                    "url": url,
                    "precio": precio,
                    "vendedor": vendedor,
                    "ubicacion": ubicacion
                }

                collection.insert_one(data)
                print(f"Guardado: {titulo[:50]}...")

            except Exception as e:
                print("Error en producto:", e)

            # Cerrar pestaña y volver a resultados
            driver.close()
            driver.switch_to.window(driver.window_handles[0])

        # Ir a la siguiente página si existe
        next_button = soup.select_one('a.andes-pagination__link.ui-search-link[title="Siguiente"]')
        if next_button:
            driver.get(next_button['href'])
            page += 1
        else:
            break


# Ejecución con 2 keywords
scrape_search("computador", max_pages=2)
scrape_search("celular", max_pages=2)

driver.quit()
