#!/usr/bin/env python3
"""dupfinder - find duplicate files in a folder by content hash."""
import argparse
import hashlib
import os
import shutil
import sys
from collections import defaultdict

QUARANTINE = "_duplicates"


def file_hash(path, chunk=1024 * 1024):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while block := f.read(chunk):
            h.update(block)
    return h.hexdigest()


def find_duplicates(root):
    by_size = defaultdict(list)
    for dirpath, dirnames, files in os.walk(root):
        # never rescan the quarantine folder
        dirnames[:] = [d for d in dirnames if d != QUARANTINE]
        for name in files:
            p = os.path.join(dirpath, name)
            try:
                if not os.path.islink(p):
                    by_size[os.path.getsize(p)].append(p)
            except OSError:
                continue
    by_hash = defaultdict(list)
    for size, paths in by_size.items():
        if len(paths) < 2:
            continue
        for p in paths:
            try:
                by_hash[file_hash(p)].append(p)
            except OSError:
                continue
    return [sorted(g) for g in by_hash.values() if len(g) > 1]


def unique_dest(folder, name):
    dest = os.path.join(folder, name)
    base, ext = os.path.splitext(name)
    i = 1
    while os.path.exists(dest):
        dest = os.path.join(folder, f"{base}_{i}{ext}")
        i += 1
    return dest


def main():
    ap = argparse.ArgumentParser(description="Find and safely remove duplicate files.")
    ap.add_argument("folder", help="folder to scan")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--move", action="store_true",
                      help=f"move duplicates into '{QUARANTINE}' inside the folder (safe, reversible)")
    mode.add_argument("--delete", action="store_true",
                      help="permanently delete duplicates (asks for confirmation)")
    ap.add_argument("--dry-run", action="store_true",
                    help="show what would happen without changing anything")
    ap.add_argument("--yes", action="store_true", help="skip delete confirmation")
    args = ap.parse_args()

    if not os.path.isdir(args.folder):
        sys.exit(f"Not a folder: {args.folder}")

    groups = find_duplicates(args.folder)
    if not groups:
        print("No duplicates found.")
        return

    total = 0
    for g in groups:
        size = os.path.getsize(g[0])
        print(f"\nDuplicate group ({size} bytes each):")
        for i, p in enumerate(g):
            print(("  keep   " if i == 0 else "  dup    ") + p)
        total += size * (len(g) - 1)
    print(f"\n{len(groups)} group(s), {total / 1024 / 1024:.2f} MB recoverable.")

    if not (args.move or args.delete):
        print("Nothing changed. Use --move (safe) or --delete.")
        return
    if args.dry_run:
        print("Dry run: no files were changed.")
        return

    if args.delete and not args.yes:
        if input("Permanently delete the 'dup' files? Type yes: ").strip().lower() != "yes":
            print("Cancelled.")
            return

    qdir = os.path.join(args.folder, QUARANTINE)
    if args.move:
        os.makedirs(qdir, exist_ok=True)
    for g in groups:
        for p in g[1:]:
            if args.move:
                shutil.move(p, unique_dest(qdir, os.path.basename(p)))
            else:
                os.remove(p)
    action = f"moved to '{qdir}'" if args.move else "deleted"
    print(f"Done. Duplicates {action}.")


if __name__ == "__main__":
    main()
