from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd
import time

# --------------------------------------------
# CONFIG – CATEGORIES DECORATION
# --------------------------------------------
CATEGORIES_DECORATION = {
    "Photophores": "https://www.diptyqueparis.com/fr_fr/l/decoration/photophores.html",
    "Bougeoirs": "https://www.diptyqueparis.com/fr_fr/l/decoration/bougeoirs.html",
    "Couvercles & socles": "https://www.diptyqueparis.com/fr_fr/l/decoration/couvercles-et-eteignoirs.html",
    "Artisanat d'art": "https://www.diptyqueparis.com/fr_fr/l/decoration/artisanat.html",
    "Vases": "https://www.diptyqueparis.com/fr_fr/l/decoration/vases.html",
    "Accessoires de salle de bain": "https://www.diptyqueparis.com/fr_fr/l/decoration/accessoires-de-salle-de-bain.html",
    "Les Mondes de Diptyque": "https://www.diptyqueparis.com/fr_fr/l/pour-la-maison/collections/les-mondes-de-diptyque.html",
    "Vide-poches": "https://www.diptyqueparis.com/fr_fr/l/decoration/vide-poches.html",
    "Papeterie": "https://www.diptyqueparis.com/fr_fr/l/decoration/papeterie.html"
}

# --------------------------------------------
# DRIVER
# --------------------------------------------
options = webdriver.ChromeOptions()
options.add_argument("--start-maximized")

driver = webdriver.Chrome(
    service=webdriver.chrome.service.Service(ChromeDriverManager().install()),
    options=options
)

wait = WebDriverWait(driver, 30)
data = []

# --------------------------------------------
# SCRAPING
# --------------------------------------------
for categorie, url in CATEGORIES_DECORATION.items():
    print(f"\n============================")
    print(f"Décoration : {categorie}")
    print(f"============================")

    driver.get(url)
    time.sleep(2)

    # CLIQUER SUR "Voir tous les produits" si ça existe
    try:
        voir_tous = driver.find_element(
            By.XPATH,
            "//button[contains(., 'Voir tous les produits')]"
        )
        driver.execute_script("arguments[0].scrollIntoView(true);", voir_tous)
        time.sleep(1)
        driver.execute_script("arguments[0].click();", voir_tous)
        print("→ Bouton 'Voir tous les produits' cliqué")
        time.sleep(2)
    except:
        print("→ Pas de bouton 'Voir tous les produits'")

    # ATTENTE ROBUSTE PRODUITS
    try:
        wait.until(
            EC.any_of(
                EC.presence_of_element_located((By.CSS_SELECTOR, "div[data-testid='product-card']")),
                EC.presence_of_element_located((By.CSS_SELECTOR, "div.sf-product-card"))
            )
        )
    except:
        print(" Aucun produit détecté, passage à la catégorie suivante")
        continue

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
            "categorie": categorie,
            "nom": nom,
            "description": description,
            "quantite": quantite,
            "prix": prix
        })

        print(f"""
[{categorie}]
Nom        : {nom}
Description: {description}
Quantité   : {quantite}
Prix       : {prix}
----------------------------------------
""")

    time.sleep(3)

# --------------------------------------------
# EXPORT EXCEL
# --------------------------------------------
df = pd.DataFrame(data)
df.to_excel("Decoration_collections.xlsx", index=False)

driver.quit()
print("\nScraping terminé  Decoration_collections.xlsx créé")
