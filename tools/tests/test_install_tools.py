from __future__ import annotations

import hashlib
import io
import re
import zipfile
from email.message import Message
from pathlib import Path
from urllib.error import HTTPError

import install_tools
import pytest
from install_tools import TOOLS, InstallError, Tool, install


def archive(name: str) -> bytes:
    data = io.BytesIO()
    with zipfile.ZipFile(data, "w") as file:
        file.writestr(name, "program")
    return data.getvalue()


def test_installs_only_the_file_it_expects(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    good = archive("thing")
    asked = []

    def download(url: str, timeout: int) -> io.BytesIO:
        asked.append(url)
        return io.BytesIO(good)

    monkeypatch.setattr(install_tools.urllib.request, "urlopen", download)
    checksum = hashlib.sha256(good).hexdigest()
    tool = Tool("thing", "1.0", "https://example.com/{version}", "thing_{system}.zip", {"linux_amd64": checksum})
    assert install(tool, "linux_amd64", tmp_path).read_text() == "program"

    monkeypatch.setenv("THING_MIRROR", "https://mirror.example.com/files/")
    install(tool, "linux_amd64", tmp_path)
    assert asked == [
        "https://example.com/1.0/thing_linux_amd64.zip",
        "https://mirror.example.com/files/thing_linux_amd64.zip",
    ]

    good += b"tampered"
    with pytest.raises(InstallError, match="isn't the file we expect"):
        install(tool, "linux_amd64", tmp_path / "other")
    assert not (tmp_path / "other").exists()


def test_refuses_an_unknown_system_or_a_plain_http_mirror(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    with pytest.raises(InstallError, match="no checksum"):
        install(TOOLS[0], "plan9_mips", tmp_path)
    monkeypatch.setenv("TERRAFORM_MIRROR", "http://mirror.example.com")
    with pytest.raises(InstallError, match="https"):
        install(TOOLS[0], "linux_amd64", tmp_path)


def test_every_tool_is_pinned_for_every_system() -> None:
    for tool in TOOLS:
        assert set(tool.checksums) == {
            "linux_amd64", "linux_arm64", "darwin_amd64", "darwin_arm64", "windows_amd64"
        }  # fmt: skip
        assert all(re.fullmatch("[0-9a-f]{64}", value) for value in tool.checksums.values())


def test_tries_a_download_again_unless_the_file_is_missing(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    good = archive("thing")
    tool = Tool("thing", "1", "https://example.com", "x.zip", {"linux_amd64": hashlib.sha256(good).hexdigest()})
    monkeypatch.setattr(install_tools.time, "sleep", lambda _: None)

    def replies(*answers: Exception | bytes) -> list[Exception | bytes]:
        left = list(answers)

        def download(url: str, timeout: int) -> io.BytesIO:
            answer = left.pop(0)
            if isinstance(answer, Exception):
                raise answer
            return io.BytesIO(answer)

        monkeypatch.setattr(install_tools.urllib.request, "urlopen", download)
        return left

    busy, missing = (HTTPError("https://example.com", code, "no", Message(), None) for code in (503, 404))
    assert not replies(ConnectionResetError("reset"), busy, good) or install(tool, "linux_amd64", tmp_path)
    assert (tmp_path / "thing").exists()
    left = replies(missing, good)
    with pytest.raises(InstallError, match="404"):
        install(tool, "linux_amd64", tmp_path)
    assert len(left) == 1
    left = replies(*[ConnectionResetError("reset")] * 9)
    with pytest.raises(InstallError, match="reset"):
        install(tool, "linux_amd64", tmp_path)
    assert len(left) == 5
