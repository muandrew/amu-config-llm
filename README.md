# amu-configs-llm
my configs for llms

Run the installer from any working directory, regardless of the checkout's name
or location:

```sh
/path/to/checkout/bin/install
```

If you use direnv, run `direnv allow` from the checkout to add its `bin`
directory to your `PATH` while you work there.

The installer symlinks skills from `skills` into `~/.agents/skills`, the shared
user skill directory.
Keep the checkout in place; rerun the installer after moving it to update the
links. Repeated runs are safe, unrelated skills are preserved, and existing
files or directories with the same skill name are left untouched with an error.
