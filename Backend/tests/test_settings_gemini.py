from app.config.settings import Settings


def test_settings_gemini_valores_por_defecto(monkeypatch):
    """Verifica que los valores por defecto de Gemini existen en Settings."""
    for var in ("GEMINI_API_KEY", "GEMINI_MODEL", "GEMINI_TIMEOUT"):
        monkeypatch.delenv(var, raising=False)

    cfg = Settings(_env_file=None)

    assert cfg.GEMINI_API_KEY == ""
    assert cfg.GEMINI_MODEL == "gemini-3.8-flash"
    assert cfg.GEMINI_TIMEOUT == 30


def test_settings_gemini_sobrescritura_por_entorno(monkeypatch):
    """Verifica que las variables de entorno sobrescriben los valores por defecto."""
    monkeypatch.setenv("GEMINI_API_KEY", "test-key-ejemplo")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-2.5-pro")
    monkeypatch.setenv("GEMINI_TIMEOUT", "45")

    cfg = Settings(_env_file=None)

    assert cfg.GEMINI_API_KEY == "test-key-ejemplo"
    assert cfg.GEMINI_MODEL == "gemini-2.5-pro"
    assert cfg.GEMINI_TIMEOUT == 45
