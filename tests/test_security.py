import os
import runpy
import subprocess
from pathlib import Path

import pytest
from flask import Flask

from app import create_app


def test_search_treats_sql_as_text(client):
    client.post("/tasks", json={"title": "Tâche privée"})
    resp = client.get("/tasks/search", query_string={"q": "' OR 1=1 --"})
    assert resp.status_code == 200
    assert resp.get_json() == []


def test_import_rejects_unsafe_yaml(client, tmp_path):
    marker = tmp_path / "commande-executee"
    payload = f'!!python/object/apply:os.system ["touch {marker}"]'
    resp = client.post("/tasks/import", data=payload)
    assert resp.status_code == 400
    assert not marker.exists()


@pytest.mark.parametrize("setting, expected", [("host", "127.0.0.1"), ("debug", False)])
def test_development_server_is_local_and_without_debug(monkeypatch, tmp_path, setting, expected):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})
    monkeypatch.setattr("app.create_app", lambda: app)
    options = {}

    def fake_run(self, *args, **kwargs):
        options.update(kwargs)

    monkeypatch.setattr(Flask, "run", fake_run)
    runpy.run_module("wsgi", run_name="__main__")
    assert options[setting] == expected


@pytest.mark.parametrize("cosign_status", [0, 1])
def test_signature_check_propagates_cosign_result(tmp_path, cosign_status):
    fake_cosign = tmp_path / "cosign"
    fake_cosign.write_text(
        '#!/bin/sh\nprintf "%s\\n" "$@" > "$COSIGN_TEST_ARGS"\n'
        'exit "$COSIGN_TEST_STATUS"\n'
    )
    fake_cosign.chmod(0o755)
    args_file = tmp_path / "args.txt"
    image = "ghcr.io/exemple/vincytasks@sha256:" + "a" * 64
    env = os.environ | {
        "PATH": f"{tmp_path}:{os.environ['PATH']}",
        "GITHUB_SERVER_URL": "https://github.com",
        "GITHUB_REPOSITORY": "exemple/vincytasks",
        "COSIGN_TEST_ARGS": str(args_file),
        "COSIGN_TEST_STATUS": str(cosign_status),
    }
    script = Path(__file__).resolve().parents[1] / "scripts" / "verify-signature.sh"
    result = subprocess.run(
        ["bash", str(script), image, "refs/tags/v1.2.3"],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == cosign_status
    assert args_file.read_text().splitlines() == [
        "verify",
        "--certificate-identity",
        "https://github.com/exemple/vincytasks/.github/workflows/cd.yml@refs/tags/v1.2.3",
        "--certificate-oidc-issuer",
        "https://token.actions.githubusercontent.com",
        image,
    ]
