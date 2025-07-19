-- name: LatestDocument :many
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
    AND MOMENT=$1
    AND FUND=COALESCE($2, FUND)
    AND PARTNER=COALESCE($3, PARTNER)
ORDER BY
    CASE STATUS
        WHEN 'Updated' THEN 10
        WHEN 'Sent' THEN 20
        ELSE 30
    END
;

-- name: UpdateShares :execresult
INSERT INTO SHARES_DOCUMENTS
    (MOMENT, FUND, PARTNER, PAYLOAD)
VALUES
    ($1, $2, $3, $4)
ON CONFLICT DO UPDATE
SET
    PAYLOAD=$4
WHERE 1=1
    AND MOMENT=$1
    AND FUND=$2
    AND PARTNER=$3
;
