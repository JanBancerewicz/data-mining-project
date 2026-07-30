#!/usr/bin/env python3
"""Strip outputs from staged Jupyter notebooks (clear each output: [*])."""

import json
import subprocess
import sys


def strip_outputs(path: str) -> bool:
    with open(path, encoding='utf-8') as f:
        nb = json.load(f)

    changed = False
    for cell in nb.get("cells", []):
        if cell.get("cell_type") == "code":
            if cell.get("outputs") or cell.get("execution_count") is not None:
                cell["outputs"] = []
                cell["execution_count"] = None
                changed = True

    if changed:
        with open(path, "w", encoding='utf-8') as f:
            json.dump(nb, f, indent=1, ensure_ascii=False)
            f.write("\n")
        subprocess.run(["git", "add", path], check=True)
        print(f"stripped: {path}")

    return changed


def main() -> None:
    result = subprocess.run(
        ["git", "diff", "--cached", "--name-only", "--diff-filter=ACM"],
        capture_output=True,
        text=True,
        check=True,
    )
    notebooks = [p for p in result.stdout.splitlines() if p.endswith(".ipynb")]

    for path in notebooks:
        strip_outputs(path)


if __name__ == "__main__":
    main()
    sys.exit(0)
