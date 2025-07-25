def mock_table_data() -> dict:
    "Table environment for visual mocking"

    companies = ["AAPL", "AMZN", "MSFT"]
    partners = ["Partner 1", "Partner 2"]
    funds = ["Fund 1", "Fund 2", "Fund 3"]

    partner_stocks_table = {
        (fund, company, partner): 20
        for company in companies
        for partner in partners
        for fund in funds
    }

    total_stocks_table = {
        (fund, company, "Total"): sum(
            partner_stocks_table[(fund, company, partner)] for partner in partners
        )
        for company in companies
        for fund in funds
    }

    stocks_table = {
        **total_stocks_table,
        **partner_stocks_table,
    }

    return {
        "partners": partners,
        "funds": funds,
        "companies": companies,
        "stocks_table": stocks_table,
    }
