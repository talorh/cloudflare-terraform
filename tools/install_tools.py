#!/usr/bin/env python3
"""Download the pinned Terraform and TFLint for a CI job, and check them before use.

  install_tools.py .bin

Every pipeline uses this, so they all run the same versions. To download from your own mirror instead of the internet,
set TERRAFORM_MIRROR and TFLINT_MIRROR to the folder that holds the zip files. The checksums below still apply.

To upgrade, change the version and its checksums together. The publishers list them at
https://releases.hashicorp.com/terraform/ and https://github.com/terraform-linters/tflint/releases.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import os
import platform
import sys
import time
import urllib.error
import urllib.request
import zipfile
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Tool:
    name: str
    version: str
    source: str
    file: str
    checksums: dict[str, str]


TOOLS = (
    Tool(
        "terraform",
        "1.17.3",
        "https://releases.hashicorp.com/terraform/{version}",
        "terraform_{version}_{system}.zip",
        {
            "linux_amd64": "c020da3e2b9e6ab1484119034bfe4233aa2b1669fc10e2455edded020ccd0510",
            "linux_arm64": "f776c79bfd8ab9c2ddef36a2a2c27b8b44f9cd0ab56f7e6ce1e39e5884a985db",
            "darwin_amd64": "f5dc415ff9368b0856f3c97c90191bf4715f9f9cfcbd6e9c9926515cd1f9f2c4",
            "darwin_arm64": "1ec818694f4905a016f34daf131ea6e8a058d1c8fb031eca3b63a19d1f22d184",
            "windows_amd64": "21755094fca331f6e29c07f8cb43fbf2827416ed35798eea32fcf6dade10b1b9",
        },
    ),
    Tool(
        "tflint",
        "0.66.0",
        "https://github.com/terraform-linters/tflint/releases/download/v{version}",
        "tflint_{system}.zip",
        {
            "linux_amd64": "22be11cadc25cd02401e94c0ccc91aa63467debb8485c2a755d98f4c0a9d1e2e",
            "linux_arm64": "1105a0a5ddee7cdac7957a3475571a946b839192ea1bc0c722c6c4686001067e",
            "darwin_amd64": "e2d98b60adb2602a252ee9efb036e237edf13c8fda91f4d513d3357e1a01a889",
            "darwin_arm64": "859b26af07ead7e65cee7eec9d050b2e2571dc28395b7a39191cae088cd67803",
            "windows_amd64": "e3acd1d89c735ce6e09108c9277f26076ebeb385c1f77a73c1cbf1826ed626a7",
        },
    ),
)


TRIES = 4


class InstallError(Exception):
    """A tool couldn't be downloaded, or it isn't the file we expect."""


def this_system() -> str:
    machine = platform.machine().lower()
    chip = {"x86_64": "amd64", "amd64": "amd64", "aarch64": "arm64", "arm64": "arm64"}.get(machine, machine)
    return f"{platform.system().lower()}_{chip}"


def download(url: str) -> bytes:
    """Fetch a file, and try again after a problem that may pass."""
    for attempt in range(TRIES):
        try:
            with urllib.request.urlopen(url, timeout=120) as response:  # noqa: S310 - install() checks the address
                return bytes(response.read())
        except OSError as err:
            refused = isinstance(err, urllib.error.HTTPError) and err.code < 500 and err.code != 429
            if refused or attempt == TRIES - 1:
                raise InstallError(f"couldn't download {url}: {err}") from err
        time.sleep(2**attempt)
    raise AssertionError("the last try returns or raises")


def install(tool: Tool, system: str, folder: Path) -> Path:
    if system not in tool.checksums:
        raise InstallError(f"there is no checksum here for {tool.name} on {system}")
    source = os.environ.get(f"{tool.name.upper()}_MIRROR") or tool.source.format(version=tool.version)
    url = f"{source.rstrip('/')}/{tool.file.format(version=tool.version, system=system)}"
    if not url.startswith("https://"):
        raise InstallError(f"{url} must start with https://")
    data = download(url)
    if hashlib.sha256(data).hexdigest() != tool.checksums[system]:
        raise InstallError(f"{url} isn't the file we expect, so it wasn't installed")
    name = f"{tool.name}.exe" if system.startswith("windows") else tool.name
    path = folder / name
    folder.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        path.write_bytes(archive.read(name))
    path.chmod(0o755)
    return path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Download the pinned Terraform and TFLint, and check them.")
    parser.add_argument("folder", type=Path, help="where to put them; add it to your PATH")
    args = parser.parse_args(argv)
    try:
        for tool in TOOLS:
            print(f"{tool.name} {tool.version}: {install(tool, this_system(), args.folder)}")
    except InstallError as err:
        print(f"Stopped: {err}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
