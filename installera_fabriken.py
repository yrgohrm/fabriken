# Installera Fabriken
#
# Öppna den här filen i Thonny och tryck F5 (eller den gröna Kör-knappen).
# Datorn måste vara ansluten till internet. Vänta tills det står KLART!
#
# Du behöver bara göra det en gång, och igen när du har fått en ny version av Fabriken.
# Du behöver inte förstå eller ändra något i koden.

import os
import subprocess
import sys
import tempfile
from pathlib import Path


def stopp(*rader):
    print("\nDET GICK INTE ATT INSTALLERA FABRIKEN\n")
    print("\n".join(rader))
    sys.exit(1)


def kor(*argument):
    """Kör ett kommando med samma Python som Thonny använder. Returnerar (gick det bra, utskrift)."""
    miljo = dict(os.environ, PYTHONIOENCODING="utf-8", PIP_DISABLE_PIP_VERSION_CHECK="1", PIP_NO_INPUT="1")
    r = subprocess.run([sys.executable, *argument], env=miljo, cwd=tempfile.gettempdir(),
                       stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       text=True, encoding="utf-8", errors="replace",
                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    return r.returncode == 0, r.stdout.strip()


def installera():
    if sys.version_info < (3, 10):
        stopp(f"Thonny använder Python {sys.version.split()[0]}, men Fabriken behöver 3.10 eller nyare.",
              "1. Installera den senaste versionen av Thonny från https://thonny.org",
              "2. Klicka på Python-versionen längst ner till höger i Thonny och välj Thonny's Python.",
              "3. Tryck F5 igen.")

    paket = sorted((Path(__file__).resolve().parent / "paket").glob("fabriken-*.whl"))
    if not paket:
        stopp('Hittar inte mappen "paket", som ska ligga bredvid den här filen.',
              "Packa upp HELA zip-filen (högerklicka och välj Extrahera alla) och öppna",
              "installera_fabriken.py i den uppackade mappen.")

    print("Installerar Fabriken. Det kan ta någon minut ...")
    argument = ["-m", "pip", "install", "--upgrade", "--progress-bar", "off"]
    if sys.prefix == sys.base_prefix:  # inte i en virtuell miljö
        argument.append("--user")
    gick_bra, utskrift = kor(*argument, str(paket[-1]))
    if not gick_bra:
        print(utskrift)
        stopp("Kontrollera att datorn är ansluten till internet och tryck F5 igen.",
              "Fungerar det ändå inte: ta en skärmbild av texten ovanför och visa läraren.")

    # Prova i en ny Python-process, precis som när en uppgift körs
    gick_bra, version = kor("-c", "import pygame, fabriken; print('VERSION', fabriken.__version__)")
    if not gick_bra:
        print(version)
        stopp("Fabriken installerades men går inte att starta.",
              "Ta en skärmbild av texten ovanför och visa läraren.")

    print(f"\nKLART! Fabriken {version.split()[-1]} är installerad.\n")
    print("Öppna nu filen 1-1_tand_lampan.py i mappen uppgifter och tryck F5.")


if __name__ == "__main__":
    installera()
