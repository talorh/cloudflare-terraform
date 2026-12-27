from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from typing import Any

import pytest
from fakes import ACCOUNT, Cloudflare, serve

import discover
from discover import ApiError, CfClient, Discovery, Page, Scope, fetch_all, is_wanted, plan_changes, reason_kind

CATALOGUE = discover.load_catalogue()
SCOPE = Scope("accounts", ACCOUNT, "the account")


class Answers:
    """A client with ready answers. Each path has a list of pages, or an error."""

    def __init__(self, pages: dict[str, Any]) -> None:
        self.pages, self.asked = pages, []  # type: ignore[var-annotated]

    def get(self, path: str, params: dict[str, str]) -> Page:
        self.asked.append((path, dict(params)))
        answer = self.pages.get(path, ApiError("HTTP 404: not found"))
        if callable(answer):
            answer = answer(params)
        if isinstance(answer, Exception):
            raise answer
        return answer if isinstance(answer, Page) else Page(answer, {})


def find(types: dict[str, Any], pages: dict[str, Any]) -> discover.Report:
    return Discovery(Answers(pages), types).run(SCOPE, set(), set())


def test_reads_every_page_by_number() -> None:
    client = Answers({"/x": lambda p: Page([int(p.get("page", 1))], {"page": int(p.get("page", 1)), "total_pages": 3})})
    assert fetch_all(client, "/x") == [1, 2, 3]


def test_reads_every_page_when_cloudflare_gives_only_a_total() -> None:
    def page(params: dict[str, str]) -> Page:
        number = int(params.get("page", 1))
        return Page([number] * (2 if number < 3 else 1), {"page": number, "per_page": 2, "total_count": 5})

    client = Answers({"/x": page})
    assert fetch_all(client, "/x") == [1, 1, 2, 2, 3]
    assert len(client.asked) == 3
    assert fetch_all(Answers({"/x": Page([], {"page": 1, "per_page": 0, "total_count": 0})}), "/x") == []


def test_says_so_when_a_list_never_gets_to_the_next_page() -> None:
    client = Answers({"/x": Page([1], {"page": 1, "per_page": 1, "total_count": 3})})
    with pytest.raises(ApiError, match="asked for page 2 and got page 1"):
        fetch_all(client, "/x")


def test_reads_every_page_by_cursor_and_stops() -> None:
    after = {None: "b", "b": "c", "c": None}
    client = Answers({"/x": lambda p: Page([p.get("cursor")], {"cursor": after[p.get("cursor")], "total_pages": 9})})
    assert fetch_all(client, "/x") == [None, "b", "c"]


def test_refuses_to_read_forever() -> None:
    client = Answers({"/x": lambda _: Page([1], {"cursor": "same"})})
    with pytest.raises(ApiError, match="stopped after"):
        fetch_all(client, "/x")


def test_reads_a_list_that_comes_as_an_object() -> None:
    client = Answers({"/x": {"things": {"a": {"n": 1}, "b": True}}})
    assert fetch_all(client, "/x", "things") == [{"id": "a", "n": 1}, {"id": "b"}]


def test_leaves_out_what_cloudflare_owns() -> None:
    assert not is_wanted({"read_only": True}, {}, {})
    assert not is_wanted({"meta": {"read_only": True}}, {}, {})
    assert is_wanted({"kind": "zone"}, {"keep": {"kind": ["zone"]}}, {})
    assert not is_wanted({"kind": "managed"}, {"keep": {"kind": ["zone"]}}, {})
    assert not is_wanted({"by": "cloudflare"}, {"skip": {"by": "cloudflare"}}, {})
    assert not is_wanted({"rules": []}, {"skip": {"rules": []}}, {})
    assert not is_wanted({"tag": "x"}, {"skip": {"tag": "*"}}, {})


def test_names_are_valid_and_never_repeat() -> None:
    types = {"queue": {"path": "/accounts/{account_id}/q", "import": "{account_id}/{id}"}}
    report = find(
        types, {f"/accounts/{ACCOUNT}/q": [{"id": str(i), "name": n} for i, n in enumerate(("A b", "a-b", "9", "é"))]}
    )
    assert [f.name for f in report.found] == ["a_b", "a_b_2", "r_9", "unnamed"]
    assert report.found[0].import_id == f"{ACCOUNT}/0"


