from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd
import time

# -------------------------------------------------
# CONFIG – COLLECTIONS BOUgIES & MAISON
# -------------------------------------------------
COLLECTIONS_BM = {
    "Les mondes de Diptyque": "https://www.diptyqueparis.com/fr_fr/l/pour-la-maison/collections/les-mondes-de-diptyque.html",
    "34 boulevard saint-germain": "https://www.diptyqueparis.com/fr_fr/l/pour-la-maison/collections/collection-34.html",
    "Baies": "https://www.diptyqueparis.com/fr_fr/l/pour-la-maison/collections/baies.html",
    "Figuier": "https://www.diptyqueparis.com/fr_fr/l/pour-la-maison/collections/figuier.html",
    "Feu de bois": "https://www.diptyqueparis.com/fr_fr/l/pour-la-maison/collections/feu-de-bois.html",
    "Roses": "https://www.diptyqueparis.com/fr_fr/l/pour-la-maison/collections/rose.html",
    "Ambre": "https://www.diptyqueparis.com/fr_fr/l/pour-la-maison/collections/ambre.html",
    "La droguerie": "https://www.diptyqueparis.com/fr_fr/l/pour-la-maison/collections/collection-la-droguerie.html"
}

# -------------------------------------------------
# DRIVER
# -------------------------------------------------
options = webdriver.ChromeOptions()
options.add_argument("--start-maximized")

driver = webdriver.Chrome(
    service=webdriver.chrome.service.Service(ChromeDriverManager().install()),
    options=options
)

wait = WebDriverWait(driver, 30)
data = []

# -------------------------------------------------
# SCRAPING
# -------------------------------------------------
for collection, url in COLLECTIONS_BM.items():
    print(f"\n============================")
    print(f"Collection B&M : {collection}")
    print(f"============================")

    driver.get(url)
    time.sleep(2)

    # -------- CLIQUER SUR "VOIR TOUS LES PRODUITS" SI PRÉSENT --------
    try:
        see_all_btn = driver.find_element(
            By.XPATH,
            "//button[contains(.,'Voir tous les produits')]"
        )
        driver.execute_script("arguments[0].scrollIntoView(true);", see_all_btn)
        time.sleep(1)
        driver.execute_script("arguments[0].click();", see_all_btn)
        print("→ Bouton 'Voir tous les produits' cliqué")
        time.sleep(2)
    except:
        print("→ Pas de bouton 'Voir tous les produits'")

    # -------- ATTENTE ROBUSTE PRODUITS --------
    try:
        wait.until(
            EC.any_of(
                EC.presence_of_element_located((By.CSS_SELECTOR, "div[data-testid='product-card']")),
                EC.presence_of_element_located((By.CSS_SELECTOR, "div.sf-product-card"))
            )
        )
    except:
        print(" Aucun produit trouvé")
        continue

    products = driver.find_elements(By.CSS_SELECTOR, "div[data-testid='product-card']")
    if not products:
        products = driver.find_elements(By.CSS_SELECTOR, "div.sf-product-card")

    print(f"→ {len(products)} produits trouvés")

    for item in products:

        try:
            nom = item.find_element(
                By.CSS_SELECTOR, "a.sf-link.vaimo-product-card__title"
            ).text.strip()
        except:
            nom = ""

        try:
            description = item.find_element(
                By.CSS_SELECTOR, "a.sf-link.vaimo-product-card__sub-title"
            ).text.strip()
        except:
            description = ""

        try:
            quantite = item.find_element(
                By.CSS_SELECTOR, "div.vaimo-product-card__count"
            ).text.strip()
        except:
            quantite = ""

        try:
            prix = item.find_element(
                By.CSS_SELECTOR, "a.vaimo-product-card__price"
            ).text.strip()
        except:
            prix = ""

        if nom == "" and description == "":
            continue

        data.append({
            "collection": collection,
            "nom": nom,
            "description": description,
            "quantite": quantite,
            "prix": prix
        })

        print(f"""
[{collection}]
Nom        : {nom}
Description: {description}
Quantité   : {quantite}
Prix       : {prix}
----------------------------------------
""")

    time.sleep(3)

# -------------------------------------------------
# EXPORT EXCEL
# -------------------------------------------------
df = pd.DataFrame(data)
df.to_excel("BougiesMaison_collections.xlsx", index=False)

driver.quit()
print("\nScraping terminé BougiesMaison_collections.xlsx créé")
