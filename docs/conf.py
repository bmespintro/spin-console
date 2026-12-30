# Sphinx settings, see https://www.sphinx-doc.org/en/master/usage/configuration.html
import json
import os
from importlib import metadata
from pathlib import Path

from sphinx.application import Sphinx

from spin_console import debug, server

# scripts/build_docs.py builds all versions of the website and sets these two. The defaults are
# for building a single version by hand.
docs_version = os.environ.get("DOCS_VERSION", "dev")
docs_url = os.environ.get("DOCS_URL", "https://bmespintro.github.io/spin-console")

project = "spin-console"
author = "Bence Göblyös"
copyright = f"2026, {author}"
version = release = metadata.version("spin-console")

extensions = [
    "myst_parser",  # pages in Markdown
    "sphinx.ext.autodoc",  # documentation from the docstrings
    "sphinx.ext.autosummary",  # generates a page for each module
    "sphinx.ext.napoleon",  # understands NumPy-style docstrings
    "sphinx.ext.viewcode",  # links to the source code
]
templates_path = ["_templates"]
myst_heading_anchors = 3  # headings can be linked as page.md#heading, as on GitHub

# ---------------- Python driver ----------------
autoclass_content = "both"  # the class docstring and the one of __init__
autodoc_member_order = "bysource"
autodoc_preserve_defaults = True  # show default values as they are written in the code
add_module_names = False
napoleon_use_rtype = False  # name and type of a return value on the same line

# ---------------- appearance ----------------
html_theme = "pydata_sphinx_theme"
html_title = project
html_sidebars = {"api": []}  # a single page needs no navigation
html_theme_options = {
    "github_url": "https://github.com/bmespintro/spin-console",
    "navbar_start": ["navbar-logo", "version-switcher"],
    "switcher": {
        "json_url": f"{docs_url}/switcher.json",
        "version_match": docs_version,
    },
    "check_switcher": False,  # the file only exists on the finished website
    "show_version_warning_banner": True,
    "show_toc_level": 2,  # list the methods of a class at the side of the page
}


# ---------------- API schema ----------------
def write_api_schema(app: Sphinx, exception: Exception | None) -> None:
    """Write the OpenAPI schema of the server, which docs/api.md displays."""
    if exception is None and app.builder.format == "html":
        # The server only adds these endpoints if it is started with --debug
        server.app.include_router(debug.router)
        schema = json.dumps(server.app.openapi(), indent=2, ensure_ascii=False)
        Path(app.outdir, "openapi.json").write_text(schema, encoding="utf-8")


def setup(app: Sphinx) -> None:
    app.connect("build-finished", write_api_schema)
