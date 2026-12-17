#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
PYTHON_BIN="${PYTHON_BIN:-python3.12}"
OUTPUT_ZIP="$SCRIPT_DIR/payout.zip"

if ! command -v "$PYTHON_BIN" >/dev/null 2>&1; then
    printf 'Python 3.12 is required to package the Lambda (or set PYTHON_BIN).\n' >&2
    exit 1
fi

WORK_DIR="$(mktemp -d)"
trap 'rm -rf "$WORK_DIR"' EXIT
PACKAGE_DIR="$WORK_DIR/package"
mkdir -p "$PACKAGE_DIR" "$PACKAGE_DIR/ingestion"

cp "$SCRIPT_DIR/main.py" "$PACKAGE_DIR/main.py"
cp "$SCRIPT_DIR/../ingestion/main.py" "$PACKAGE_DIR/ingestion/main.py"

"$PYTHON_BIN" - "$PACKAGE_DIR" "$WORK_DIR/payout.zip" <<'PY'
from pathlib import Path
import sys
from zipfile import ZIP_DEFLATED, ZipFile

package_dir = Path(sys.argv[1])
zip_path = Path(sys.argv[2])
with ZipFile(zip_path, "w", ZIP_DEFLATED) as archive:
    for path in sorted(package_dir.rglob("*")):
        if path.is_file() and "__pycache__" not in path.parts:
            archive.write(path, path.relative_to(package_dir).as_posix())
PY

mv "$WORK_DIR/payout.zip" "$OUTPUT_ZIP"
printf 'Created %s\n' "$OUTPUT_ZIP"
