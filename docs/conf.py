# -- Project information -----------------------------------------------------

project = "fictional-parakeet-ansible"
copyright = "2026, fictional-parakeet-ansible"
author = "Jak-o-Shadows"

# -- General configuration ---------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#general-configuration

extensions = [
    "sphinx.ext.todo",
    "sphinx.ext.graphviz",
]

todo_include_todos = True

language = "en"

# -- Options for HTML output -------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#options-for-html-output

html_theme = "alabaster"

html_static_path = ["_static"]