def test_a_missing_id_is_reported_and_not_guessed() -> None:
    types = {"queue": {"path": "/accounts/{account_id}/q", "import": "{account_id}/{id}"}}
    report = find(types, {f"/accounts/{ACCOUNT}/q": [{"name": "no id"}]})
    assert not report.found
    assert "import needs" in report.problems["queue"]


def test_finds_buckets_in_every_jurisdiction() -> None:
    types = {name: CATALOGUE["types"][name] for name in ("r2_bucket", "r2_custom_domain")}

    def buckets(params: dict[str, str]) -> Any:
        where = params["cf-r2-jurisdiction"]
        return (
            ApiError("Access Denied")
            if where == "fedramp"
            else {"buckets": [{"name": "logs"}] if where != "us" else []}
        )

    def domains(params: dict[str, str]) -> Any:
        return {"domains": [{"domain": "a.example.com"}] if params["cf-r2-jurisdiction"] == "eu" else []}

    pages = {f"/accounts/{ACCOUNT}/r2/buckets": buckets, f"/accounts/{ACCOUNT}/r2/buckets/logs/domains/custom": domains}
    report = find(types, pages)
    assert sorted(f.import_id for f in report.found) == [
        f"{ACCOUNT}/logs/a.example.com/eu", f"{ACCOUNT}/logs/default", f"{ACCOUNT}/logs/eu",
    ]  # fmt: skip
    assert not report.problems


