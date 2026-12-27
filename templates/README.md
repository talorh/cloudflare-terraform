# Templates

What `new-project.py` builds a new project from. To use them, [start a project](../README.md#start-a-project).

| Folder | Holds | You choose it with |
|---|---|---|
| `single-account/` | The stacks for one account and a website | `--template single-account` |
| `multi-account/` | The stacks for separate production and non-production accounts, with members, Zero Trust and audit logs | `--template multi-account` |
| `pipelines/` | The [pipeline](pipelines/README.md) for each CI system | `--ci` |
| `project-files/` | The README, the instructions for agents and the settings files | Nothing: every project gets them |

The stacks are tested here, and run for real only in a project. `new-project.py` sets where the state goes, fills in the
module paths and leaves out what your choices don't need. So the files in `pipelines/` and `project-files/` hold every
variant at once, and read oddly here.
