import os
import subprocess
import sys
import venv
from pathlib import Path


def main():
    if sys.version_info < (3, 11):
        raise SystemExit("gfbf için Python 3.11 veya üzeri gerekli.")

    root = Path(__file__).resolve().parent
    environment = root / ".venv"
    venv.create(environment, with_pip=True)
    python = environment / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    wheels = sorted((root / "dist").glob("gfbf-*.whl"))
    if len(wheels) > 1:
        raise SystemExit("dist/ içinde yalnızca bir gfbf wheel dosyası olmalı.")

    subprocess.run(
        [str(python), "-m", "pip", "install", str(wheels[0] if wheels else root)],
        check=True,
    )
    print("just offer ice cream", flush=True)


if __name__ == "__main__":
    main()
