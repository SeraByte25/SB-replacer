# SB-Replacer

> Safe string replacement tool for files and directories

```
   ___  ___     ___            __
  / __|| _ )   | _ \ ___  _ __ | | __ _ __ ___  _ _
  \__ \| _ \   |   // -_)| '_ \| |/ _` |/ _/ -_)| '_|
  |___/|___/   |_|_\\___|| .__/|_|\__,_|\__\___|_|
                          |_|
  Safe string replacement tool · v1.2 · by SeraByte
```

![Python](https://img.shields.io/badge/Python-3.x-blue?style=flat-square&logo=python)
![Platform](https://img.shields.io/badge/Platform-Linux-lightgrey?style=flat-square&logo=linux)
![Version](https://img.shields.io/badge/Version-1.3-cyan?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)

---

## What is it?

**SB-Replacer** is a command-line tool written in Python for searching and replacing strings across files and directories. It uses word-boundary matching to avoid accidental partial replacements, supports batch operations, and always creates a safe copy of modified files by default.

Built as a learning project oriented toward cybersecurity workflows:
- Sanitizing logs before sharing
- Redacting credentials before pushing to GitHub
- Modifying lab configuration files
- Cleaning CTF writeups

---

## Features

- Exact word-boundary matching — `su` won't touch `sudo`, `subir`, or `usuario`
- Batch replacements in a single command: `-s admin:root -s password:REDACTED`
- Process a single file, multiple files, a directory, or multiple directories
- Recursive directory processing with `-R`
- Extension filter — only process `.txt`, `.log`, `.conf`, etc.
- Dry run mode — preview every change before applying anything
- Full diff output with color highlight (`-vv`)
- Safe file handling by default — original is never modified unless you ask
- Backup mode — keeps original + `.bak` + modified copy
- In-place mode — overwrites original directly
- Output directory — saves all results into a folder
- Binary file detection — skips binaries automatically
- Colors disabled automatically when output is piped

---

## Requirements

- Python 3.x
- Linux (tested on Kali Linux and Parrot OS)
- No external dependencies — standard library only

---

## Installation

Clone the repository and run the installer:

```bash
git clone https://github.com/SeraByte/sb-replacer.git
cd sb-replacer
chmod +x install.sh
sudo ./install.sh
```

The installer will:
1. Copy `sb_replacer.py` to `/usr/local/bin/sb_replacer`
2. Set executable permissions
3. Install the man page (`man sb_replacer`)
4. Verify the installation

After installing, you can run `sb_replacer` from anywhere.

### Uninstall

```bash
sudo ./install.sh --uninstall
```

### Run without installing

```bash
python3 sb_replacer.py -f file.txt -s old:new
```

---

## Usage

```
sb_replacer [options] -s SEARCH[:REPLACE]
```

### Input targets

| Flag | Description |
|------|-------------|
| `-f FILE` | Process a single file |
| `-m FILE [FILE...]` | Process multiple files |
| `-d DIR` | Process a directory |
| `-D DIR [DIR...]` | Process multiple directories |
| `-R` | Recursive directory processing |

### Search / Replace

| Flag | Description |
|------|-------------|
| `-s SEARCH[:REPLACE]` | String to search (repeatable for batch) |
| `-r REPLACE` | Replacement string (single `-s` only) |

### Options

| Flag | Description |
|------|-------------|
| `-i` | Case-insensitive search |
| `-c` | Show per-file replacement count |
| `-v` / `-vv` | Verbose / full diff with highlight |
| `-y` | Skip confirmation prompt |
| `-n` | Dry run — preview only, nothing written |

### File handling

| Flag | Description |
|------|-------------|
| `-t TAG` | Custom tag for output filename |
| `-b` | Backup original + write modified copy |
| `-I` | Modify original directly (in-place) |
| `-x EXT [EXT...]` | Only process these extensions |
| `-o FILENAME` | Exact filename for the output (only with `-f`) |
| `-O DIR` | Save all output files into this directory (created if needed) |
| `--force` | Force processing of binary files |

---

## Examples

**Basic replacement**
```bash
sb_replacer -f config.txt -s old:new
sb_replacer -f config.txt -s old -r new
```

**Remove a word**
```bash
sb_replacer -f notes.txt -s su
# Removes "su" but leaves "sudo", "subir", "usuario" untouched
```

**Batch replacement — multiple pairs at once**
```bash
sb_replacer -f config.txt -s admin:root -s password:REDACTED -s 10.10.10.10:REDACTED_IP
```

**Process multiple files**
```bash
sb_replacer -m file1.txt file2.txt file3.txt -s token:REDACTED
```

**Process a directory recursively, only .txt and .log files**
```bash
sb_replacer -d logs/ -R -x txt log -s password:REDACTED
```

**Process multiple directories**
```bash
sb_replacer -D logs/ backups/ configs/ -s API_KEY:REDACTED
```

**Preview changes before applying (dry run)**
```bash
sb_replacer -f config.txt -s old:new -n
# Shows full diff, writes nothing to disk
```

**Case-insensitive replacement**
```bash
sb_replacer -f users.txt -s admin:root -i
# Replaces admin, Admin, ADMIN, aDmIn...
```

**Save all output files to a folder**
```bash
sb_replacer -d logs/ -s password:REDACTED -O sanitized/
```

**Backup original before modifying**
```bash
sb_replacer -f config.txt -s old:new -b
# Keeps: config.txt (original untouched)
#        config.txt.bak (backup copy)
#        config-v0.txt (modified)
```

**Modify original directly**
```bash
sb_replacer -f config.txt -s old:new -I
# Warning: overwrites original. Use -n first to preview.
```

**Sanitize a project before pushing to GitHub**
```bash
# Step 1: preview
sb_replacer -D ./ -R -x py js env txt -s MY_API_KEY:REDACTED -s 192.168.1.10:REDACTED_IP -n

