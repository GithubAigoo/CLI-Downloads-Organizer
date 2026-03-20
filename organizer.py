from __future__ import annotations

import shutil
import sys
from dataclasses import dataclass
from pathlib import Path

from organizer_cli.rules import RuleSet, extension_for_path


@dataclass(frozen=True)
class MoveResult:
    moved: int
    renamed: int
    skipped: int
    failed: int

def validate_target_directory(target_dir: Path) -> None:
    if not target_dir.exists():
        raise ValueError(f"Target directory not found: {target_dir}")
    if not target_dir.is_dir():
        raise ValueError(f"Target is not a directory: {target_dir}")


def _iter_files_top_level(target_dir: Path) -> list[Path]:
    # MVP: ignore subdirectories; only scan top-level entries.
    files: list[Path] = []
    for entry in target_dir.iterdir():
        try:
            if entry.is_file():
                files.append(entry)
        except OSError:
            # Unreadable entry; skip with a clear message.
            print(f"Warning: cannot access file entry: {entry}", file=sys.stderr)
    return files


def organize_directory(
    target_dir: Path,
    dry_run: bool,
    rules: RuleSet,
) -> MoveResult:
    validate_target_directory(target_dir)

    files = _iter_files_top_level(target_dir)
    moved = 0
    renamed = 0
    skipped = 0
    failed = 0

    for file_path in files:
        ext = extension_for_path(file_path)
        category = rules.category_for_extension(ext)
        if not category:
            skipped += 1
            print(f"Skipping file (no category rule): {file_path.name}")
            continue

        dest_dir = target_dir / category
        dest_path, used_suffix = resolve_destination_path(dest_dir, file_path)
        if dest_path is None:
            skipped += 1
            print(f"Skipping file (cannot resolve destination name): {file_path.name}")
            continue

        if used_suffix:
            renamed += 1

        if dry_run:
            print(f"[DRY RUN] Would move: {file_path.name} -> {dest_path.name}")
            moved += 1
            continue

        try:
            dest_dir.mkdir(parents=True, exist_ok=True)
            shutil.move(str(file_path), str(dest_path))
            moved += 1
            if used_suffix:
                print(f"Moved (renamed): {file_path.name} -> {dest_path.name}")
            else:
                print(f"Moved: {file_path.name} -> {dest_path.name}")
        except OSError as exc:
            failed += 1
            print(f"Failed to move: {file_path.name} - {exc}", file=sys.stderr)

    return MoveResult(
        moved=moved,
        renamed=renamed,
        skipped=skipped,
        failed=failed,
    )


def resolve_destination_path(dest_dir: Path, file_path: Path) -> tuple[Path | None, bool]:
    """
    Pick a destination filename that does not overwrite existing files.
    If the original name exists, we deterministically try: "(1)", "(2)", ...
    """
    original_name = file_path.name
    direct_path = dest_dir / original_name
    if not direct_path.exists():
        return direct_path, False

    suffix = file_path.suffix
    stem = file_path.stem

    # Defensive cap to avoid an infinite loop in pathological edge cases.
    for i in range(1, 10_000):
        candidate_name = f"{stem} ({i}){suffix}"
        candidate_path = dest_dir / candidate_name
        if not candidate_path.exists():
            return candidate_path, True

    return None, False

