#!/usr/bin/env python3
"""Copy a directory tree while honoring .gitignore patterns."""

from __future__ import annotations

import argparse
import os
import shutil
import sys
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from urllib.parse import urlparse
from typing import Iterable, List, Sequence

INVERTED_CLASS_SPECIALS = {"!", "^"}
GLOB_SPECIALS = set("*?[]")


@dataclass(frozen=True)
class IgnoreRule:
    pattern: str
    directory_only: bool
    anchored: bool
    negation: bool
    origin_path: Path

    def matches(self, rel_path: PurePosixPath, is_dir: bool) -> bool:
        if self.directory_only and not is_dir:
            return False

        candidate = rel_path
        if not self.anchored:
            candidate = PurePosixPath(".") / candidate

        if self.anchored or rel_path == PurePosixPath('.'):
            targets: Iterable[PurePosixPath] = (candidate,)
        else:
            parts = candidate.parts
            targets = (
                PurePosixPath(*parts[i:])
                for i in range(len(parts))
            )

        for target in targets:
            if _match_pattern(target, self.pattern):
                return True
        return False


def _has_glob_characters(pattern: str) -> bool:
    return any(ch in GLOB_SPECIALS for ch in pattern)


def _match_pattern(path: PurePosixPath, pattern: str) -> bool:
    if not _has_glob_characters(pattern):
        return str(path) == pattern
    return path.match(pattern)


def parse_gitignore(lines: Iterable[str], origin: Path) -> List[IgnoreRule]:
    rules: List[IgnoreRule] = []
    for raw_line in lines:
        line = raw_line.rstrip('\n')
        if not line or line.lstrip().startswith('#'):
            continue

        negation = line.startswith('!')
        if negation:
            line = line[1:]
            if not line:
                continue

        directory_only = line.endswith('/')
        if directory_only:
            line = line[:-1]
            if not line:
                continue

        anchored = line.startswith('/')
        if anchored:
            line = line[1:]

        pattern = line
        rules.append(
            IgnoreRule(
                pattern=pattern,
                directory_only=directory_only,
                anchored=anchored,
                negation=negation,
                origin_path=origin,
            )
        )
    return rules


def load_ignore_rules(path: Path) -> List[IgnoreRule]:
    gitignore_path = path / '.gitignore'
    if gitignore_path.is_file():
        try:
            return parse_gitignore(gitignore_path.read_text().splitlines(), path)
        except OSError as exc:
            print(f"Warning: failed to read {gitignore_path}: {exc}", file=sys.stderr)
    return []


def determine_skip(rel_path: PurePosixPath, is_dir: bool, rules: Sequence[IgnoreRule]) -> bool:
    skip = False
    for rule in rules:
        if rule.matches(rel_path, is_dir):
            skip = not rule.negation
    return skip


def resolve_destination(path: Path) -> Path:
    if path.anchor:
        return path

    parsed = urlparse(str(path))
    if parsed.scheme and parsed.scheme != 'file':
        if parsed.scheme != 'smb':
            raise ValueError(f"Unsupported URL scheme '{parsed.scheme}' in destination '{path}'")
        if not parsed.netloc:
            raise ValueError(f"Destination '{path}' missing host component")

        # Platform-specific SMB mount handling
        if sys.platform == 'win32':
            # Windows: Use UNC path (\\host\share)
            resolved = Path(f"\\\\{parsed.netloc}")
            if parsed.path:
                resolved = resolved.joinpath(Path(parsed.path.lstrip('/')))
        else:
            # macOS/Linux: Use /Volumes mount point
            resolved = Path('/Volumes') / parsed.netloc
            if parsed.path:
                resolved = resolved.joinpath(Path(parsed.path.lstrip('/')))
        return resolved

    return (Path.cwd() / path).resolve()


def copy_tree(src: Path, dst: Path) -> None:
    print(f"[DEBUG] Starting copy_tree")
    print(f"[DEBUG] Source: {src}")
    print(f"[DEBUG] Source exists: {src.exists()}")
    print(f"[DEBUG] Source is_dir: {src.is_dir()}")

    if not src.is_dir():
        raise ValueError(f"Source '{src}' is not a directory")

    dst = resolve_destination(dst)
    print(f"[DEBUG] Resolved destination: {dst}")
    print(f"[DEBUG] Destination exists: {dst.exists()}")

    if dst.exists():
        if not dst.is_dir():
            raise ValueError(f"Destination '{dst}' exists and is not a directory")
    else:
        print(f"[DEBUG] Creating destination directory: {dst}")
        dst.mkdir(parents=True, exist_ok=True)

    root_rules = load_ignore_rules(src)
    print(f"[DEBUG] Loaded {len(root_rules)} root ignore rules")

    stack: List[tuple[Path, List[IgnoreRule], PurePosixPath]] = [(src, root_rules, PurePosixPath(''))]
    print(f"[DEBUG] Starting directory traversal")

    files_copied = 0
    dirs_created = 0
    files_skipped = 0

    while stack:
        current_path, current_rules, rel_dir = stack.pop()
        print(f"[DEBUG] Processing directory: {current_path}")

        target_dir = dst.joinpath(rel_dir)
        target_dir.mkdir(parents=True, exist_ok=True)
        dirs_created += 1

        try:
            entries = sorted(current_path.iterdir(), key=lambda p: p.name)
            print(f"[DEBUG] Found {len(entries)} entries in {current_path}")
        except OSError as exc:
            print(f"Warning: failed to list {current_path}: {exc}", file=sys.stderr)
            continue

        for entry in entries:
            # Convert to POSIX-style path for consistent pattern matching across platforms
            rel_path_str = os.path.relpath(entry, src).replace(os.sep, '/')
            rel_path = PurePosixPath(rel_path_str)
            is_dir = entry.is_dir()

            rules = current_rules
            if is_dir:
                rules = current_rules + load_ignore_rules(entry)

            if determine_skip(rel_path, is_dir, rules):
                print(f"[DEBUG] SKIPPED (ignored): {rel_path}")
                files_skipped += 1
                continue

            target_path = dst.joinpath(rel_path)
            if is_dir:
                print(f"[DEBUG] Adding directory to stack: {rel_path}")
                stack.append((entry, rules, rel_path))
            else:
                try:
                    print(f"[COPY] {entry} -> {target_path}")
                    shutil.copy2(entry, target_path)
                    files_copied += 1
                except OSError as exc:
                    print(f"Warning: failed to copy {entry} -> {target_path}: {exc}", file=sys.stderr)

    print(f"\n[SUMMARY]")
    print(f"  Directories created: {dirs_created}")
    print(f"  Files copied: {files_copied}")
    print(f"  Files skipped: {files_skipped}")


def parse_args(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Copy directory tree honoring .gitignore")
    parser.add_argument('source', type=Path, help='Source directory')
    parser.add_argument('destination', type=Path, help='Destination directory')
    return parser.parse_args(argv)


def main(argv: Sequence[str]) -> int:
    args = parse_args(argv)
    try:
        copy_tree(args.source.resolve(), args.destination.resolve())
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