def test_leaves_the_state_buckets_to_the_state_stack(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(discover, "HERE", tmp_path / "discover")
    (tmp_path / "accounts/main").mkdir(parents=True)
    (tmp_path / "accounts/main/backend.hcl").write_text(
        'bucket                      = "example-state"\nregion = "auto"\n'
    )
    assert discover.state_buckets() == {"example-state", "example-state-backup"}
    types = {name: CATALOGUE["types"][name] for name in ("r2_bucket", "r2_custom_domain")}
    names = [{"name": "example-state"}, {"name": "example-state-backup"}, {"name": "logs"}]
    pages = {
        f"/accounts/{ACCOUNT}/r2/buckets": lambda p: {"buckets": names if p["cf-r2-jurisdiction"] == "default" else []}
    }
    client = Answers(pages)
    report = Discovery(client, types, discover.state_buckets()).run(SCOPE, set(), set())
    assert [f.import_id for f in report.found] == [f"{ACCOUNT}/logs/default"]
    assert report.skipped == 2
    # Nothing inside a state bucket is read either.
    assert not [path for path, _ in client.asked if "example-state" in path]


@pytest.mark.parametrize(
    ("message", "kind"),
    [
        ("the token can't read this (Authentication error)", "gap"),
        ("HTTP 500", "gap"),
        ("your account is not entitled to use this", "unavailable"),
        ("HTTP 404: could not find it", "absent"),
    ],
)
def test_an_unknown_refusal_counts_as_a_gap(message: str, kind: str) -> None:
    assert reason_kind(message) == kind


def test_cf_picks_the_most_exact_command() -> None:
    client = object.__new__(CfClient)
    client._commands = {
        "/accounts/{}/images/v1/{}": (["cf", "images", "get"], "/accounts/{account_id}/images/v1/{image_id}"),
        "/accounts/{}/images/v1/variants": (["cf", "variants", "list"], "/accounts/{account_id}/images/v1/variants"),
        "/zones/{}/dns_records": (["cf", "dns", "list"], "/zones/{zone_id}/dns_records"),
    }
    words, values, env = client.command(f"/accounts/{ACCOUNT}/images/v1/variants")
    assert (words, values, env) == (["cf", "variants", "list"], {}, {"CLOUDFLARE_ACCOUNT_ID": ACCOUNT})
    assert client.command(f"/accounts/{ACCOUNT}/images/v1/abc")[1] == {"image_id": "abc"}
    assert client.command("/zones/z1/dns_records")[0] == ["cf", "dns", "list", "--zone", "z1"]
    with pytest.raises(ApiError, match="no command"):
        client.command("/zones/z1/nothing")


def test_hcl_strings_cannot_run_code() -> None:
    assert discover.hcl_string('a"${file("/x")}%{ if true }') == '"a\\"$${file(\\"/x\\")}%%{ if true }"'


GENERATED = """resource "cloudflare_a" "one" {
  name  = "x"
  empty = null
  token = null # sensitive
  block = {
    inner = null
  }
  roles = [
    "r",
  ]
}
"""


def test_tidies_generated_code() -> None:
    text = discover.drop_nulls(GENERATED)
    assert "empty" not in text and "block" not in text
    assert "# token is secret, so Cloudflare doesn't return it." in text
    assert "roles" not in discover.drop_attribute(text, "cloudflare_a.one", "roles")
    assert discover.drop_attribute(text, "cloudflare_a.two", "roles") == text
    assert "ignore_changes = [scim]" in discover.ignore_attribute(text, "cloudflare_a.one", "scim")


def plan(kind: str, before: Any, after: Any, **more: Any) -> dict[str, Any]:
    detail = {"actions": ["update"], "before": before, "after": after, "importing": {"id": "1"}, **more}
    return {"resource_changes": [{"address": f"cloudflare_{kind}.x", "type": f"cloudflare_{kind}", "change": detail}]}


def test_check_hides_secrets_and_warns_about_lost_ones() -> None:
    changes = plan_changes(plan("queue", {"key": "old"}, {"key": "new"}, after_sensitive={"key": True}), CATALOGUE)
    assert changes.others == ["update cloudflare_queue.x", "  key: (secret) -> (secret)"]
    kind = next(name for name, spec in CATALOGUE["types"].items() if spec.get("secrets"))
    assert "may clear it" in plan_changes(plan(kind, {"a": 1}, {"a": 2}), CATALOGUE).others[-1]


def test_check_accepts_only_known_harmless_updates() -> None:
    token = "zero_trust_access_service_token"
    assert plan_changes(plan(token, {}, {"client_secret_version": 2}), CATALOGUE).others == []
    assert plan_changes(plan(token, {}, {"client_secret_version": 2, "name": "b"}), CATALOGUE).others


def test_catalogue_is_complete_and_consistent() -> None:
    types = CATALOGUE["types"]
    groups = [set(types), set(CATALOGUE["by_hand"]), set(CATALOGUE["no_import"])]
    assert sum(map(len, groups)) == len(set.union(*groups)) == 292
    assert set(CATALOGUE["harmless_updates"]) <= set(types)
    known = {"path", "import", "single", "whole", "parent", "key", "keep", "skip", "params", "choices", "optional",
             "label", "secrets", "write"}  # fmt: skip
    for name, spec in types.items():
        assert set(spec) <= known, name
        assert re.match(r"/(accounts/\{account_id\}|zones/\{zone_id\}|\{scope\})(/|$)", spec["path"]), name
        assert spec.get("parent", name) in types, name
        for template in (spec["path"], spec["import"], spec.get("label", "")):
            if "{choice}" in template:
                assert "choices" in spec, name
            if "{parent." in template:
                assert "parent" in spec, name


def test_refuses_to_write_over_a_discovery(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (tmp_path / "account").mkdir()
    monkeypatch.setenv("CLOUDFLARE_API_TOKEN", "x")
    assert discover.main(["find", "--account-id", ACCOUNT, "--out", str(tmp_path)]) == 1
    assert discover.main(["find", "--account-id", ACCOUNT, "--only", "nonsense"]) == 1


def test_force_starts_one_folder_again_and_leaves_the_others(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(discover, "make_client", lambda: Answers({}))
    old = [tmp_path / "account/queue.tf", tmp_path / "zones/example.com/dns_record.tf"]
    for path in old:
        path.parent.mkdir(parents=True)
        path.write_text('resource "cloudflare_queue" "old" {\n}\n')
        (path.parent / discover.SETTINGS_FILE).write_text("{}")
    assert discover.main(["find", "--account-id", ACCOUNT, "--account-only", "--out", str(tmp_path), "--force"]) == 0
    assert [path.exists() for path in old] == [False, True]
    assert (tmp_path / "account/imports.tf").exists()
    # Without it, code from the earlier run would be mixed with the new imports.
    (tmp_path / "account/queue.tf").write_text('resource "cloudflare_queue" "old" {\n}\n')
    assert discover.main(["generate", str(tmp_path / "account")]) == 1


@pytest.mark.skipif(not shutil.which("terraform"), reason="needs Terraform")
def test_takes_over_an_account_without_changing_it(tmp_path: Path) -> None:
    kv = {"id": "a" * 32, "title": 'Old "main" ${cache}', "supports_url_encoding": True}
    things: dict[str, Any] = {
        f"/storage/kv/namespaces/{kv['id']}": dict(kv),
        "/r2/buckets/logs": {"name": "logs", "creation_date": "2026-01-01T00:00:00Z", "location": "OC",
                             "storage_class": "Standard", "jurisdiction": "default"},
    }  # fmt: skip
    before = json.dumps(things)
    with serve(Cloudflare, things=things) as api:
        env = {**os.environ, "CLOUDFLARE_BASE_URL": api, "CLOUDFLARE_API_TOKEN": "0" * 40}

        def tool(*words: str, code: int = 0) -> str:
            done = subprocess.run(
                [sys.executable, discover.__file__, *words], cwd=tmp_path, env=env, capture_output=True,
                encoding="utf-8", check=False,
            )  # fmt: skip
            assert done.returncode == code, done.stdout + done.stderr
            return done.stdout

        only = "workers_kv_namespace,r2_bucket,queue"
        tool("find", "--account-id", ACCOUNT, "--account-only", "--only", only)
        report = (tmp_path / "discovered/account/REPORT.md").read_text()
        assert "| cloudflare_workers_kv_namespace | 1 |" in report and "| cloudflare_queue |" in report
        assert "Safe to apply" in tool("generate", "discovered/account")
        assert "account_id = var.account_id" in (tmp_path / "discovered/account/workers_kv_namespace.tf").read_text()
        for words in (["apply", "-auto-approve"], ["plan", "-detailed-exitcode"]):
            subprocess.run(
                ["terraform", *words], cwd=tmp_path / "discovered/account", env=env, check=True, capture_output=True
            )

        # Now the code asks for something else, so check must refuse.
        file = tmp_path / "discovered/account/workers_kv_namespace.tf"
        file.write_text(file.read_text().replace("Old", "New"))
        assert "1 that would change something" in tool("check", "discovered/account", code=1)
    assert json.dumps(things) == before


def test_uses_the_provider_version_of_the_project(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(discover, "HERE", tmp_path / "discover")
    for name in ("accounts/main/website", "accounts/main/zones/example.com"):
        (tmp_path / name).mkdir(parents=True)
        (tmp_path / name / ".terraform.lock.hcl").write_text(name)
    discover.write_folder(tmp_path / "found", SCOPE, discover.Report(), CATALOGUE)
    assert (tmp_path / "found/.terraform.lock.hcl").read_text() == "accounts/main/website"
    # A lock file that is already there stays.
    (tmp_path / "found/.terraform.lock.hcl").write_text("mine")
    discover.write_folder(tmp_path / "found", SCOPE, discover.Report(), CATALOGUE)
    assert (tmp_path / "found/.terraform.lock.hcl").read_text() == "mine"


def test_says_how_to_make_a_stack_of_what_it_found(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(discover, "HERE", tmp_path / "discover")
    assert discover.next_step(tmp_path / "discovered/zones/example.com") == ""
    (tmp_path / "accounts/main").mkdir(parents=True)
    monkeypatch.chdir(tmp_path)
    wanted = "python3 tools/stack.py new accounts/main/zones/example.com --from discovered/zones/example.com"
    assert wanted in discover.next_step(Path("discovered/zones/example.com"))
    assert "new accounts/main/account --from" in discover.next_step(Path("discovered/account"))
    (tmp_path / "accounts/main/account").mkdir()
    assert "new accounts/main/existing --from" in discover.next_step(Path("discovered/account"))
    (tmp_path / "accounts/other").mkdir()
    assert "new accounts/<account>/account --from" in discover.next_step(Path("discovered/account"))


def test_leaves_out_what_terraform_could_not_read(tmp_path: Path) -> None:
    found = [
        discover.Found("queue", "orders", "1/a"),
        discover.Found("r2_data_catalog", "events", "1/events", secrets=("credential",)),
        discover.Found("queue", "returns", "1/b"),
    ]
    (tmp_path / "imports.tf").write_text(discover.imports_tf(found))
    (tmp_path / "REPORT.md").write_text("# Report\n")
    (tmp_path / "generated.tf").write_text(
        'resource "cloudflare_queue" "orders" {\n}\n\nresource "cloudflare_queue" "returns" {\n}\n'
    )
    assert discover.drop_unread(tmp_path) == ["cloudflare_r2_data_catalog.events"]
    left = (tmp_path / "imports.tf").read_text()
    assert left == discover.imports_tf([found[0], found[2]])
    assert "`cloudflare_r2_data_catalog.events`" in (tmp_path / "REPORT.md").read_text()
    assert discover.drop_unread(tmp_path) == []
    assert (tmp_path / "imports.tf").read_text() == left


def test_an_inactive_data_catalog_is_not_something_to_manage() -> None:
    spec = CATALOGUE["types"]["r2_data_catalog"]
    assert is_wanted({"bucket": "events", "status": "active"}, spec, {})
    assert not is_wanted({"bucket": "events", "status": "inactive"}, spec, {})


@pytest.mark.parametrize(
    ("library", "version", "noted"),
    [
        ("OpenSSL 3.0.13 30 Jan 2024", (3, 0, 0, 13, 0), True),
        ("OpenSSL 3.5.4 30 Sep 2025", (3, 5, 0, 4, 0), False),
        ("LibreSSL 4.2.0", (2, 0, 0, 0, 0), False),
    ],
)
def test_says_when_its_connection_can_only_be_classical(
    library: str,
    version: tuple[int, ...],
    noted: bool,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    monkeypatch.setenv("CLOUDFLARE_API_TOKEN", "x")
    monkeypatch.setattr(discover.ssl, "OPENSSL_VERSION", library)
    monkeypatch.setattr(discover.ssl, "OPENSSL_VERSION_INFO", version)
    with caplog.at_level("INFO"):
        discover.make_client()
    assert ("post-quantum" in caplog.text) is noted


def test_force_deletes_only_what_find_wrote(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    zone = {"id": "1" * 32, "name": "example.com", "account": {"id": ACCOUNT}}
    monkeypatch.setattr(discover, "make_client", lambda: Answers({"/zones": [zone]}))
    monkeypatch.chdir(tmp_path)
    words = [
        "find",
        "--account-id",
        ACCOUNT,
        "--zones-only",
        "--only",
        "dns_record",
        "--out",
        "accounts/main",
        "--force",
    ]
    # Someone wrote this stack by hand.
    stack = tmp_path / "accounts/main/zones/example.com"
    stack.mkdir(parents=True)
    (stack / "zone.tf").write_text("# mine")
    assert discover.main(words) == 1
    assert [p.name for p in stack.iterdir()] == ["zone.tf"]

    (stack / "zone.tf").unlink()
    assert discover.main(words) == 0
    (stack / "generated.tf").write_text("# from the run before")
    assert discover.main(words) == 0
    assert not (stack / "generated.tf").exists()


class Flaky(BaseHTTPRequestHandler):
    """Fails the way each reply says, one after another."""

    replies: list[int]

    def do_GET(self) -> None:
        code = self.replies.pop(0)
        if not code:
            self.close_connection = True  # Hang up without an answer.
            return
        body = json.dumps({"result": [{"id": "1"}]} if code == 200 else {"errors": [{"message": "busy"}]}).encode()
        self.send_response(code)
        self.send_header("Retry-After", "Wed, 21 Oct 2026 07:28:00 GMT")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_: Any) -> None:
        pass


@pytest.mark.parametrize("replies", [[200], [429, 200], [502, 503, 200], [0, 200]])
def test_tries_again_after_a_passing_problem(replies: list[int], monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(discover.time, "sleep", lambda _: None)
    with serve(Flaky, replies=replies) as address:
        monkeypatch.setattr(discover, "API", address)
        assert discover.TokenClient("t").get("/x", {}).result == [{"id": "1"}]
    assert not replies


def test_gives_up_on_a_problem_that_stays(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(discover.time, "sleep", lambda _: None)
    for replies, why, left in (([403, 200], "can't read this", 1), ([500] * 9, "HTTP 500", 4)):
        with serve(Flaky, replies=replies) as address:
            monkeypatch.setattr(discover, "API", address)
            with pytest.raises(ApiError, match=why):
                discover.TokenClient("t").get("/x", {})
        assert len(replies) == left


def test_reads_what_programs_print_as_utf_8(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    seen: list[dict[str, Any]] = []

    def run(argv: list[str], **options: Any) -> subprocess.CompletedProcess[str]:
        seen.append({"program": argv[0], **options})
        return subprocess.CompletedProcess(argv, 0, "[]", "")

    # On Windows, cf is a script called cf.cmd, and the usual encoding isn't UTF-8.
    monkeypatch.setattr(discover.shutil, "which", lambda name: f"C:/bin/{name}.cmd")
    monkeypatch.setattr(discover.subprocess, "run", run)
    CfClient()
    discover.terraform(tmp_path, "version")
    assert [(s["program"], s.get("encoding")) for s in seen] == [
        ("C:/bin/cf.cmd", "utf-8"), ("C:/bin/terraform.cmd", "utf-8"),
    ]  # fmt: skip
