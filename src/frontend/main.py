from typing import Sequence, Mapping
from dataclasses import dataclass
from jinja2 import Environment, FileSystemLoader, select_autoescape


def default_environment_factory():
    return Environment(
        loader=FileSystemLoader("templates"),
        autoescape=select_autoescape(),
    )


@dataclass(frozen=True)
class PagesRender:
    """
    Class that encapsulates all pages
    """

    env: Environment

    def index(
        self,
        pooling_frequency: str,
        partners: Sequence[str],
        funds: Sequence[str],
        companies: Sequence[str],
        stocks_table: Mapping[tuple[str, str], float],
    ) -> str:
        "Render index page"
        template = self.env.get_template("pages/index.tmpl")
        return template.render(
            {
                "title": "Stock manager",
                "pooling_frequency": pooling_frequency,
                "partners": partners,
                "funds": funds,
                "companies": companies,
                "stocks_table": stocks_table,
            }
        )


@dataclass(frozen=True)
class ComponentsRender:
    """
    Class that encapsulates all sub-page components
    """

    env: Environment

    def pooling_form(
        self,
        pooling_frequency: str,
        partners: Sequence[str],
        funds: Sequence[str],
        companies: Sequence[str],
        stocks_table: Mapping[tuple[str, str], float],
    ) -> str:
        """
        Generate table. Includes pooling request.
        """
        template = self.env.get_template("components/table_pooling.tmpl")
        env = {
            "partners": partners,
            "funds": funds,
            "companies": companies,
            "stocks_table": stocks_table,
            "pooling_frequency": pooling_frequency,
        }
        return template.render(env)

    def editing_form(
        self,
        partners: Sequence[str],
        funds: Sequence[str],
        companies: Sequence[str],
        stocks_table: Mapping[tuple[str, str], float],
        if_match: str | None = None,
    ) -> str:
        template = self.env.get_template("components/table_edit.tmpl")
        env = {
            "partners": partners,
            "funds": funds,
            "companies": companies,
            "stocks_table": stocks_table,
        }
        if if_match is not None:
            env["if_match"] = if_match

        return template.render(env)


def pages_factory() -> PagesRender:
    env = default_environment_factory()
    return PagesRender(env=env)


def components_factory() -> ComponentsRender:
    env = default_environment_factory()
    return ComponentsRender(env=env)
