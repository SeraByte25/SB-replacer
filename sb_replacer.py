#!/usr/bin/env python3

import argparse
import os
import sys
import re
import shutil

VERSION = "1.3"
AUTHOR  = "SeraByte"

# ─── ANSI Colors ────────────────────────────────────────────────────────────

class C:
    RESET   = "\033[0m"
    BOLD    = "\033[1m"
    DIM     = "\033[2m"
    RED     = "\033[91m"
    GREEN   = "\033[92m"
    YELLOW  = "\033[93m"
    CYAN    = "\033[96m"
    GRAY    = "\033[90m"

    @staticmethod
    def disable():
        for attr in ["RESET","BOLD","DIM","RED","GREEN","YELLOW","CYAN","GRAY"]:
            setattr(C, attr, "")

if not sys.stdout.isatty():
    C.disable()

# ─── Output helpers ─────────────────────────────────────────────────────────

def info(msg):  print(f"{C.CYAN}[*]{C.RESET} {msg}")
def ok(msg):    print(f"{C.GREEN}[+]{C.RESET} {msg}")
def warn(msg):  print(f"{C.YELLOW}[!]{C.RESET} {msg}")
def err(msg):   print(f"{C.RED}[x]{C.RESET} {msg}")

# ─── Banner ─────────────────────────────────────────────────────────────────

def print_banner():
    print(f"""
{C.CYAN}{C.BOLD}   ___  ___     ___            __
  / __|| _ )   | _ \\ ___  _ __ | | __ _ __ ___  _ _
  \\__ \\| _ \\   |   // -_)| '_ \\| |/ _` |/ _/ -_)| '_|
  |___/|___/   |_|_\\\\___|| .__/|_|\\__,_|\\__\\___|_|
                          |_|{C.RESET}
{C.GRAY}  Safe string replacement tool · v{VERSION} · by {AUTHOR}{C.RESET}
""")

# ─── Argument Parser ────────────────────────────────────────────────────────

