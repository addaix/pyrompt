"""Skip the source doctests of an optional engine when its dependency is not installed.

CI installs only the package's own dependencies, so a doctest that needs ``jinja2`` or
``pystache`` is skipped there and still runs wherever they are installed.
"""

import importlib.util

import pytest

#: module name -> the optional dependency its doctests need
OPTIONAL_DEPS = {
    "pyrompt.engines.jinja2_engine": "jinja2",
    "pyrompt.engines.mustache_engine": "pystache",
}


def pytest_collection_modifyitems(config, items):
    for item in items:
        dep = next(
            (
                d
                for mod, d in OPTIONAL_DEPS.items()
                if item.nodeid.split("::")[-1].startswith(mod)
            ),
            None,
        )
        if dep and importlib.util.find_spec(dep) is None:
            item.add_marker(pytest.mark.skip(reason=f"{dep} is not installed"))
