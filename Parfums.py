from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd
import time

# -------------------------------------------------
# CONFIG – COLLECTIONS PARFUMS
# -------------------------------------------------
COLLECTIONS = {
    "Orphéon": "https://www.diptyqueparis.com/fr_fr/l/parfums/collections/orpheon.html",
    "Fleur de Peau": "https://www.diptyqueparis.com/fr_fr/l/parfums/collections/fleur-de-peau.html",
    "Eau des Sens": "https://www.diptyqueparis.com/fr_fr/l/parfums/collections/eau-des-sens.html",
    "Do Son": "https://www.diptyqueparis.com/fr_fr/l/parfums/collections/do-son.html",
    "L'Eau Papier": "https://www.diptyqueparis.com/fr_fr/l/parfums/collections/leau-papier.html",
    "Philosykos": "https://www.diptyqueparis.com/fr_fr/l/parfums/collections/philosykos.html",
    "Tam Dao": "https://www.diptyqueparis.com/fr_fr/l/parfums/collections/tam-dao.html",
    "Eau Rose": "https://www.diptyqueparis.com/fr_fr/l/parfums/collections/eau-rose.html",
    "Autres collections": "https://www.diptyqueparis.com/fr_fr/l/parfums/collections/autres-collections.html"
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
for collection, url in COLLECTIONS.items():
    print(f"\n============================")
    print(f"Collection : {collection}")
    print(f"============================")

    driver.get(url)
    time.sleep(2)

    # -------- CLIQUER SUR "VOIR TOUS LES PRODUITS" SI PRÉSENT --------
    try:
        voir_tous = driver.find_element(
            By.XPATH, "//button[contains(.,'Voir tous les produits')]"
        )
        driver.execute_script("arguments[0].scrollIntoView(true);", voir_tous)
        time.sleep(1)
        driver.execute_script("arguments[0].click();", voir_tous)
        print("→ Bouton 'Voir tous les produits' cliqué")
        time.sleep(2)
    except:
        print("→ Pas de bouton 'Voir tous les produits'")

    # -------- ATTENTE ROBUSTE DES PRODUITS --------
    try:
        wait.until(
            EC.any_of(
                EC.presence_of_element_located((By.CSS_SELECTOR, "div[data-testid='product-card']")),
                EC.presence_of_element_located((By.CSS_SELECTOR, "div.sf-product-card"))
            )
        )
    except:
        print("⚠️ Aucun produit détecté, passage à la collection suivante")
        continue

    # -------- RÉCUPÉRATION DES PRODUITS --------
    produits = driver.find_elements(By.CSS_SELECTOR, "div[data-testid='product-card']")
    if not produits:
        produits = driver.find_elements(By.CSS_SELECTOR, "div.sf-product-card")

    print(f"→ {len(produits)} produits trouvés")

    for produit in produits:

        try:
            nom = produit.find_element(
                By.CSS_SELECTOR, "a.sf-link.vaimo-product-card__title"
            ).text.strip()
        except:
            nom = ""

        try:
            description = produit.find_element(
                By.CSS_SELECTOR, "a.sf-link.vaimo-product-card__sub-title"
            ).text.strip()
        except:
            description = ""

        try:
            quantite = produit.find_element(
                By.CSS_SELECTOR, "div.vaimo-product-card__count"
            ).text.strip()
        except:
            quantite = ""

        try:
            prix = produit.find_element(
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
df.to_excel("Parfums_collections.xlsx", index=False)

driver.quit()
print("\nScraping terminé  Parfums_collections.xlsx créé")
