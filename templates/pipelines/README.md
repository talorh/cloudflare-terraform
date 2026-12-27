# Pipelines

The pipeline that `new-project.py` puts in a new project, for the CI system you choose. All four run the same commands
from `tools/`, so a change is planned, approved and applied the same way in each.

| Folder | Becomes |
|---|---|
| `github` | `.github/workflows/` |
| `gitlab` | `.gitlab-ci.yml` |
| `azure` | `azure-pipelines.yml` |
| `jenkins` | `Jenkinsfile` |

A line that ends in `# only: r2`, or sits between `# if github` and `# end`, is kept only for that choice. So these
files aren't valid until `new-project.py` has made a project from them.
[Set up the pipeline](../../docs/05-pipelines.md) explains what each one does.
