"""
Script de build pour créer un exécutable Ciacems-Papyrus autonome.
Utilise PyInstaller pour packager l'application.
"""

import os
import subprocess
import sys
from pathlib import Path

# Séparateur pour --add-data (; sur Windows, : sur Linux/Mac)
SEP = ";" if sys.platform == "win32" else ":"


def create_ico_if_needed():
    """Convertit logo.png en .ico pour l'icône Windows."""
    logo_path = Path("logo.png")
    ico_path = Path("assets") / "papyrus.ico"
    if not logo_path.exists():
        return None
    try:
        from PIL import Image
        img = Image.open(logo_path)
        ico_path.parent.mkdir(exist_ok=True)
        img.save(ico_path, format="ICO", sizes=[(256, 256), (128, 128), (64, 64), (32, 32)])
        print(f"   Icône créée : {ico_path}")
        return str(ico_path)
    except Exception as e:
        print(f"   ⚠️ Impossible de créer l'icône : {e}")
        return ico_path if ico_path.exists() else None


def build():
    script_dir = Path(__file__).parent
    os.chdir(script_dir)

    ico_path = create_ico_if_needed()

    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",
        "--windowed",
        "--name", "Ciacems-Papyrus",
        "--add-data", f"converter.py{SEP}.",
        "--add-data", f"logo.png{SEP}.",
        "--hidden-import", "customtkinter",
        "--hidden-import", "docx",
        "--hidden-import", "reportlab",
        "--collect-all", "customtkinter",
        "app.py",
    ]

    if ico_path:
        cmd.extend(["--icon", ico_path])

    print("🔨 Construction de l'exécutable Ciacems-Papyrus...")
    print(f"   Commande : {' '.join(cmd)}\n")

    result = subprocess.run(cmd)

    if result.returncode == 0:
        print("\n✅ Build terminé ! L'exécutable se trouve dans le dossier dist/")
    else:
        print("\n❌ Erreur lors du build.")
        sys.exit(1)


if __name__ == "__main__":
    build()