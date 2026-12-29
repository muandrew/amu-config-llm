# amu-configs-llm
my configs for llms

Run the installer from any working directory, regardless of the checkout's name
or location:

```sh
/path/to/checkout/bin/install-skills
```

If you use direnv, run `direnv allow` from the checkout to add its `bin`
directory to your `PATH` while you work there.

The installer symlinks skills from `skills` into `~/.agents/skills`, the shared
user skill directory.
Keep the checkout in place; rerun the installer after moving it to update the
links. Repeated runs are safe. If a skill name is already taken by a file,
directory, or live link to another checkout, the installer reports a conflict.

## Install skills from another repo

1. Put each skill in `skills/<name>/SKILL.md` in the other repo.
2. Copy [`bin/install-skills.example`](bin/install-skills.example) to
   `bin/install-skills` in that repo and run `chmod +x bin/install-skills`.
3. Set `installer_commit` in the wrapper to the full SHA of a commit pushed to
   GitHub that includes the `--source` option. Commit the wrapper to the other repo.

After cloning the other repo, run `./bin/install-skills`. It needs Bash, curl,
and public read access to the pinned installer on GitHub. Each run fetches that
version and links skills from your local checkout into `~/.agents/skills`.
Keep the checkout in place so the links keep working. To update the installer,
change the pinned SHA in the wrapper.

## Gradle Android publishing

See [Gradle APK versioning for Mini Store](docs/gradle-mini-store-versioning.md) for the local timestamp version convention and publishing workflow.
