"""Configuration for building the documentation."""

import importlib.metadata

project = "SuomiAppi"
author = "Balázs Paszkál Halmos"
copyright = f"2026, {author}"
release = importlib.metadata.version("suomiappi")

extensions = [
    "myst_parser",
    "numpydoc",
    "sphinx.ext.autodoc",
    "sphinx.ext.autosummary",
    "sphinx.ext.viewcode",
]

autosummary_generate = True
autodoc_typehints = "description"
add_module_names = False
numpydoc_class_members_toctree = False
numpydoc_show_class_members = False

html_theme = "pydata_sphinx_theme"
html_theme_options = {"github_url": "https://github.com/halmosb/SuomiAppi"}
exclude_patterns = ["_build"]