# Step 2: apply
sb_replacer -D ./ -R -x py js env txt -s MY_API_KEY:REDACTED -s 192.168.1.10:REDACTED_IP -y
```

---

## Output files

By default, SB-Replacer never modifies the original file. It creates a versioned copy:

```
config.txt  →  config-v0.txt
config.txt  →  config-v1.txt   (if v0 already exists)
```

With a custom tag (`-t release`):
```
config.txt  →  config-release.txt
config.txt  →  config-release1.txt  (if release already exists)
```

With `-I` (in-place), the original is overwritten directly.  
With `-b` (backup), the original is preserved and a `.bak` copy is created.

**Specify output filename**
```bash
sb_replacer -f config.txt -s old:new -o config_clean.txt
```

**Specify output filename and folder**
```bash
sb_replacer -f config.txt -s old:new -o config_clean.txt -O results/
```

**Save all output files to a folder**
```bash
sb_replacer -d logs/ -s password:REDACTED -O results/
```

---

## Word boundary matching

SB-Replacer uses regex word boundaries (`\b`) for all searches. It only matches complete words, never substrings inside other words:

```
Search: su

  Matches:     su
  No match:    sudo   subir   usuario   subdesarrollo
```

This behavior is always active and protects against accidental replacements.

---

## Man page

After installing, the full manual is available with:

```bash
man sb_replacer
```

---

## Project structure

```
sb-replacer/
├── sb_replacer.py   # Main tool
├── sb_replacer.1    # Man page
├── install.sh       # Installer / uninstaller
└── README.md        # This file
```

---

## Disclaimer

> **This tool is intended strictly for educational purposes.**
>
> SB-Replacer was developed as a learning project to practice Python,
> CLI design, and file handling. It is meant to be used only on files
> and systems you own or have explicit permission to modify.
>
> The author assumes **no responsibility** for any misuse, damage, or
> unintended consequences resulting from the use of this tool.
> By using SB-Replacer, you agree that you are solely responsible
> for your actions and that you will use this tool ethically and legally.

---

## Author

**SeraByte**  
[github.com/SeraByte](https://github.com/SeraByte)

---

## License

This project is licensed under the [MIT License](LICENSE).  
You are free to use, modify, and distribute it as long as you include
the original license and attribution.
