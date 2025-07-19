-- BASIC DATA FOR TESTING.

INSERT INTO PARTNER_FUND(FUND, PARTNER)
VALUES
	('Fund 1', 'Partner 1'),
	('Fund 1', 'Partner 2'),
	('Fund 2', 'Partner 1'),
	('Fund 2', 'Partner 2'),
	('Fund 3', 'Partner 1'),
	('Fund 3', 'Partner 2')
ON CONFLICT DO NOTHING
;

INSERT INTO FUND_COMPANY(FUND, COMPANY)
VALUES
	('Fund 1', 'AAPL'),
	('Fund 1', 'AMZN'),
	('Fund 1', 'MSFT'),
	('Fund 2', 'AAPL'),
	('Fund 2', 'AMZN'),
	('Fund 2', 'MSFT'),
	('Fund 3', 'AAPL'),
	('Fund 3', 'AMZN'),
	('Fund 3', 'MSFT')
ON CONFLICT DO NOTHING
;

INSERT INTO PARTNER_CONFIG (FUND, COMPANY, PARTNER, SHARE_RATIO)
VALUES
    ('Fund 1', 'AAPL', 'Partner 1', 40),
    ('Fund 1', 'AAPL', 'Partner 2', 60),

    ('Fund 1', 'AMZN', 'Partner 1', 20),
    ('Fund 1', 'AMZN', 'Partner 2', 30),

    ('Fund 1', 'MSFT', 'Partner 1', 15),
    ('Fund 1', 'MSFT', 'Partner 2', 85),

    ('Fund 2', 'AAPL', 'Partner 1', 30),
    ('Fund 2', 'AAPL', 'Partner 2', 70),

    ('Fund 2', 'AMZN', 'Partner 1', 20),
    ('Fund 2', 'AMZN', 'Partner 2', 80),

    ('Fund 2', 'MSFT', 'Partner 1', 50),
    ('Fund 2', 'MSFT', 'Partner 2', 50),

    ('Fund 3', 'AAPL', 'Partner 1', 25),
    ('Fund 3', 'AAPL', 'Partner 2', 75),

    ('Fund 3', 'AMZN', 'Partner 1', 8),
    ('Fund 3', 'AMZN', 'Partner 2', 92),

    ('Fund 3', 'MSFT', 'Partner 1', 45),
    ('Fund 3', 'MSFT', 'Partner 2', 65)

ON CONFLICT DO NOTHING
;
