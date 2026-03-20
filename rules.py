from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


@dataclass(frozen=True)
class CategoryRule:
    category: str
    extensions: tuple[str, ...]

    def matches_extension(self, extension: str) -> bool:
        return extension in self.extensions


@dataclass(frozen=True)
class RuleSet:
    default_category: str
    rules: tuple[CategoryRule, ...]

    def category_for_extension(self, extension: str) -> str:
        ext = extension.lower()
        for rule in self.rules:
            if rule.matches_extension(ext):
                return rule.category
        return self.default_category


def _normalize_extension(ext: str) -> str:
    ext = ext.strip().lower()
    if not ext:
        return ext
    if not ext.startswith("."):
        ext = "." + ext
    return ext


def default_rules() -> RuleSet:
    # Extension categories for the MVP. Edit this function to change defaults.
    # Extensions must include the leading dot for consistency (e.g. ".png").
    return RuleSet(
        default_category="others",
        rules=(
            CategoryRule(
                category="images",
                extensions=(
                    ".png",
                    ".jpg",
                    ".jpeg",
                    ".gif",
                    ".bmp",
                    ".webp",
                    ".tiff",
                    ".tif",
                    ".svg",
                ),
            ),
            CategoryRule(
                category="videos",
                extensions=(
                    ".mp4",
                    ".mkv",
                    ".mov",
                    ".avi",
                    ".webm",
                    ".wmv",
                    ".m4v",
                ),
            ),
            CategoryRule(
                category="audio",
                extensions=(
                    ".mp3",
                    ".wav",
                    ".flac",
                    ".aac",
                    ".ogg",
                    ".m4a",
                    ".wma",
                ),
            ),
            CategoryRule(
                category="documents",
                extensions=(
                    ".txt",
                    ".md",
                    ".log",
                    ".rtf",
                    ".doc",
                    ".docx",
                    ".odt",
                ),
            ),
            CategoryRule(
                category="pdf",
                extensions=(".pdf",),
            ),
            CategoryRule(
                category="spreadsheets",
                extensions=(
                    ".csv",
                    ".xls",
                    ".xlsx",
                    ".ods",
                    ".tsv",
                ),
            ),
            CategoryRule(
                category="presentations",
                extensions=(
                    ".ppt",
                    ".pptx",
                    ".odp",
                ),
            ),
            CategoryRule(
                category="archives",
                extensions=(
                    ".zip",
                    ".rar",
                    ".7z",
                    ".tar",
                    ".gz",
                    ".tgz",
                    ".bz2",
                ),
            ),
            CategoryRule(
                category="executables",
                extensions=(
                    ".exe",
                    ".msi",
                    ".bat",
                    ".cmd",
                    ".ps1",
                    ".sh",
                    ".app",
                ),
            ),
            CategoryRule(
                category="code",
                extensions=(
                    ".py",
                    ".js",
                    ".ts",
                    ".java",
                    ".c",
                    ".cpp",
                    ".h",
                    ".cs",
                    ".go",
                    ".rb",
                    ".php",
                    ".swift",
                    ".kt",
                    ".html",
                    ".css",
                    ".json",
                    ".yaml",
                    ".yml",
                    ".xml",
                ),
            ),
        ),
    )


def ruleset_from_json_path(path: Path) -> RuleSet:
    raw = json.loads(path.read_text(encoding="utf-8"))
    default_category = str(raw.get("default_category", "others"))
    rules_raw = raw.get("rules", [])

    rules: list[CategoryRule] = []
    if not isinstance(rules_raw, list):
        raise ValueError("Invalid rules.json: 'rules' must be a list.")

    for item in rules_raw:
        if not isinstance(item, dict):
            continue
        category = str(item.get("category", "")).strip()
        extensions_raw: Iterable[str] = item.get("extensions", [])
        extensions_normalized = tuple(
            _normalize_extension(ext) for ext in extensions_raw if str(ext).strip()
        )
        if category and extensions_normalized:
            rules.append(CategoryRule(category=category, extensions=extensions_normalized))

    if not rules:
        # Keep default_category even if no rules are provided.
        return RuleSet(default_category=default_category, rules=tuple())

    return RuleSet(default_category=default_category, rules=tuple(rules))


def ruleset_from_path(path: str | None) -> RuleSet:
    if not path:
        return default_rules()
    config_path = Path(path).expanduser().resolve()
    if not config_path.exists():
        raise FileNotFoundError(f"Rules config not found: {config_path}")
    return ruleset_from_json_path(config_path)


def extension_for_path(path: Path) -> str:
    # For a file "archive.tar.gz", extension is ".gz" (MVP: simple extension).
    return _normalize_extension(path.suffix)

