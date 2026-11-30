# dupfinder

A tiny, dependency-free command-line tool that finds (and optionally removes) duplicate files in a folder.

## Features
- Compares files by SHA-256 content hash, not by name
- Skips hashing files with unique sizes (fast)
- Safe mode: `--move` puts duplicates in a `_duplicates` folder (reversible)
- `--dry-run` previews changes; `--delete` asks for confirmation
- Pure Python 3.8+, no dependencies

## Usage
```bash
python dupfinder.py ~/Downloads                      # list only
python dupfinder.py ~/Downloads --move --dry-run     # preview
python dupfinder.py ~/Downloads --move               # move duplicates to _duplicates
python dupfinder.py ~/Downloads --delete             # permanent delete (asks first)
```

Works on synced cloud folders (Google Drive, OneDrive, Dropbox). Deleting in a synced folder also deletes in the cloud, so prefer `--move`.

## Contributing
Issues and pull requests are welcome. Ideas: `--dry-run`, ignore patterns, JSON output.

## License
MIT
