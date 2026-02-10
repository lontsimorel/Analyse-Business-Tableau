WITH source AS (

    SELECT
        C1 AS collection,
        C2 AS nom,
        C3 AS description,
        C4 AS quantite,
        C5 AS prix
    FROM {{ source('raw', 'bougies_maison') }}
    WHERE C2 != 'nom'

),

cleaned AS (

    SELECT
        LOWER(TRIM(nom)) AS product_id,
        TRIM(nom) AS nom_produit,
        TRIM(collection) AS collection,
        TRIM(description) AS description,

        CAST(
            REGEXP_REPLACE(
                REGEXP_REPLACE(
                    REGEXP_REPLACE(prix, '€', ''),
                    '[\u202F\u00A0 ]', ''
                ),
                ',', '.'
            ) AS FLOAT
        ) AS prix,

        TRIM(quantite) AS quantite

    FROM source
)

SELECT *
FROM cleaned