def parse_arguments():
    parser = argparse.ArgumentParser(
        prog="sb_replacer",
        description=f"SB-Replacer {VERSION} — Safe string replacement tool",
        epilog="""
Examples:

  Basic replacement
    python3 sb_replacer.py -f config.txt -s old:new
    python3 sb_replacer.py -f config.txt -s old -r new

  Multiple replacements at once
    python3 sb_replacer.py -f config.txt -s admin:root -s password:REDACTED

  Remove a word
    python3 sb_replacer.py -f notes.txt -s su

  Process multiple files
    python3 sb_replacer.py -m file1.txt file2.txt -s admin:root

  Process a directory (recursive)
    python3 sb_replacer.py -d logs -R -s password:REDACTED

  Process multiple directories
    python3 sb_replacer.py -D logs backups -s token:REDACTED

  Only process .txt and .log files
    python3 sb_replacer.py -d logs -R -s admin:root -x txt log

  Specify output filename
    python3 sb_replacer.py -f config.txt -s old:new -o config_clean.txt

  Save output files into a folder
    python3 sb_replacer.py -d logs -s old:new -O results/

  Specify output filename and folder
    python3 sb_replacer.py -f config.txt -s old:new -o config_clean.txt -O results/

  Dry run — preview only, nothing written
    python3 sb_replacer.py -f config.txt -s old:new -n

  Backup original + write modified copy
    python3 sb_replacer.py -f config.txt -s old:new -b
    Keeps:  config.txt (original untouched)
            config.txt.bak (backup)
            config-v0.txt (modified)

  Modify original directly
    python3 sb_replacer.py -f config.txt -s old:new -I
""",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    # INPUT
    input_group = parser.add_argument_group("Input targets")
    input_group.add_argument("-f", "--file",
        help="Process a single file")
    input_group.add_argument("-m", "--multiple",
        nargs="+", metavar="FILE",
        help="Process multiple files: -m file1.txt file2.txt")
    input_group.add_argument("-d", "--directory",
        help="Process a single directory")
    input_group.add_argument("-D", "--directories",
        nargs="+", metavar="DIR",
        help="Process multiple directories: -D logs/ backups/")
    input_group.add_argument("-R", "--recursive",
        action="store_true",
        help="Process directories recursively")

    # SEARCH
    search_group = parser.add_argument_group("Search / Replace")
    search_group.add_argument("-s", "--search",
        required=True, action="append", metavar="SEARCH[:REPLACE]",
        help=(
            "String to search. Formats:\n"
            "  Remove:   -s word\n"
            "  Replace:  -s old -r new\n"
            "  Inline:   -s old:new              (recommended)\n"
            "  Batch:    -s admin:root -s pw:REDACTED"
        ))
    search_group.add_argument("-r", "--replace",
        default=None,
        help="Replacement string (only used with a single -s, default: remove)")

    # OPTIONS
    option_group = parser.add_argument_group("Options")
    option_group.add_argument("-i", "--ignore-case",
        action="store_true", help="Case-insensitive search")
    option_group.add_argument("-c", "--count",
        action="store_true", help="Show per-file replacement count at the end")
    option_group.add_argument("-v",
        action="count", default=0,
        help="Verbose: -v shows changed lines, -vv shows full diff with highlight")
    option_group.add_argument("-y", "--yes",
        action="store_true", help="Skip confirmation prompt")
    option_group.add_argument("-n", "--dry-run",
        action="store_true",
        help="Preview changes without writing any files (enables -vv automatically)")

    # FILE HANDLING
    file_group = parser.add_argument_group("File handling")
    file_group.add_argument("-t", "--tag",
        default=None,
        help="Custom tag for output filename: -t release → file-release.txt")
    file_group.add_argument("-b", "--backup",
        action="store_true",
        help="Keep original, save .bak backup, write modified as new file")
    file_group.add_argument("-I", "--in-place",
        action="store_true",
        help="Modify original file directly (no copy created)")
    file_group.add_argument("-x", "--ext",
        nargs="+", metavar="EXT",
        help="Only process these extensions: -x txt log conf")
    file_group.add_argument("--force",
        action="store_true",
        help="Force processing of binary files")
    file_group.add_argument("-o", "--output-name",
        metavar="FILENAME", default=None,
        help="Exact filename for the output (only valid with a single -f)")
    file_group.add_argument("-O", "--output-dir",
        metavar="DIR", default=None,
        help="Save all output files into this directory (created if needed)")

    parser.add_argument("--version",
        action="version",
        version=f"SB-Replacer {VERSION} — Author: {AUTHOR}")

    return parser.parse_args()

# ─── Build search/replace pairs ─────────────────────────────────────────────

def build_pairs(args):
    pairs = []

    if len(args.search) == 1 and args.replace is not None:
        pairs.append((args.search[0], args.replace))
    else:
        if args.replace is not None and len(args.search) > 1:
            warn("-r is ignored when using multiple -s entries. Use -s search:replace syntax.")
        for entry in args.search:
            if ":" in entry:
                search, replace = entry.split(":", 1)
            else:
                search, replace = entry, ""
            pairs.append((search, replace))

    return pairs

# ─── File utilities ─────────────────────────────────────────────────────────

def is_binary(filepath):
    try:
        with open(filepath, "rb") as f:
            return b"\x00" in f.read(1024)
    except Exception:
        return False


def validate_files(file_list):
    valid, invalid = [], []
    for f in file_list:
        (valid if os.path.isfile(f) else invalid).append(f)
    return valid, invalid


def gather_files(args):
    files = []

    if args.file:
        files.append(args.file)
    if args.multiple:
        files.extend(args.multiple)

    dirs = []
    if args.directory:
        dirs.append(args.directory)
    if args.directories:
        dirs.extend(args.directories)

    for d in dirs:
        if not os.path.isdir(d):
            warn(f"Directory not found, skipping: {C.BOLD}{d}{C.RESET}")
            continue
        if args.recursive:
            for root, _, filenames in os.walk(d):
                for name in filenames:
                    files.append(os.path.join(root, name))
        else:
            for name in os.listdir(d):
                path = os.path.join(d, name)
                if os.path.isfile(path):
                    files.append(path)

    if args.ext:
        allowed  = {e if e.startswith(".") else f".{e}" for e in args.ext}
        explicit = {args.file} if args.file else set()
        files = [
            f for f in files
            if f in explicit or os.path.splitext(f)[1].lower() in allowed
        ]

    return files


def create_output_filename(original, tag, output_name=None, output_dir=None):
    """
    Resolve the final output path.

    Priority:
      1. output_name + output_dir  →  output_dir/output_name
      2. output_name only          →  same dir as original / output_name
      3. output_dir only           →  output_dir / auto-versioned name
      4. neither                   →  same dir as original / auto-versioned name
    """
    source_dir = os.path.dirname(original)
    target_dir = output_dir if output_dir else source_dir

    # Explicit output name given
    if output_name:
        path = os.path.join(target_dir, output_name) if target_dir else output_name
        # If that exact name already exists, warn but use it anyway
        # (user chose the name explicitly, so we respect it)
        return path

    # Auto-versioned name
    base, ext  = os.path.splitext(original)
    basename   = os.path.basename(base)

    if tag:
        # Custom tag: file-tag.txt, then file-tag1.txt if exists
        name = f"{basename}-{tag}{ext}" if ext else f"{basename}-{tag}"
        path = os.path.join(target_dir, name) if target_dir else name
        if not os.path.exists(path):
            return path
        counter = 1
        while True:
            name = f"{basename}-{tag}{counter}{ext}" if ext else f"{basename}-{tag}{counter}"
            path = os.path.join(target_dir, name) if target_dir else name
            if not os.path.exists(path):
                return path
            counter += 1
    else:
        # Default: file-v0.txt, file-v1.txt...
        counter = 0
        while True:
            name = f"{basename}-v{counter}{ext}" if ext else f"{basename}-v{counter}"
            path = os.path.join(target_dir, name) if target_dir else name
            if not os.path.exists(path):
                return path
            counter += 1

# ─── Diff highlight ─────────────────────────────────────────────────────────

def highlight_inline(text, word, color, flags):
    pattern = r"\b" + re.escape(word) + r"\b"
    return re.sub(pattern, f"{color}{C.BOLD}{word}{C.RESET}", text, flags=flags)

# ─── Core processing ────────────────────────────────────────────────────────

def process_file(filepath, pairs, args, verbose, output_name=None):

    if is_binary(filepath):
        if args.force:
            answer = input(
                f"{C.YELLOW}[!]{C.RESET} '{C.BOLD}{filepath}{C.RESET}' "
                f"seems binary. Process anyway? (y/N): "
            )
            if answer.lower() not in ["y", "yes"]:
                warn(f"Skipping binary: {filepath}")
                return 0
        else:
            if verbose:
                warn(f"Skipping binary: {C.BOLD}{filepath}{C.RESET}")
            return 0

    re_flags = re.IGNORECASE if args.ignore_case else 0
    total    = 0

    try:
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            lines = f.readlines()

        new_lines = []
        for lineno, line in enumerate(lines, start=1):
            current = line

            for search, replace in pairs:
                pattern = r"\b" + re.escape(search) + r"\b"
                new_current, count = re.subn(pattern, replace, current, flags=re_flags)

                if count > 0:
                    total += count

                    if verbose == 1:
                        label = (
                            f"{C.GREEN}{replace}{C.RESET}"
                            if replace else
                            f"{C.GRAY}(removed){C.RESET}"
                        )
                        print(
                            f"  {C.GRAY}{filepath}{C.RESET} "
                            f"{C.DIM}line {lineno}:{C.RESET} "
                            f"{C.RED}{search}{C.RESET} {C.GRAY}→{C.RESET} {label}"
                        )

                    elif verbose >= 2:
                        hl_before = highlight_inline(current.rstrip(),     search,  C.RED,   re_flags)
                        hl_after  = highlight_inline(new_current.rstrip(), replace, C.GREEN, re_flags) if replace else new_current.rstrip()
                        print(f"\n  {C.CYAN}{C.BOLD}{filepath}{C.RESET}  {C.DIM}line {lineno}{C.RESET}")
                        print(f"  {C.RED}BEFORE:{C.RESET} {hl_before}")
                        print(f"  {C.GREEN}AFTER :{C.RESET} {hl_after}")

                current = new_current

            new_lines.append(current)

        # No matches
        if total == 0:
            warn(
                f"{C.BOLD}{filepath}{C.RESET} — "
                f"{C.YELLOW}no matches found{C.RESET}, file not modified"
            )
            return 0

        # Dry run
        if args.dry_run:
            info(
                f"{C.BOLD}{filepath}{C.RESET}  "
                f"{C.DIM}({total} replacement(s) would be made){C.RESET}"
            )
            return total

        # Write output
        if args.in_place:
            if args.tag:
                warn("-t / --tag is ignored with -I / --in-place.")
            if output_name:
                warn("-o / --output-name is ignored with -I / --in-place.")
            with open(filepath, "w", encoding="utf-8") as f:
                f.writelines(new_lines)
            ok(
                f"Modified in place: {C.BOLD}{filepath}{C.RESET}  "
                f"{C.DIM}({total} replacement(s)){C.RESET}"
            )

        elif args.backup:
            backup_path = filepath + ".bak"
            shutil.copy2(filepath, backup_path)
            out = create_output_filename(filepath, args.tag, output_name, args.output_dir)
            with open(out, "w", encoding="utf-8") as f:
                f.writelines(new_lines)
            ok(
                f"Original kept: {C.BOLD}{filepath}{C.RESET}  "
                f"backup: {C.DIM}{backup_path}{C.RESET}  "
                f"modified: {C.GREEN}{out}{C.RESET}  "
                f"{C.DIM}({total} replacement(s)){C.RESET}"
            )

        else:
            out = create_output_filename(filepath, args.tag, output_name, args.output_dir)
            with open(out, "w", encoding="utf-8") as f:
                f.writelines(new_lines)
            ok(
                f"Output: {C.BOLD}{out}{C.RESET}  "
                f"{C.DIM}({total} replacement(s)){C.RESET}"
            )

    except PermissionError:
        err(f"Permission denied: {filepath}")
        return 0
    except Exception as e:
        err(f"Error processing {filepath}: {e}")
        return 0

    return total

# ─── Main ───────────────────────────────────────────────────────────────────

def main():

    if len(sys.argv) == 1:
        print_banner()
        print(f"  {C.BOLD}Usage:{C.RESET}   sb_replacer.py {C.CYAN}[options]{C.RESET}")
        print(f"  {C.BOLD}Example:{C.RESET} python3 sb_replacer.py {C.CYAN}-f file.txt -s old:new{C.RESET}")
        print(f"\n  {C.GRAY}Use -h or --help for full options{C.RESET}\n")
        sys.exit(0)

    args = parse_arguments()

    print_banner()

    # Must have at least one input target
    if not args.file and not args.multiple and not args.directory and not args.directories:
        err("No input target specified. Use -f, -m, -d, or -D.")
        print(f"  {C.GRAY}Use -h or --help for help.{C.RESET}")
        sys.exit(1)

    # -o only valid with a single -f
    if args.output_name and not args.file:
        err("-o / --output-name is only valid when processing a single file with -f.")
        sys.exit(1)

    if args.output_name and (args.multiple or args.directory or args.directories):
        err("-o / --output-name cannot be used with -m, -d, or -D.")
        sys.exit(1)

    # Dry-run forces -vv
    verbose = max(args.v, 2) if args.dry_run else args.v

    # Build pairs
    pairs = build_pairs(args)

    if verbose:
        info(f"Replacements to apply: {C.BOLD}{len(pairs)}{C.RESET}")
        for s, r in pairs:
            label = f"{C.GREEN}{r}{C.RESET}" if r else f"{C.GRAY}(remove){C.RESET}"
            print(f"    {C.RED}{s}{C.RESET}  →  {label}")
        print()

    # Gather files
    files = gather_files(args)

    if not files:
        warn("No files found.")
        sys.exit(1)

    # Validate existence
    valid, invalid = validate_files(files)
    for f in invalid:
        err(f"File not found: {C.BOLD}{f}{C.RESET}")

    if not valid:
        err("No valid files to process.")
        sys.exit(1)

    files = valid

    if verbose:
        info(f"Files to process: {C.BOLD}{len(files)}{C.RESET}")

    # Sanity warnings
    if args.in_place and args.output_dir:
        warn("-O / --output-dir is ignored when using -I / --in-place.")

    # Create output dir if needed
    if args.output_dir and not args.in_place and not args.dry_run:
        os.makedirs(args.output_dir, exist_ok=True)
        if verbose:
            info(f"Output directory: {C.BOLD}{args.output_dir}{C.RESET}")

    if args.dry_run:
        print(f"\n  {C.YELLOW}{C.BOLD}[ DRY RUN — no files will be modified ]{C.RESET}\n")

    if not args.yes and not args.dry_run:
        answer = input(
            f"{C.CYAN}[?]{C.RESET} "
            f"{C.BOLD}{len(files)}{C.RESET} file(s) found. "
            f"Apply {C.BOLD}{len(pairs)}{C.RESET} replacement(s)? (y/N): "
        )
        if answer.lower() not in ["y", "yes"]:
            warn("Operation cancelled.")
            sys.exit(0)

    print()

    # Process
    total       = 0
    file_counts = {}

    for filepath in files:
        count = process_file(filepath, pairs, args, verbose, args.output_name)
        total += count
        if count > 0:
            file_counts[filepath] = count

    # Summary
    print(f"\n{C.GRAY}{'─' * 50}{C.RESET}")

    if args.dry_run:
        if total == 0:
            warn("Dry run complete — no matches found.")
        else:
            info(
                f"Dry run complete. "
                f"{C.BOLD}{total}{C.RESET} replacement(s) would be made "
                f"across {C.BOLD}{len(file_counts)}{C.RESET} file(s)."
            )
    elif total == 0:
        warn("No matches found. No files were modified.")
    else:
        if args.count and file_counts:
            print()
            info("Per-file summary:")
            for f, c in file_counts.items():
                print(f"  {C.GRAY}{f}{C.RESET}  {C.GREEN}{c} replacement(s){C.RESET}")
            print()
        ok(
            f"Done. {C.BOLD}{total}{C.RESET} replacement(s) across "
            f"{C.BOLD}{len(file_counts)}{C.RESET} file(s)."
        )


if __name__ == "__main__":
    main()
