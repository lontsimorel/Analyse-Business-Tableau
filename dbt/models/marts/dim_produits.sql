WITH produits AS (

    SELECT
        product_id,
        nom_produit,
        categorie AS categorie_principale,
        NULL AS collection,
        NULL AS description,
        prix,
        quantite
    FROM {{ ref('stg_produits') }}

),

parfums AS (

    SELECT
        product_id,
        nom_produit,
        'Parfums' AS categorie_principale,
        collection,
        description,
        prix,
        quantite
    FROM {{ ref('stg_parfums') }}

),

bougie_maison AS (

    SELECT
        product_id,
        nom_produit,
        'Bougie & Maison' AS categorie_principale,
        collection,
        description,
        prix,
        quantite
    FROM {{ ref('stg_bougie_maison') }}

),

bain_corps AS (

    SELECT
        product_id,
        nom_produit,
        'Bain & Corps' AS categorie_principale,
        categorie_soin AS collection,
        description,
        prix,
        quantite
    FROM {{ ref('stg_bain_corps') }}

),

decoration AS (

    SELECT
        product_id,
        nom_produit,
        'Décoration' AS categorie_principale,
        categorie_decoration AS collection,
        description,
        prix,
        quantite
    FROM {{ ref('stg_decoration') }}

),

union_all AS (

    SELECT * FROM produits
    UNION ALL
    SELECT * FROM parfums
    UNION ALL
    SELECT * FROM bougie_maison
    UNION ALL
    SELECT * FROM bain_corps
    UNION ALL
    SELECT * FROM decoration

),

deduplicated AS (

    SELECT
        *,
        ROW_NUMBER() OVER (
            PARTITION BY product_id
            ORDER BY categorie_principale
        ) AS rn
    FROM union_all
)

SELECT
    product_id,
    nom_produit,
    categorie_principale,
    collection,
    description,
    prix,
    quantite
FROM deduplicated
WHERE rn = 1
