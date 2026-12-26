#!/usr/bin/env python3

import argparse
import json
import os
from pathlib import Path
import re
import stat
import tempfile


def backup_skill_settings(settings):
    backup = settings.with_suffix(".bak")
    number = 0
    with settings.open("rb") as source:
        while True:
            destination = backup if number == 0 else backup.with_suffix(f".bak.{number}")
            try:
                descriptor = os.open(destination, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            except FileExistsError:
                number += 1
                continue
            with os.fdopen(descriptor, "wb") as output:
                output.write(source.read())
            return destination


def configure_nginx(config, sites, prefix):
    settings = Path.home() / ".config/setup-local-nginx-ports/config.toml"
    exists = settings.exists()
    original = settings.read_text() if exists else ""
    values = {"sites_dir": sites, "config": config, "prefix": prefix}
    assignments = {key: f"{key} = {json.dumps(str(value), ensure_ascii=False)}"
                   for key, value in values.items()}

    table = re.search(
        r"(?m)^([ \t]*\[nginx\][ \t]*(?:#[^\n]*)?\n?)([\s\S]*?)(?=^[ \t]*\[|\Z)",
        original,
    )
    if table:
        body = table[2]
        for key, assignment in assignments.items():
            current_value = re.escape(assignment.split(" = ", 1)[1])
            literal_value = re.escape("'" + str(values[key]) + "'")
            if re.search(
                rf"(?m)^[ \t]*{key}[ \t]*=[ \t]*(?:{current_value}|{literal_value})"
                r"[ \t]*(?:#[^\n]*)?$",
                body,
            ):
                continue
            body, count = re.subn(
                rf"(?m)^[ \t]*{key}[ \t]*=.*$", lambda _: assignment, body
            )
            if not count:
                body = body.rstrip("\n") + "\n" + assignment + "\n"
        updated = original[:table.start(2)] + body + original[table.end(2):]
    else:
        separator = "\n\n" if original.strip() else ""
        updated = original.rstrip("\n") + separator + "[nginx]\n"
        updated += "\n".join(assignments.values()) + "\n"

    if updated == original:
        print(f"Nginx skill settings are already up to date in {settings}")
        return

    if exists:
        print(f"Backed up settings to {backup_skill_settings(settings)}")

    settings.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        mode="w", dir=settings.parent, delete=False
    ) as candidate:
        temporary = Path(candidate.name)
        try:
            candidate.write(updated)
            candidate.close()
            if exists:
                temporary.chmod(stat.S_IMODE(settings.stat().st_mode))
            os.replace(temporary, settings)
        finally:
            temporary.unlink(missing_ok=True)
    if settings.read_text() != updated:
        raise ValueError(f"Could not verify settings in {settings}")
    print(f"Nginx skill settings configured in {settings}")


def main():
    parser = argparse.ArgumentParser(description="Configure the local Nginx skill")
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--sites-dir", required=True, type=Path)
    parser.add_argument("--prefix", required=True, type=Path)
    args = parser.parse_args()
    try:
        configure_nginx(
            args.config.resolve(strict=True),
            args.sites_dir.resolve(strict=True),
            args.prefix.resolve(strict=True),
        )
    except (OSError, ValueError) as error:
        parser.exit(1, f"Could not configure the Nginx skill: {error}\n")


if __name__ == "__main__":
    main()
