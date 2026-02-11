"""
Script de build pour créer un exécutable Papyrus autonome.
Utilise PyInstaller pour packager l'application.
"""

import subprocess
import sys

def build():
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",
        "--windowed",
        "--name", "Papyrus",
        "--add-data", "converter.py;.",
        # "--icon", "assets/icon.ico",  # Décommente si tu as une icône
        "--hidden-import", "customtkinter",
        "--hidden-import", "docx",
        "--hidden-import", "reportlab",
        "--collect-all", "customtkinter",
        "app.py",
    ]

    print("🔨 Construction de l'exécutable Papyrus...")
    print(f"   Commande : {' '.join(cmd)}\n")

    result = subprocess.run(cmd)

    if result.returncode == 0:
        print("\n✅ Build terminé ! L'exécutable se trouve dans le dossier dist/")
    else:
        print("\n❌ Erreur lors du build.")
        sys.exit(1)


if __name__ == "__main__":
    build()