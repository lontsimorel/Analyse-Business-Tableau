from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd
import time

# -----------------------------
# CONFIG
# -----------------------------
CATEGORIES = {
    "Parfums": "https://www.diptyqueparis.com/fr_fr/l/parfums/tous-les-parfums.html",
    "Bougies & Maison": "https://www.diptyqueparis.com/fr_fr/l/pour-la-maison/bougies-parfumees/see-all.html",
    "Bain & Corps": "https://www.diptyqueparis.com/fr_fr/l/soins-du-visage-et-corps/tous-les-soins.html",
    "Décoration": "https://www.diptyqueparis.com/fr_fr/l/pour-la-maison/accessoires.html"
}

# -----------------------------
# DRIVER
# -----------------------------
options = webdriver.ChromeOptions()
options.add_argument("--start-maximized")

driver = webdriver.Chrome(
    service=webdriver.chrome.service.Service(ChromeDriverManager().install()),
    options=options
)

wait = WebDriverWait(driver, 30)
data = []

# -----------------------------
# FUNCTIONS
# -----------------------------
def load_all_products():
    """Scroll + clique sur 'Afficher plus' tant que possible"""
    while True:
        try:
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(3)

            show_more = driver.find_element(
                By.XPATH, "//button[@aria-label='Afficher plus']"
            )

            driver.execute_script("arguments[0].click();", show_more)
            time.sleep(3)

            print("→ Afficher plus cliqué")

        except:
            print("→ Plus de bouton Afficher plus")
            break

# -----------------------------
# SCRAPING
# -----------------------------
for categorie, url in CATEGORIES.items():
    print(f"\n============================")
    print(f"Scraping : {categorie}")
    print(f"============================")

    driver.get(url)

    # attendre l’apparition des produits (robuste)
    wait.until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, "div.grid-item")
        )
    )

    time.sleep(3)

    # charger tous les produits
    load_all_products()

    produits = driver.find_elements(By.CSS_SELECTOR, "div.grid-item")
    print(f"→ {len(produits)} produits détectés")

    for produit in produits:

        # -------- NOM --------
        try:
            nom = produit.find_element(
                By.CSS_SELECTOR, "a.sf-link.vaimo-product-card__title"
            ).text.strip()
        except:
            nom = ""

        # -------- DESCRIPTION --------
        try:
            description = produit.find_element(
                By.CSS_SELECTOR, "a.sf-link.vaimo-product-card__sub-title"
            ).text.strip()
        except:
            description = ""

        # -------- QUANTITÉ --------
        try:
            quantite = produit.find_element(
                By.CSS_SELECTOR, "div.vaimo-product-card__count"
            ).text.strip()
        except:
            quantite = ""

        # -------- PRIX --------
        try:
            prix = produit.find_element(
                By.CSS_SELECTOR, "a.vaimo-product-card__price"
            ).text.strip()
        except:
            prix = ""

        # ignorer les cartes vides
        if nom == "" and description == "":
            continue

        data.append({
            "categorie": categorie,
            "nom": nom,
            "description": description,
            "quantite": quantite,
            "prix": prix
        })

        # -------- AFFICHAGE CONSOLE --------
        print(f"""
[{categorie}]
Nom        : {nom}
Description: {description}
Quantité   : {quantite}
Prix       : {prix}
----------------------------------------
""")

    # pause entre catégories (anti-timeout)
    time.sleep(5)

# -----------------------------
# EXPORT EXCEL
# -----------------------------
df = pd.DataFrame(data)
df.to_excel("diptyque_produits.xlsx", index=False)

driver.quit()
print("\nScraping terminé  diptyque_produits.xlsx créé")
