from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
import state_backup
from fakes import KEY_ID, SECRET, Storage, serve
from state_backup import BackupError, Bucket, authorization, backup, restore

KEY = "accounts/main/website/terraform.tfstate"


def test_signature_matches_the_example_in_the_aws_documentation() -> None:
    # "Example: GET Object" in https://docs.aws.amazon.com/AmazonS3/latest/API/sig-v4-header-based-auth.html
    headers = {
        "host": "examplebucket.s3.amazonaws.com",
        "range": "bytes=0-9",
        "x-amz-content-sha256": state_backup.EMPTY,
        "x-amz-date": "20130524T000000Z",
    }
    text = authorization(
        "GET", "/test.txt", "", headers,
        "AKIAIOSFODNN7EXAMPLE", "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY", "us-east-1",
    )  # fmt: skip
    assert text.endswith("Signature=f0e8bdb87c964420e857bd35b5d6ed310bd44f0170aba48dd91039c6036bdb41")


@pytest.fixture
def objects() -> dict[str, bytes]:
    return {f"state/{KEY}": b"now", "state/accounts/main/state/terraform.tfstate": b"s", "state/notes.txt": b"n"}


@pytest.fixture
def buckets(objects: dict[str, bytes], monkeypatch: pytest.MonkeyPatch) -> Iterator[tuple[Bucket, Bucket]]:
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", KEY_ID)
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", SECRET)
    with serve(Storage, objects=objects) as address:
        yield Bucket(address, "state", "auto"), Bucket(address, "state-backup", "auto")


def test_backs_up_every_state_and_nothing_else(buckets: tuple[Bucket, Bucket]) -> None:
    backup(*buckets)
    assert sorted(k.partition("/")[2] for k in buckets[1].objects()) == ["accounts/main/state/terraform.tfstate", KEY]


def test_restore_keeps_what_was_there(buckets: tuple[Bucket, Bucket], objects: dict[str, bytes]) -> None:
    objects[f"state-backup/monday/{KEY}"] = b"monday"
    restore(*buckets, f"monday/{KEY}")
    assert objects[f"state/{KEY}"] == b"monday"
    assert [v for k, v in objects.items() if "-before-restore/" in k] == [b"now"]


def test_restore_waits_for_a_run_that_holds_the_lock(buckets: tuple[Bucket, Bucket], objects: dict[str, bytes]) -> None:
    objects.update({f"state-backup/monday/{KEY}": b"monday", f"state/{KEY}.tflock": b"{}"})
    with pytest.raises(BackupError, match="locked"):
        restore(*buckets, f"monday/{KEY}")
    assert objects[f"state/{KEY}"] == b"now"


def test_refuses_a_backup_that_does_not_exist(buckets: tuple[Bucket, Bucket]) -> None:
    with pytest.raises(BackupError, match="has no"):
        restore(*buckets, f"tuesday/{KEY}")


def test_says_why_it_was_refused(buckets: tuple[Bucket, Bucket], monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "wrong")
    with pytest.raises(BackupError, match="InvalidAccessKeyId"):
        Bucket(buckets[0]._endpoint, "state", "auto").objects()


def test_needs_the_backend_settings(tmp_path: Path) -> None:
    with pytest.raises(BackupError, match=r"backend\.hcl"):
        state_backup.settings(tmp_path)
    (tmp_path / "backend.hcl").write_text('bucket = "b"\nendpoints = { s3 = "https://x.example.com" }\n')
    assert state_backup.settings(tmp_path) == {"bucket": "b", "endpoint": "https://x.example.com", "region": "auto"}


def test_a_first_run_has_nothing_to_back_up(buckets: tuple[Bucket, Bucket], objects: dict[str, bytes]) -> None:
    objects.clear()
    assert backup(*buckets) == 0
    assert not objects


def test_an_empty_bucket_with_backups_means_the_state_was_lost(
    buckets: tuple[Bucket, Bucket], objects: dict[str, bytes]
) -> None:
    objects.clear()
    objects[f"state-backup/monday/{KEY}"] = b"monday"
    with pytest.raises(BackupError, match="the state was lost"):
        backup(*buckets)


def test_backs_up_a_state_that_terraform_uploaded_in_parts(
    objects: dict[str, bytes], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Terraform does that above 5 MB. The ETag then depends on the parts, so the copy's can be different."""
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", KEY_ID)
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", SECRET)
    with serve(Storage, objects=objects, in_parts={f"state/{KEY}"}) as address:
        state, copies = Bucket(address, "state", "auto"), Bucket(address, "state-backup", "auto")
        assert backup(state, copies) == 0
        newest = next(k for k in copies.objects() if k.endswith(KEY))
        assert objects[f"state-backup/{newest}"] == b"now"

        # A copy of another length is still refused.
        class Cut(Storage):
            def put(self, path: str, data: bytes) -> None:
                super().put(path, data)
                self.objects[path] = self.objects[path][:1]

    with serve(Cut, objects=objects, in_parts={f"state/{KEY}"}) as address, pytest.raises(BackupError, match="again"):
        backup(Bucket(address, "state", "auto"), Bucket(address, "state-backup", "auto"))


def test_tries_again_after_a_passing_problem(objects: dict[str, bytes], monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", KEY_ID)
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", SECRET)
    monkeypatch.setattr(state_backup.time, "sleep", lambda _: None)
    failures = [503, 500]
    with serve(Storage, objects=objects, failures=failures) as address:
        assert len(Bucket(address, "state", "auto").objects()) == 3
        failures += [503] * 9
        with pytest.raises(BackupError, match="InternalError"):
            Bucket(address, "state", "auto").objects()
    assert len(failures) == 4
