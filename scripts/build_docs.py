"""
Builds the documentation website with all its versions into build/docs:

    latest/         the newest release, or the current code as long as there is none
    dev/            the current code
    v1.0/, v1.1/    the releases from v1.0 on. Bug fixes don't get a version of their own,
                    so v1.0/ contains the newest v1.0.x
    switcher.json   the list of versions for the selector at the top of every page
    index.html      redirects to latest/

Every release is built from its git tag, with its own docs/ folder and uv.lock. The command and
the environment variables below therefore have to keep working for old releases too.

Needs uv, and a git repository with all commits and tags.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "build" / "docs"


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build the documentation website with all its versions into build/docs."
    )
    parser.add_argument(
        "--url",
        default="https://bmespintro.github.io/spin-console",
        help="Address of the finished website, for the links in the version selector.",
    )
    url = parser.parse_args().url.rstrip("/")

    # Find the newest tag of every minor version, for example {"v1.0": "v1.0.2", "v1.1": "v1.1.0"}.
    # The tags are in ascending order, so a later bug fix replaces the ones before it. Versions
    # before 1.0 and pre-releases such as v1.1.0rc1 don't match.
    tags = subprocess.run(
        ["git", "tag", "--sort=version:refname"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.split()
    releases: dict[str, str] = {}
    for tag in tags:
        if match := re.fullmatch(r"(v[1-9]\d*\.\d+)(\.\d+)?", tag):
            releases[match[1]] = tag

    # Folder on the website and git tag of every version, in the order of the selector.
    # None stands for the current code.
    newest = next(reversed(releases.values()), None)
    versions = [("latest", newest), ("dev", None), *reversed(releases.items())]

    shutil.rmtree(SITE, ignore_errors=True)
    switcher = []
    with TemporaryDirectory() as tmp:
        for folder, tag in versions:
            print(f"---- {folder}: {tag or 'current code'} ----", flush=True)

            # Get the code of a release into a temporary folder
            source = ROOT
            if tag is not None:
                source = Path(tmp, tag)
                if not source.exists():  # the newest release is needed twice
                    subprocess.run(
                        ["git", "clone", "--quiet", "--branch", tag, ROOT, source],
                        check=True,
                    )

            # The theme compares "version" with the version number of the page. If they differ
            # from the preferred one, it shows a banner with a link to that.
            entry = {"name": folder, "version": folder, "url": f"{url}/{folder}/"}
            if folder == "latest" and tag is not None:
                entry["name"] = f"latest ({tag})"
                entry["version"] = tag.removeprefix("v")
                entry["preferred"] = True
            switcher.append(entry)

            # docs/conf.py reads the environment variables
            subprocess.run(
                ["uv", "run", "--frozen", "--group", "docs", "sphinx-build", "-W"]
                + ["-d", Path(tmp, "doctrees", folder), "docs", SITE / folder],
                cwd=source,
                env=os.environ | {"DOCS_VERSION": entry["version"], "DOCS_URL": url},
                check=True,
            )

    (SITE / "switcher.json").write_text(json.dumps(switcher, indent=2) + "\n")
    (SITE / "index.html").write_text(
        "<!DOCTYPE html>\n"
        "<title>spin-console</title>\n"
        '<meta http-equiv="refresh" content="0; url=latest/">\n'
        '<a href="latest/">Documentation of spin-console</a>\n'
    )


if __name__ == "__main__":
    main()
