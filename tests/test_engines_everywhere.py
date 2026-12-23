"""Every registered engine's templates can be stored, and made into AI functions.

No model is called: ``aix``'s one call to a model is replaced by a recorder.
"""

import inspect
import re

import pytest

import pyrompt.engines as engines
from pyrompt import TemplateCollection
from pyrompt.engines import TemplateEngine, register_engine
from pyrompt.stores import mk_template_store


class Angles(TemplateEngine):
    """``<<name>>`` templates, with one default."""

    name = "angles"
    extensions = [".custom", ".prompt.md"]

    def parse_template(self, template_str):
        names = re.findall(r"<<(\w+)>>", template_str)
        return {"placeholders": names, "defaults": {"value": "42"}, "metadata": {}}

    def render(self, template_str, **kwargs):
        return re.sub(r"<<(\w+)>>", lambda m: str(kwargs[m[1]]), template_str)

    def detect(self, content):
        return "<<" in content and ">>" in content


@pytest.fixture
def templates(tmp_path):
    return TemplateCollection("demo", base_path=str(tmp_path))


@pytest.fixture
def angles(monkeypatch):
    monkeypatch.setattr(engines, "_ENGINE_REGISTRY", dict(engines._ENGINE_REGISTRY))
    register_engine(Angles())


@pytest.fixture
def sent(monkeypatch):
    prompts = pytest.importorskip("aix.prompts")
    texts = []

    def chat(prompt, **kwargs):
        texts.append((prompt, kwargs))
        return '{"answer": 1}'

    monkeypatch.setattr(prompts, "chat", chat)
    return texts


# --- the store ------------------------------------------------------------------


def test_a_key_without_an_extension_is_a_template(templates):
    templates["greeting"] = "Hello {name}!"
    assert list(templates) == ["greeting"] and "greeting" in templates
    assert templates.render("greeting", name="Ada") == "Hello Ada!"
    del templates["greeting"]
    assert list(templates) == []


def test_an_engine_registered_after_the_store_is_made_can_be_used(templates, angles):
    templates["my_template.custom"] = "Hello <<name>>, value is <<value>>"
    templates["other.prompt.md"] = "<<name>>"
    assert sorted(templates) == ["my_template.custom", "other.prompt.md"]
    assert templates.render("my_template.custom", name="Ada", value=1) == "Hello Ada, value is 1"


def test_other_files_are_still_no_templates(templates, tmp_path):
    store = mk_template_store(str(tmp_path / "s"))
    for name in ("picture.png", ".DS_Store", "a.custom"):
        (tmp_path / "s" / name).write_text("x")
        with pytest.raises(KeyError):
            store[name]
    store["a.txt"] = "x"
    assert list(store) == ["a.txt"]


def test_given_extensions_are_the_only_ones(tmp_path):
    store = mk_template_store(str(tmp_path), [".j2"])
    store["a.j2"] = "x"
    with pytest.raises(KeyError):
        store["greeting"] = "x"


# --- AI functions ---------------------------------------------------------------


def test_a_jinja_template_is_rendered_before_it_is_sent(templates, sent):
    pytest.importorskip("jinja2")
    templates["t.jinja2"] = (
        "Hi {{ name|default('you') }}{% for x in xs %} {{ x }}{% endfor %} {literal}"
    )
    ask = templates.to_prompt_function("t.jinja2", model="m")
    assert ask(name="{Ada}", xs=[1, 2]) == '{"answer": 1}'
    ask()
    assert [text for text, _ in sent] == ["Hi {Ada} 1 2 {literal}", "Hi you {literal}"]
    assert sent[0][1]["model"] == "m"
    assert ask.param_names == ["name", "xs"]


def test_a_custom_engine_s_defaults_are_used(templates, angles, sent):
    templates["t.custom"] = "<<name>> <<value>>"
    ask = templates.to_prompt_function("t.custom")
    ask(name="Ada")
    ask(name="Ada", value=1)
    assert [text for text, _ in sent] == ["Ada 42", "Ada 1"]


def test_a_json_function_renders_too(templates, angles, sent):
    templates["t.custom"] = "<<name>>"
    assert templates.to_prompt_json_function("t.custom", {})(name="Ada") == {"answer": 1}
    assert sent[0][0].startswith("Ada\n")


def test_a_collection_of_functions_renders_each_with_its_engine(templates, angles, sent):
    templates["a.custom"] = "Custom <<name>>"
    templates["b.txt"] = "Format {name:you}"
    funcs = templates.create_prompt_functions(model="m")
    funcs["a.custom"](name="Ada")
    funcs["b.txt"](name="Ada")
    funcs["b.txt"]()
    assert [text for text, _ in sent] == ["Custom Ada", "Format Ada", "Format you"]
    assert {kwargs["model"] for _, kwargs in sent} == {"m"}
    assert set(funcs.keys()) == {"a.custom", "b.txt"}
    assert getattr(funcs, "a.custom") is funcs["a.custom"]


def test_unknown_keywords_follow_aix_s_setting(templates, angles, sent):
    templates["t.custom"] = "<<name>>"
    templates.to_prompt_function("t.custom")(name="Ada", nme="x")
    assert len(sent) == 1
    strict = templates.to_prompt_function("t.custom", extra_fields="raise")
    with pytest.raises(TypeError, match="nme"):
        strict(name="Ada", nme="x")
    assert len(sent) == 1


def test_a_template_may_have_the_name_of_a_method(templates, sent):
    for key in ("add", "greeting", "keys"):
        templates[key] = f"{key} {{name}}"
    funcs = templates.create_prompt_functions()
    funcs["add"](name="Ada")
    assert [text for text, _ in sent] == ["add Ada"]
    assert set(funcs.keys()) == {"add", "greeting", "keys"}
    assert funcs.greeting is funcs["greeting"]


def test_escaped_braces_do_not_make_a_format_template_something_else(templates):
    templates["t"] = 'Reply {{"name": "..."}} or {{name}} about {topic}'
    expected = 'Reply {"name": "..."} or {name} about owls'
    assert templates.render("t", topic="owls") == expected


def test_a_jinja_template_without_an_extension_is_recognised(templates):
    pytest.importorskip("jinja2")
    templates["t"] = "{% if name %}Hello {{ name }}{% endif %}"
    assert templates.render("t", name="Ada") == "Hello Ada"


def test_a_rendered_function_is_described_like_aix_s(templates, angles, sent):
    templates["t.custom"] = "<<name>> <<value>>"
    ask = templates.to_prompt_json_function("t.custom", {}, extra_fields="raise")
    assert ask.output_schema is dict and ask.extra_fields == "raise"
    assert str(inspect.signature(ask)) == "(*, name=None, value='42')"
    assert ask.template == "<<name>> <<value>>" and ask.param_names == ["name", "value"]
