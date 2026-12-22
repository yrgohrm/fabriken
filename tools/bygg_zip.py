"""Bygger zip-filen som eleverna laddar ner från lärplattformen.

Kör från mappen fabriken:   python tools/bygg_zip.py
Resultat:                   dist/Fabriken-<version>.zip

Zip-filen innehåller installera_fabriken.py, LAS_MIG.txt, LICENSE.txt, uppgifter/ och
paket/ (Fabriken som wheel-fil).
Lösningarna (losningar/) följer INTE med.
"""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from fabriken import __version__  # noqa: E402


def main():
    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    name = f"Fabriken-{__version__}"
    with tempfile.TemporaryDirectory() as tmp:
        target = Path(tmp) / name
        (target / "paket").mkdir(parents=True)
        # Gamla byggfiler kan innehålla nivåer som bytt namn – de ska inte följa med
        shutil.rmtree(ROOT / "build", ignore_errors=True)
        subprocess.run([sys.executable, "-m", "pip", "wheel", str(ROOT), "--no-deps", "-q",
                        "-w", str(target / "paket")], check=True)
        shutil.copy(ROOT / "installera_fabriken.py", target)
        shutil.copy(ROOT / "LAS_MIG.txt", target)
        shutil.copy(ROOT / "LICENSE", target / "LICENSE.txt")  # .txt så att den öppnas med dubbelklick i Windows
        shutil.copytree(ROOT / "uppgifter", target / "uppgifter",
                        ignore=shutil.ignore_patterns("__pycache__"))
        # Ingen mapp överst i zip-filen: "Extrahera alla" i Windows skapar redan en med samma namn
        archive = shutil.make_archive(str(dist / name), "zip", target)
    print(f"Klar: {archive}")


if __name__ == "__main__":
    main()
