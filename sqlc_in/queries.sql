
-- ===============
-- UTILITY METHODS
-- ===============

-- name: Ping :one
SELECT 1;

-- name: TruncateDocuments :exec
TRUNCATE TABLE SHARES_DOCUMENTS;

-- name: InsertPartnerFund :exec
INSERT INTO PARTNER_FUND (PARTNER, FUND)
VALUES
    ($1, $2)
ON CONFLICT DO NOTHING
;

-- name: InsertFundCompany :execresult
INSERT INTO FUND_COMPANY (FUND, COMPANY)
VALUES
    ($1, $2)
ON CONFLICT DO NOTHING
;

-- name: InsertPartnerConfig :execresult
INSERT INTO PARTNER_CONFIG(
    VALID_FROM,
    COMPANY,
    FUND,
    PARTNER,
    SHARE_RATIO
)
VALUES
(
    sqlc.arg('valid_from'),
    sqlc.arg('company'),
    sqlc.arg('fund'),
    sqlc.arg('partner'),
    sqlc.arg('share_ratio')
)
ON CONFLICT (VALID_FROM, COMPANY, FUND, PARTNER) DO
UPDATE SET
    SHARE_RATIO=sqlc.arg('share_ratio')
WHERE 1=1
    AND PARTNER_CONFIG.VALID_FROM=sqlc.arg('valid_from')
    AND PARTNER_CONFIG.COMPANY=sqlc.arg('company')
    AND PARTNER_CONFIG.FUND=sqlc.arg('fund')
    AND PARTNER_CONFIG.PARTNER=sqlc.arg('partner')
;

-- ==========================
-- BUSINESS OPERATION QUERIES
-- ==========================


-- name: FetchCubeConfig :many
-- Fetch most recent cube-config status
SELECT DISTINCT
    FIRST_VALUE(COMPANY) OVER W AS COMPANY,
    FIRST_VALUE(FUND) OVER W AS FUND,
    FIRST_VALUE(PARTNER) OVER W AS PARTNER,
    FIRST_VALUE(SHARE_RATIO) OVER W AS SHARE_RATIO
FROM PARTNER_CONFIG
WHERE 1=1
    AND VALID_FROM <= COALESCE(sqlc.narg('now'), NOW())
    AND FUND=COALESCE(sqlc.narg('fund'), FUND)
    AND PARTNER=COALESCE(sqlc.narg('partner'), PARTNER)
WINDOW W AS (
    PARTITION BY (
        COMPANY,
        FUND,
        PARTNER
    )
    ORDER BY VALID_FROM DESC
)
;

-- name: FetchCubeDocuments :many
-- Fetch documents as in an olap cube
SELECT
    PAYLOAD
FROM SHARES_DOCUMENTS
WHERE 1=1
    AND MOMENT=sqlc.arg('moment')
    AND FUND=COALESCE(sqlc.narg('fund'), FUND)
    AND PARTNER=COALESCE(sqlc.narg('partner'), PARTNER)
    AND STATUS=COALESCE(sqlc.narg('status'), STATUS)
ORDER BY
    CASE STATUS
        WHEN 'Updated' THEN 10
        WHEN 'Sent' THEN 20
        ELSE 30
    END,
    FUND,
    PARTNER,
    STATUS
;

-- name: LatestDocument :many
-- Fetch latest document given a moment.
-- Takes only the most relevant state of each state.
SELECT DISTINCT
    FIRST_VALUE(PAYLOAD) OVER (
        PARTITION BY PARTNER, FUND
        ORDER BY
            CASE STATUS
                WHEN 'Updated' THEN 10
                WHEN 'Sent' THEN 20
                ELSE 30
            END
    )
FROM SHARES_DOCUMENTS
WHERE 1=1
    AND MOMENT=sqlc.arg('moment')
    AND FUND=COALESCE(sqlc.narg('fund'), FUND)
    AND PARTNER=COALESCE(sqlc.narg('partner'), PARTNER)
;

-- name: UpdateShares :one
-- Update or insert document after a new value
INSERT INTO SHARES_DOCUMENTS
    (MOMENT, FUND, PARTNER, STATUS, PAYLOAD)
SELECT
    SRC.MOMENT,
    FUND,
    PARTNER,
    'Updated' as STATUS,
    sqlc.arg('document') AS DOCUMENT
FROM (
    SELECT
        MOMENT,
        FUND,
        PARTNER,
        STATUS
    FROM SHARES_DOCUMENTS _SD
    WHERE 1=1
        AND _SD.MOMENT= sqlc.arg('moment')
        AND _SD.FUND=sqlc.arg('fund')
        AND _SD.PARTNER=sqlc.arg('partner')
        -- REFUSE TO UPDATE IF STATUS NOT IN BLANK/UPDATE.
        -- WILL TRIGGER CONFLICT IF ON UPDATE
        AND STATUS = 'Update'
    UNION ALL
    SELECT
        sqlc.arg('moment') AS MOMENT,
        sqlc.arg('fund') AS FUND,
        sqlc.arg('partner') AS PARTNER,
        'Blank' AS STATUS
) AS SRC
ON CONFLICT (MOMENT, FUND, PARTNER, STATUS) DO
UPDATE SET
    PAYLOAD=sqlc.arg('document')
WHERE 1=1
    AND SHARES_DOCUMENTS.MOMENT=sqlc.arg('moment')
    AND SHARES_DOCUMENTS.FUND=sqlc.arg('fund')
    AND SHARES_DOCUMENTS.PARTNER=sqlc.arg('partner')
RETURNING
    ID_
;
