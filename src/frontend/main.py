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

    def render_env(self, **kwargs) -> dict:
        env = {
            "title": "Default Title",
            **kwargs,
        }
        return env

    def index(self) -> str:
        template = self.env.get_template("pages/index.tmpl")
        return template.render(
            **self.render_env(title="Index title"),
        )


@dataclass(frozen=True)
class ComponentsRender:
    """
    Class that encapsulates all sub-page components
    """

    env: Environment

    "Useful to test components when called from outside a HTMX context"
    include_base_layout: bool = False

    ...


def pages_factory() -> PagesRender:
    env = default_environment_factory()
    return PagesRender(env=env)


def components_factory(include_layout: bool) -> ComponentsRender:
    env = default_environment_factory()
    return ComponentsRender(env=env, include_base_layout=include_layout)
