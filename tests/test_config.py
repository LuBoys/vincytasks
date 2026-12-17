import runpy
from pathlib import Path

CONFIG_PATH = Path(__file__).resolve().parents[1] / "app" / "config.py"
NOMS_SECRETS = ("SECRET_KEY", "STORAGE_ACCESS_KEY_ID", "STORAGE_SECRET_ACCESS_KEY")


def test_secrets_vides_si_absents(monkeypatch):
    for nom in NOMS_SECRETS:
        monkeypatch.delenv(nom, raising=False)

    config = runpy.run_path(str(CONFIG_PATH))["Config"]

    assert all(getattr(config, nom) == "" for nom in NOMS_SECRETS)


def test_secrets_lus_dans_environnement(monkeypatch):
    valeurs = ("cle-test", "id-test", "valeur-test")
    for nom, valeur in zip(NOMS_SECRETS, valeurs):
        monkeypatch.setenv(nom, valeur)

    config = runpy.run_path(str(CONFIG_PATH))["Config"]

    assert tuple(getattr(config, nom) for nom in NOMS_SECRETS) == valeurs
