from __future__ import annotations

import copy
import json
import shutil
import subprocess
from pathlib import Path
from typing import Any

import plan_check
import pytest
from plan_check import Finding, PlanError, check, read_approvals, summary
from plans import PLANS, change

POLICY = Path(__file__).resolve().parents[2] / "hcp-terraform" / "policies" / "cloudflare.rego"


@pytest.mark.parametrize("name", PLANS)
def test_finds_what_a_plan_removes_or_weakens(name: str) -> None:
    changes, expected = PLANS[name]
    assert {str(f) for f in check({"resource_changes": changes}, {}).findings} == expected


def test_every_rule_has_a_plan_that_breaks_it() -> None:
    assert {text.split()[0] for _, expected in PLANS.values() for text in expected} == set(plan_check.RULES)


@pytest.mark.skipif(not shutil.which("opa"), reason="opa isn't installed")
def test_hcp_terraform_policy_finds_the_same() -> None:
    deny = 'data.terraform.policies.cloudflare.deny with input as {"plan": {"resource_changes": changes}}'
    query = f"[[name, deny] | some name, changes in input; deny := {deny}]"
    done = subprocess.run(
        ["opa", "eval", "--format=raw", "--stdin-input", f"--data={POLICY}", query],
        input=json.dumps({name: changes for name, (changes, _) in PLANS.items()}),
        capture_output=True, encoding="utf-8", check=True,
    )  # fmt: skip
    found = {name: set(deny) for name, deny in json.loads(done.stdout)}
    assert found == {name: expected for name, (_, expected) in PLANS.items()}


def update(before: dict[str, Any], after: dict[str, Any], **more: Any) -> dict[str, Any]:
    return {"resource_changes": [change("queue", "update", before, after, **more)]}


def test_fingerprint_ignores_what_cloudflare_changes_on_its_own() -> None:
    first = update({"name": "a", "messages": 1}, {"name": "b", "messages": 1})
    later = update({"name": "a", "messages": 9}, {"name": "b", "messages": 9})
    assert check(first, {}).fingerprint == check(later, {}).fingerprint


def test_fingerprint_changes_with_the_plan() -> None:
    plan = update({"name": "a"}, {"name": "b"})
    other = copy.deepcopy(plan)
    other["resource_changes"][0]["change"]["after"]["name"] = "c"
    moved = copy.deepcopy(plan)
    moved["resource_changes"][0]["address"] = "cloudflare_queue.y"
    imported = update({"name": "a"}, {"name": "b"}, importing={"id": "1"})
    prints = [check(p, {}).fingerprint for p in (plan, other, moved, imported)]
    assert len(set(prints)) == 4


def test_never_shows_or_keeps_a_secret() -> None:
    plan = update({"token": "old-secret"}, {"token": "new-secret"}, after_sensitive={"token": True})
    result = check(plan, {})
    assert "secret" not in summary("Plan", result)
    plan["resource_changes"][0]["change"]["after"]["token"] = "another-secret"
    assert check(plan, {}).fingerprint == result.fingerprint


def test_an_approval_needs_a_known_rule_and_a_reason(tmp_path: Path) -> None:
    file = tmp_path / "approvals.txt"
    file.write_text('# a comment\n\nremove cloudflare_x.y["a b"]  # CHG1: retired\n')
    assert read_approvals(file) == {Finding("remove", 'cloudflare_x.y["a b"]'): "CHG1: retired"}
    for bad in ("remove cloudflare_x.y", "remove cloudflare_x.y  # ", "delete cloudflare_x.y  # typo", "remove  # why"):
        file.write_text(bad + "\n")
        with pytest.raises(PlanError):
            read_approvals(file)


def test_an_approval_covers_only_its_own_address() -> None:
    plan = {"resource_changes": PLANS["delete"][0]}
    assert check(plan, {Finding("remove", "cloudflare_dns_record.y"): "why"}).missing
    assert check(plan, {Finding("replace", "cloudflare_dns_record.x"): "why"}).missing
    assert not check(plan, {Finding("remove", "cloudflare_dns_record.x"): "why"}).missing


def test_refuses_a_plan_with_errors() -> None:
    with pytest.raises(PlanError):
        check({"errored": True}, {})


def test_command_line(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    plan = tmp_path / "plan.json"
    plan.write_text(json.dumps({"resource_changes": PLANS["delete"][0]}))
    approvals = tmp_path / "approvals.txt"
    assert plan_check.main([str(plan), f"--approvals={approvals}"]) == 1
    approvals.write_text("remove cloudflare_dns_record.x  # CHG1\n")
    assert plan_check.main([str(plan), f"--approvals={approvals}"]) == 0
    assert "Approved in approvals.txt" in capsys.readouterr().out


def test_every_line_it_asks_for_is_one_it_accepts(tmp_path: Path) -> None:
    names = ('cloudflare_dns_record.this["a #1"]', "cloudflare_ruleset.x Block bot #2", "cloudflare_queue.x")
    asked = [Finding("remove", name) for name in names]
    file = tmp_path / "approvals.txt"
    file.write_text("".join(f"{finding}  # CHG #7: retired\n" for finding in asked))
    assert read_approvals(file) == dict.fromkeys(asked, "CHG #7: retired")


def test_a_rule_name_from_cloudflare_is_shown_as_text() -> None:
    rule = {"description": "`![x](https://example.com/x.png)", "action": "block"}
    plan = {"resource_changes": [change("ruleset", "update", {"rules": [rule]}, {"rules": []})]}
    assert "- `cloudflare_ruleset.x`: `'![x](https://example.com/x.png)`" in summary("Plan", check(plan, {}))
