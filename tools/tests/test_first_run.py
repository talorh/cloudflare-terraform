from __future__ import annotations

from pathlib import Path
from typing import Any

import first_run
import pytest


def test_a_run_that_was_cut_off_carries_on(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    folder = tmp_path / "accounts/main/state"
    folder.mkdir(parents=True)
    (folder / "backend.tf").write_text('terraform {\n  backend "s3" {\n    key = "main/state"\n  }\n}\n')
    (folder / "terraform.tfvars").write_text("")
    monkeypatch.setattr(first_run.stack, "ROOT", tmp_path)
    for name in ("CLOUDFLARE_API_TOKEN", "AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY"):
        monkeypatch.setenv(name, "x")
    started_from: list[str] = []
    cut_off = [True]

    def run(*words: str, **_: Any) -> tuple[int, str]:
        if "-reconfigure" in words:
            started_from.append("here" if (folder / "backend_override.tf").exists() else "the bucket")
            (folder / "terraform.tfstate").write_text("{}")
        if "-migrate-state" in words and cut_off.pop():
            raise SystemExit("the power went")
        return 0, 'bucket = "b"\n'

    monkeypatch.setattr(first_run, "run", run)
    with pytest.raises(SystemExit):
        first_run.main(["accounts/main"])
    assert (folder / "terraform.tfstate").exists()

    # The state is still on this machine, so the next run must not say that everything is set up.
    cut_off.append(False)
    assert first_run.main(["accounts/main"]) == 0
    assert started_from == ["here", "here"]
    assert "Done." in capsys.readouterr().out
    assert sorted(p.name for p in folder.iterdir()) == ["backend.tf", "terraform.tfvars"]
    assert first_run.main(["accounts/main"]) == 0
    assert "already set up" in capsys.readouterr().out
