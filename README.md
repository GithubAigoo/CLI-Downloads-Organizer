# Folder & File Organizer (CLI)

Organizes files in a target directory into subfolders based on file extensions.

## Usage

```bash
python organizer.py ./Downloads
python organizer.py ./Downloads --dry-run
python organizer.py ./Downloads --rules-config rules.json
```

## MVP Behavior

- Non-recursive: scans only files directly inside the target directory.
- Creates category folders automatically when needed.
- Never overwrites existing files: if a name collision occurs, the tool deterministically renames with ` (1)`, ` (2)`, etc.
- `--dry-run` shows planned moves without moving files.

## Rules

Default extension rules are defined in `organizer_cli/rules.py`.

Optional JSON config (`--rules-config`) format:

```json
{
  "default_category": "others",
  "rules": [
    { "category": "images", "extensions": [".png", ".jpg"] }
  ]
}
```

## Extend

- Add recursive scanning in `organizer_cli/organizer.py`.
- Add date-based or name-pattern rules in the same module before the extension mapping.
- Add logging by threading a `logger` into `organize_directory()`.

