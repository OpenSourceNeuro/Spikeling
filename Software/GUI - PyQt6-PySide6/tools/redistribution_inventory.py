"""Capture build-time redistribution evidence.

This is a collection inventory, not a legal compliance
determination or a complete post-build binary SBOM.

Notice candidates remain outside the distributed executable.
"""

import hashlib
import importlib.metadata as metadata
import json
import re
import subprocess
import sys
import tempfile

from collections import defaultdict
from functools import lru_cache
from pathlib import Path


TARGETS = {
    "windows", "linux", "macos", "recovery-windows",
}

GROUPS = (
    "scripts", "pure", "binaries", "datas", "zipfiles",
)

NOTICE_PATTERN = re.compile(
    r"licen[cs]e|copying|copyright|notice|"
    r"attribution|ofl",
    re.I,
)

MAX_NOTICE_BYTES = 8 * 1024 * 1024


def digest(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(
            stream, "sha256"
        ).hexdigest()


def git_identity(repo):

    def git(*args):
        return subprocess.check_output(
            ["git", "-C", str(repo), *args],
            text=True,
            encoding="utf-8",
        ).strip()

    return {
        "source_commit": git("rev-parse", "HEAD"),
        "working_tree_dirty": bool(git(
            "status", "--porcelain",
            "--untracked-files=all",
        )),
    }


def owner_index(environment):
    """Index installed file ownership and candidate notices."""

    owners = defaultdict(set)
    components = {}
    notice_paths = defaultdict(dict)

    def register(path, owner):
        path = Path(path).resolve()

        if (
            path.is_relative_to(environment)
            and path.is_file()
        ):
            owners[path].add(owner)

    for dist in metadata.distributions():

        name = dist.metadata.get("Name") or "unknown"
        owner = f"python:{name}=={dist.version}"

        components[owner] = {
            "name": name,
            "version": dist.version,
            "origin": "python-distribution",
            "declared_license": dist.metadata.get("License"),
            "license_expression": dist.metadata.get(
                "License-Expression"
            ),
        }

        for member in dist.files or ():

            path = Path(dist.locate_file(member)).resolve()

            if not path.is_relative_to(environment):
                continue

            if not path.is_file():
                continue

            register(path, owner)

            relative = str(member).replace("\\", "/")

            if (
                NOTICE_PATTERN.search(path.name)
                or "licenses" in relative.lower().split("/")
            ):
                notice_paths[owner][path] = relative

    for record_path in sorted(
        (environment / "conda-meta").glob("*.json")
    ):

        record = json.loads(
            record_path.read_text(encoding="utf-8")
        )

        name = record["name"]
        version = record["version"]
        build = record["build"]

        owner = f"conda:{name}=={version}={build}"

        components[owner] = {
            "name": name,
            "version": version,
            "build": build,
            "origin": "conda-package",
            "declared_license": record.get("license"),
            "cache_identity_verified": False,
        }

        for relative in record.get("files", []):

            register(
                environment / relative,
                owner,
            )

        location = (
            record.get("link", {}).get("source")
            or record.get("extracted_package_dir")
        )

        if not location:
            continue

        cache = Path(location)
        info = cache / "info" / "index.json"

        if not info.is_file():
            continue

        cached = json.loads(
            info.read_text(encoding="utf-8")
        )

        if not all(
            cached.get(key) == record.get(key)
            for key in ("name", "version", "build")
        ):
            continue

        components[owner]["cache_identity_verified"] = True

        licences = cache / "info" / "licenses"

        if not licences.is_dir():
            continue

        for path in licences.rglob("*"):

            if (
                path.is_file()
                and not path.is_symlink()
                and path.resolve().is_relative_to(
                    licences.resolve()
                )
            ):
                notice_paths[owner][path.resolve()] = (
                    path.relative_to(licences).as_posix()
                )

    return owners, components, notice_paths


def describe_source(path, repo, environment):
    """Avoid exposing machine-specific absolute paths."""

    if path.is_relative_to(repo):
        return (
            "repository",
            path.relative_to(repo).as_posix(),
        )

    if path.is_relative_to(environment):
        return (
            "environment",
            path.relative_to(environment).as_posix(),
        )

    return "external", path.name


def capture(
    analysis, root, target, output_root,
    *, environment=None,
):
    """Write an external, build-specific review inventory."""

    if target not in TARGETS:
        raise ValueError(f"Unknown packaging target: {target}")

    repo = Path(root).resolve().parents[1]

    environment = Path(
        environment or sys.prefix
    ).resolve()

    output_root = Path(output_root).resolve()

    if output_root.is_relative_to(repo):
        raise ValueError(
            "Redistribution evidence must be outside repository."
        )

    final = output_root / target

    if final.exists() or final.is_symlink():
        raise FileExistsError(
            f"Redistribution inventory already exists: {target}"
        )

    identity = git_identity(repo)

    owners, components, notice_paths = owner_index(
        environment
    )

    cached_digest = lru_cache(maxsize=None)(digest)

    entries = []
    used_owners = set()

    for group in GROUPS:

        for name, source, kind in (
            getattr(analysis, group, ()) or ()
        ):

            row = {
                "collection_group": group,
                "destination": str(name).replace("\\", "/"),
                "type": str(kind),
                "source_scope": "unavailable",
                "source": None,
                "sha256": None,
                "bytes": None,
                "owners": [],
            }

            if source:

                path = Path(source).resolve()

                scope, label = describe_source(
                    path, repo, environment
                )

                row["source_scope"] = scope
                row["source"] = label

                if path.is_file():

                    row["sha256"] = cached_digest(path)
                    row["bytes"] = path.stat().st_size

                    matches = sorted(owners.get(path, ()))

                    row["owners"] = matches
                    used_owners.update(matches)

                else:
                    row["source_scope"] = "unavailable"

            entries.append(row)

    entries.sort(key=lambda row: (
        row["collection_group"],
        row["destination"],
        row["source"] or "",
    ))

    output_root.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(
        dir=output_root
    ) as temporary:

        staging = Path(temporary) / "inventory"
        staging.mkdir()

        notices = []
        skipped = []

        for owner in sorted(used_owners):

            for path, relative in sorted(
                notice_paths.get(owner, {}).items(),
                key=lambda pair: pair[1],
            ):

                size = path.stat().st_size

                if size > MAX_NOTICE_BYTES:
                    skipped.append({
                        "owner": owner,
                        "original_path": relative,
                        "reason": "candidate exceeds size limit",
                    })
                    continue

                safe_name = re.sub(
                    r"[^A-Za-z0-9_.-]", "_", path.name
                )

                member = (
                    f"notice-candidates/"
                    f"{len(notices):05d}-{safe_name}"
                )

                content = path.read_bytes()

                destination = staging / member

                destination.parent.mkdir(
                    parents=True, exist_ok=True
                )

                destination.write_bytes(content)

                notices.append({
                    "owner": owner,
                    "original_path": relative,
                    "evidence_path": member,
                    "bytes": len(content),
                    "sha256": hashlib.sha256(
                        content
                    ).hexdigest(),
                    "review_status": "UNREVIEWED",
                })

        report = {
            "schema": 1,
            **identity,
            "target": target,
            "python_version": sys.version.split()[0],
            "collection_entries": entries,
            "components": {
                owner: components[owner]
                for owner in sorted(used_owners)
            },
            "notice_candidates": notices,
            "skipped_notice_candidates": skipped,
            "summary": {
                "collection_entries": len(entries),
                "identified_components": len(used_owners),
                "notice_candidates": len(notices),
                "unavailable_sources": sum(
                    row["sha256"] is None
                    for row in entries
                ),
                "unattributed_environment_or_external_entries": sum(
                    row["source_scope"] in {
                        "environment", "external",
                    }
                    and not row["owners"]
                    for row in entries
                ),
            },
            "post_build_binary_verified": False,
            "redistribution_compliance_established": False,
            "review_status": "REVIEW_REQUIRED",
        }

        (staging / "inventory.json").write_text(
            json.dumps(
                report,
                ensure_ascii=False,
                indent=2,
            ) + "\n",
            encoding="utf-8",
        )

        for notice in notices:

            path = staging / notice["evidence_path"]

            assert path.stat().st_size == notice["bytes"]
            assert digest(path) == notice["sha256"]

        if final.exists():
            raise FileExistsError(str(final))

        staging.rename(final)

    print(
        f"[redistribution] {target}: "
        f"{len(entries)} collection entries; "
        f"{len(used_owners)} components; "
        f"{len(notices)} notice candidates; "
        "REVIEW_REQUIRED"
    )

    return report
