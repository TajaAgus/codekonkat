# Codekonkat

A CLI tool that generates ASCII folder trees and concatenates all code/text files into a single output file. Supports gitignore-style exclusion patterns.

## Installation

### Method 1: Quick Install (Recommended)

```bash
git clone <repository-url>
cd codekonkat
pip install pathspec
./codekonkat --install
```

The `--install` command will add the script directory to your shell's PATH (supports zsh, bash, and fish). After installation, restart your terminal or run `source ~/.zshrc`.

Then use from anywhere:

```bash
codekonkat ./my-project -o output.txt
```

### Method 2: pip install

```bash
pip install .
```

This installs `codekonkat` as a system command.

## Usage

### Basic Command

```bash
codekonkat <folder> -o <output-file>
```

### With Exclusion File

```bash
codekonkat <folder> -e <exclusion-file> -o <output-file>
```

### Options

| Option | Description |
|--------|-------------|
| `folder` | Path to the folder to process |
| `-o, --output` | Output file path (required) |
| `-e, --exclude-file` | Path to exclusion file with gitignore patterns |
| `-i, --install` | Add script path to shell config |
| `--version` | Show version |
| `-h, --help` | Show help message |

### Examples

```bash
# Process current directory
codekonkat . -o output.txt

# Process a specific project
codekonkat ./my-project -o concat.txt

# With exclusion file
codekonkat ./src -e .codekonkatignore -o result.txt

# Add to PATH (run once after cloning)
./codekonkat --install
```

## Exclusion File Format

The exclusion file uses gitignore syntax:

```gitignore
# Directories
node_modules/
__pycache__/
.git/
.venv/
dist/
build/

# Files
*.pyc
*.log
*.lock
.env
.DS_Store

# Specific paths
docs/generated/
```

### Example `.codekonkatignore`

```gitignore
# Version control
.git/

# Dependencies
node_modules/
.venv/
venv/

# Build artifacts
dist/
build/
*.egg-info/
__pycache__/

# IDE
.idea/
.vscode/

# Binary/generated files
*.pyc
*.pyo
*.so
*.dll
*.exe
*.bin
*.jpg
*.png
*.gif
*.pdf
*.zip
*.tar.gz

# Environment
.env
.env.local

# OS
.DS_Store
Thumbs.db
```

## Output Format

The output file contains:

1. **ASCII Tree** - Visual representation of the folder structure
2. **Concatenated Files** - All text files with their relative paths

### Example Output

```
my-project
├── src
│   ├── main.py
│   └── utils.py
├── tests
│   └── test_main.py
└── README.md


File: README.md
""""""
# My Project

A sample project.
""""""


File: src/main.py
""""""
def main():
    print("Hello!")
""""""


File: src/utils.py
""""""
def helper():
    return True
""""""


File: tests/test_main.py
""""""
def test_main():
    assert True
""""""
```

## Notes

- Binary files are automatically skipped
- Files that cannot be read (permission errors) are skipped
- Empty directories are shown in the tree but contribute no file content
- The tool uses UTF-8 encoding for reading and writing files
