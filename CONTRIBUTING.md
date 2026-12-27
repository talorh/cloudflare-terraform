# Work on this repository

This is for changing the examples and tools themselves. To use them, start with the [README](README.md).

## Set up

You need Terraform, Python 3.9 or later, Git and [uv](https://docs.astral.sh/uv/). The checks fetch everything else.

```bash
python3 tools/install_tools.py .bin
export PATH="$PWD/.bin:$PATH"
```

## Check your work

```bash
python3 tools/check.py                # everything; about a minute, longer the first time
python3 tools/check.py links tables   # only these
```

It needs no Cloudflare account. CI runs the same command. The policy check also needs
[OPA](https://www.openpolicyagent.org/docs), and is skipped without it.

## Add or change an example

1. Copy the closest folder in `examples/`. Keep its file layout.
2. Use made-up values: `example.com`, an account ID of all zeros and a zone ID of all ones.
3. Write a test in `tests/plan.tftest.hcl`. If a variable has a validation, test a value that breaks it.
4. Write the README: what it does, which plan it needs, what to do first and what can go wrong.
5. Run `python3 tools/write_tables.py`. It fills in the table of permissions and import IDs.
6. If you have a test account, apply it there and plan again. The second plan must show no changes. Delete everything, then add
   the types to `docs/data/applied.json`. Mock tests can't tell you that Cloudflare accepts the code.

## Move to a new provider version

1. Update the lock files, as [Upgrade the provider](docs/06-operations.md#upgrade-terraform-or-the-provider) shows.
2. Compare the provider's resource list with `docs/data/resources.json`. Add an example for each new type, or a reason to
   `docs/data/not-covered.json`.
3. Add new types to `discover/catalogue.json`, so that discovery finds them.
4. Update `docs/data/kept-on-destroy.json`. It lists the types whose `Delete` function is empty in the provider's source code.
5. Update the version in the README, [every resource type](docs/coverage.md) and
   [what Terraform can't manage](docs/not-in-terraform.md).

## Keep to the rules

[STANDARDS.md](STANDARDS.md) has them on one page, with what checks each one.
