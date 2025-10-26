from src.domain.shares_document import SharesDocument
from typing import Sequence
from dataclasses import dataclass
from jinja2 import Environment, FileSystemLoader, select_autoescape


def default_environment_factory():
    return Environment(
        loader=FileSystemLoader("templates"),
        autoescape=select_autoescape(),
    )


def present_document_shares_table(documents: Sequence[SharesDocument]) -> dict:
    "DRY method to convert documents to presentable elements"
    partners = {
        doc.header.partner for doc in documents if doc.header.partner != "Total"
    }
    funds = {doc.header.fund for doc in documents}
    companies = {
        share.company for doc in documents for share in doc.content.company_shares
    }
    stocks_table = {
        (doc.header.fund, share.company, doc.header.partner): share.shares
        for doc in documents
        for share in doc.content.company_shares
    }

    return {
        "partners": sorted(partners),
        "funds": sorted(funds),
        "companies": sorted(companies),
        "stocks_table": stocks_table,
    }


@dataclass(frozen=True)
class PagesRender:
    """
    Class that encapsulates all pages
    """

    env: Environment

    def index(
        self,
        pooling_frequency: str,
        documents: Sequence[SharesDocument],
    ) -> str:
        "Render index page"
        template = self.env.get_template("pages/index.tmpl")
        env = {
            "title": "Stock manager",
            "pooling_frequency": pooling_frequency,
            **present_document_shares_table(documents),
        }
        return template.render(env)


@dataclass(frozen=True)
class ComponentsRender:
    """
    Class that encapsulates all sub-page components
    """

    env: Environment

    def pooling_form(
        self,
        pooling_frequency: str,
        documents: Sequence[SharesDocument],
    ) -> str:
        """
        Generate table. Includes pooling request.
        """
        template = self.env.get_template("components/table_pooling.tmpl")
        env = {
            **present_document_shares_table(documents),
            "pooling_frequency": pooling_frequency,
        }
        return template.render(env)

    def editing_form(
        self,
        documents: Sequence[SharesDocument],
        if_match: str | None = None,
    ) -> str:
        template = self.env.get_template("components/table_edit.tmpl")

        env = present_document_shares_table(documents)
        if if_match is not None:
            env["if_match"] = if_match
        return template.render(env)


def pages_factory() -> PagesRender:
    env = default_environment_factory()
    return PagesRender(env=env)


def components_factory() -> ComponentsRender:
    env = default_environment_factory()
    return ComponentsRender(env=env)
