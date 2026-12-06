"""Independent, offline console entry point for transaction recovery.

No GUI initialization, process termination, network requests or automatic repair.
Always use a recovery build compatible with the interrupted transaction.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import re
import sys

from spikeling_gui.updates import recovery
from spikeling_gui.updates.data_merge import _kind
from spikeling_gui.updates.transaction import (
    PreparationTransaction, TransactionError, WORKSPACE, _workspace,
)


def _parser():
    parser = argparse.ArgumentParser(
        prog="Spikeling-Recovery",
        description="Offline recovery of one Spikeling installation. Close all "
                    "Spikeling instances and wait for any update worker to exit.",
        epilog="Use --licenses alone to read local legal notices without accessing an installation.")
    parser.add_argument("--install-dir", required=True, type=Path,
                        help="Absolute path to the installation directory, not the executable")
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("status", help="Read-only transaction inspection")
    for action, description in (
        ("archive", "Archive a verified terminal transaction"),
        ("abandon", "Abandon unclaimed preparation"),
        ("abandon-worker", "Abandon a non-mutating claimed worker"),
        ("abandon-merge", "Abandon an interrupted add-only data merge"),
        ("recover-activation", "Recover interrupted activation or archive verified terminal evidence"),
    ):
        command = commands.add_parser(action, help=description)
        command.add_argument("transaction_id", help="Exact 32-character transaction ID from status")
        command.add_argument("--confirm", action="store_true", required=True,
                             help="Explicitly authorize this offline recovery action")
    return parser


def _installation(path):
    if not path.is_absolute():
        raise TransactionError("Specify an absolute installation directory")
    # Reject redirected directory components before canonicalization. The
    # underlying APIs already check the workspace and evidence paths.
    for component in (path, *path.parents):
        if _kind(component) != "directory":
            raise TransactionError("Installation directory is missing or unsafe")
    root = path.resolve(strict=True)
    if root != path:
        raise TransactionError("Use the canonical installation directory")
    return root


def _independent(root):
    executable = Path(sys.executable).resolve()
    if (executable.is_relative_to(root / WORKSPACE)
            or any(executable == (root / name).resolve()
                   for name in ("Spikeling.exe", "Spikeling"))):
        raise TransactionError("Run recovery from an independent executable outside the update workspace")


def main(argv=None):
    arguments = list(sys.argv[1:] if argv is None else argv)

    if arguments == ["--licenses"]:
        from spikeling_gui.legal_notices import legal_notice_text

        try:
            print(legal_notice_text())
            return 0
        except (OSError, UnicodeError) as error:
            print(
                f"Legal notices unavailable: {error}",
                file=sys.stderr,
            )
            return 1

    args = _parser().parse_args(arguments)
    try:
        root = _installation(args.install_dir)
        _workspace(root)  # No directory creation on status or invalid selection.
        report = recovery.recovery_report(root)
        print(f"Installation: {root}")
        print(f"State: {report.state}")
        print(f"Transaction: {report.transaction_id or '-'}")
        print(f"Suggested action: {report.action}")
        if report.state == "UNRECOGNISED":
            raise TransactionError("Unrecognised transaction; retain evidence and seek support")
        if report.transaction_id is not None:
            # Status must not suggest recovery of a journal belonging to a
            # different installation. The action repeats this under leases.
            PreparationTransaction(root, report.transaction_id).read()
        if args.action == "status":
            print("Read-only inspection; no recovery performed. Status is advisory.")
            return 0
        if (not re.fullmatch(r"[0-9a-f]{32}", args.transaction_id)
                or args.transaction_id != report.transaction_id):
            raise TransactionError("Transaction ID does not match the current installation")
        _independent(root)
        actions = {"archive": recovery.archive_terminal,
                   "abandon": recovery.abandon_preparation,
                   "abandon-worker": recovery.abandon_worker,
                   "abandon-merge": recovery.abandon_merge,
                   "recover-activation": recovery.recover_activation}
        history = actions[args.action](root, args.transaction_id)
        print(f"Recovery action completed: {args.action}")
        print(f"Archived evidence: {history}")
        print("Close this utility before starting Spikeling manually.")
        return 0
    except (TransactionError, OSError, ValueError, TypeError, KeyError, AttributeError) as error:
        print(f"Recovery did not complete: {error}", file=sys.stderr)
        print("Keep all transaction evidence. Run status again before retrying; "
              "do not delete locks or manually replace files.", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("Recovery interrupted. Inspect status again; retain transaction evidence.",
              file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main())
