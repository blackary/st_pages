import pytest
from streamlit.testing.v1 import AppTest


def test_import():
    from st_pages import (  # noqa: F401
        Page,
        Section,
        add_page_title,
        get_nav_from_toml,
    )


def test_page():
    from st_pages import Page

    page = Page("tests/test_streamlit_pages.py")
    assert page.name == "test_streamlit_pages"
    assert page.icon is None


def test_page_icon():
    from st_pages import Page

    page = Page("tests/test_streamlit_pages.py", icon=":dog:")
    assert page.icon == "🐶"


def test_material_icon():
    from st_pages import Page

    page = Page("tests/test_streamlit_pages.py", icon=":material/refresh:")
    assert page.icon == ":material/refresh:"


@pytest.mark.parametrize("section", [False, True], ids=["flat", "sectioned"])
@pytest.mark.parametrize(
    ("default_setting", "expected_title"),
    [
        ("", "First page"),
        ("default = false\n", "First page"),
        ("default = true\n", "Second page"),
    ],
    ids=["omitted", "false", "true"],
)
def test_default_page_from_toml(tmp_path, section, default_setting, expected_title):
    (tmp_path / "first.py").write_text('import streamlit as st\nst.title("First page")')
    (tmp_path / "second.py").write_text(
        'import streamlit as st\nst.title("Second page")'
    )
    config = tmp_path / "pages.toml"
    config.write_text(
        '[[pages]]\npath = "first.py"\nname = "First page"\n'
        + ('[[pages]]\nname = "Group"\nis_section = true\n' if section else "")
        + '[[pages]]\npath = "second.py"\nname = "Second page"\n'
        + default_setting
    )
    app = tmp_path / "app.py"
    app.write_text(
        "import streamlit as st\n"
        "from st_pages import get_nav_from_toml\n"
        f"st.title(st.navigation(get_nav_from_toml({str(config)!r})).title)\n"
    )

    result = AppTest.from_file(str(app)).run()

    assert not result.exception
    assert result.title[0].value == expected_title


def test_multiple_default_pages_from_toml(tmp_path):
    (tmp_path / "first.py").touch()
    (tmp_path / "second.py").touch()
    config = tmp_path / "pages.toml"
    config.write_text(
        '[[pages]]\npath = "first.py"\ndefault = true\n'
        '[[pages]]\npath = "second.py"\ndefault = true\n'
    )
    app = tmp_path / "app.py"
    app.write_text(
        "import streamlit as st\n"
        "from st_pages import get_nav_from_toml\n"
        f"st.navigation(get_nav_from_toml({str(config)!r}))\n"
    )

    result = AppTest.from_file(str(app)).run()

    assert len(result.exception) == 1
    assert "At most one Page can be set to default" in result.exception[0].message
