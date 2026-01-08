#!/usr/bin/env python3
"""Codekonkat - Generate folder trees and concatenate code files."""

import argparse
import os
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent.absolute()

try:
    import pathspec
except ImportError:
    print("Error: pathspec library required. Install with: pip install pathspec")
    sys.exit(1)


class Codekonkat:
    def __init__(self, root_path: Path, exclusion_patterns: list[str] | None = None):
        self.root_path = root_path.resolve()
        self.spec = pathspec.PathSpec.from_lines(
            "gitwildmatch", exclusion_patterns or []
        )

    def _is_excluded(self, path: Path) -> bool:
        relative_path = path.relative_to(self.root_path)
        if path.is_dir():
            return self.spec.match_file(str(relative_path) + "/")
        return self.spec.match_file(str(relative_path))

    def _get_sorted_entries(self, directory: Path) -> list[Path]:
        try:
            entries = list(directory.iterdir())
        except PermissionError:
            return []
        dirs = sorted([e for e in entries if e.is_dir()], key=lambda x: x.name.lower())
        files = sorted(
            [e for e in entries if e.is_file()], key=lambda x: x.name.lower()
        )
        return dirs + files

    def generate_tree(self) -> str:
        lines = [self.root_path.name]
        self._build_tree(self.root_path, "", lines)
        return "\n".join(lines)

    def _build_tree(self, directory: Path, prefix: str, lines: list[str]):
        entries = [
            e for e in self._get_sorted_entries(directory) if not self._is_excluded(e)
        ]
        for i, entry in enumerate(entries):
            is_last = i == len(entries) - 1
            connector = "└── " if is_last else "├── "
            lines.append(f"{prefix}{connector}{entry.name}")
            if entry.is_dir():
                extension = "    " if is_last else "│   "
                self._build_tree(entry, prefix + extension, lines)

    def _collect_files(self, directory: Path) -> list[Path]:
        files = []
        for entry in self._get_sorted_entries(directory):
            if self._is_excluded(entry):
                continue
            if entry.is_file():
                files.append(entry)
            elif entry.is_dir():
                files.extend(self._collect_files(entry))
        return files

    def concatenate_files(self) -> str:
        files = self._collect_files(self.root_path)
        parts = []
        for file_path in files:
            relative_path = file_path.relative_to(self.root_path)
            try:
                content = file_path.read_text(encoding="utf-8")
            except (UnicodeDecodeError, PermissionError):
                continue
            parts.append(f'File: {relative_path}\n""""""\n{content}\n""""""')
        return "\n\n\n".join(parts)

    def generate_output(self) -> str:
        tree = self.generate_tree()
        files_content = self.concatenate_files()
        return f"{tree}\n\n\n{files_content}"


def add_to_shell_config() -> bool:
    shell_configs = {
        "zsh": Path.home() / ".zshrc",
        "bash": Path.home() / ".bashrc",
        "fish": Path.home() / ".config" / "fish" / "config.fish",
    }
    current_shell = os.environ.get("SHELL", "").split("/")[-1]
    config_file = shell_configs.get(current_shell, shell_configs["bash"])
    path_line = f'export PATH="$PATH:{SCRIPT_DIR}"\n'

    try:
        if config_file.exists():
            content = config_file.read_text()
            if str(SCRIPT_DIR) in content:
                print(f"Path {SCRIPT_DIR} is already in {config_file.name}")
                return True

        with open(config_file, "a") as f:
            f.write(f"\n# Added by codekonkat\n{path_line}")

        print(f"Added {SCRIPT_DIR} to {config_file.name}")
        print(f"Please run 'source {config_file}' or restart your terminal")
        return True
    except Exception as e:
        print(f"Error updating shell config: {e}")
        return False


def load_exclusion_patterns(exclusion_file: Path | None) -> list[str]:
    if exclusion_file is None:
        return []
    if not exclusion_file.exists():
        print(
            f"Warning: Exclusion file '{exclusion_file}' not found, proceeding without exclusions."
        )
        return []
    patterns = []
    for line in exclusion_file.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            patterns.append(line)
    return patterns


def main():
    parser = argparse.ArgumentParser(
        description="Codekonkat - Generate folder trees and concatenate code files",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  codekonkat ./my-project -o output.txt
  codekonkat ./src -e .codekonkatignore -o concat.txt
  codekonkat . --exclude-file ignore.txt --output result.txt
  codekonkat --install
        """,
    )
    parser.add_argument(
        "folder",
        type=Path,
        nargs="?",
        help="Path to the folder to process",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        help="Output file path",
    )
    parser.add_argument(
        "-e",
        "--exclude-file",
        type=Path,
        default=None,
        help="Path to exclusion file (gitignore format)",
    )
    parser.add_argument(
        "-i",
        "--install",
        action="store_true",
        help="Add script path to shell config",
    )
    parser.add_argument(
        "--version",
        action="version",
        version="%(prog)s 1.0.0",
    )

    args = parser.parse_args()

    try:
        if args.install:
            add_to_shell_config()
            return

        if not args.folder:
            parser.error("folder is required")
        if not args.output:
            parser.error("-o/--output is required")

        if not args.folder.exists():
            print(f"Error: Folder '{args.folder}' does not exist.")
            sys.exit(1)

        if not args.folder.is_dir():
            print(f"Error: '{args.folder}' is not a directory.")
            sys.exit(1)

        exclusion_patterns = load_exclusion_patterns(args.exclude_file)
        konkat = Codekonkat(args.folder, exclusion_patterns)
        output = konkat.generate_output()
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(output, encoding="utf-8")
        print(f"Output written to '{args.output}'")
    except KeyboardInterrupt:
        print("\nOperation cancelled.")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
