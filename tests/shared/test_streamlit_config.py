from fintech_lab.shared.brand import CONFIG_TOML, streamlit_config_toml


def test_committed_streamlit_config_matches_tokens():
    # Regenerate with `python -m fintech_lab.shared.brand` after changing the SA tokens.
    assert CONFIG_TOML.read_text(encoding="utf-8") == streamlit_config_toml()
