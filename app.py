"""
Ciacems-Papyrus - Application de conversion de documents vers PDF
Interface graphique moderne avec CustomTkinter
"""

import sys
import threading
from pathlib import Path
from tkinter import filedialog, messagebox, PhotoImage
import customtkinter as ctk

from converter import PapyrusConverter


# ── Configuration du thème ──────────────────────────────────────────
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# Charte graphique Ciacems-Papyrus
COLORS = {
    "bg_dark": "#0f172a",
    "bg_card": "#1e293b",
    "accent": "#007CB9",
    "accent_hover": "#005a8f",
    "accent_gold": "#E09B17",
    "accent_amber": "#F59E0B",
    "success": "#10B981",
    "success_hover": "#059669",
    "error": "#EF4444",
    "text": "#FDFEFF",
    "text_dim": "#94a3b8",
    "border": "#334155",
}


class PapyrusApp(ctk.CTk):
    """Application principale Papyrus."""

    def __init__(self):
        super().__init__()

        self.converter = PapyrusConverter()
        self.files_to_convert: list[str] = []
        self.output_directory: str = ""

        # ── Fenêtre ─────────────────────────────────────────────────
        self.title("Ciacems-Papyrus — Convertisseur PDF")
        self.geometry("850x680")
        self.minsize(750, 580)
        self.configure(fg_color=COLORS["bg_dark"])

        # Icône de l'application
        self._set_icon()

        self._build_ui()

    # ================================================================
    #  CONSTRUCTION DE L'INTERFACE
    # ================================================================

    def _set_icon(self):
        """Définit l'icône de l'application."""
        try:
            base = getattr(sys, "_MEIPASS", Path(__file__).parent)
            logo_path = Path(base) / "logo.png"
            if logo_path.exists():
                self.iconphoto(True, PhotoImage(file=str(logo_path)))
        except Exception:
            pass

    def _build_ui(self):
        """Construit l'ensemble de l'interface."""

        # ── En-tête ─────────────────────────────────────────────────
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=(25, 5))

        ctk.CTkLabel(
            header,
            text="Ciacems-Papyrus",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color=COLORS["accent"],
        ).pack(side="left")

        ctk.CTkLabel(
            header,
            text="Convertisseur TXT / DOCX → PDF",
            font=ctk.CTkFont(size=14),
            text_color=COLORS["text_dim"],
        ).pack(side="left", padx=15, pady=(8, 0))

        # Mode clair / sombre
        self.theme_switch = ctk.CTkSwitch(
            header,
            text="🌙",
            command=self._toggle_theme,
            width=40,
            onvalue="dark",
            offvalue="light",
        )
        self.theme_switch.pack(side="right")
        self.theme_switch.select()

        # ── Zone de sélection des fichiers ──────────────────────────
        file_frame = ctk.CTkFrame(self, fg_color=COLORS["bg_card"],
                                  corner_radius=12, border_width=1,
                                  border_color=COLORS["border"])
        file_frame.pack(fill="both", expand=True, padx=30, pady=10)

        btn_bar = ctk.CTkFrame(file_frame, fg_color="transparent")
        btn_bar.pack(fill="x", padx=15, pady=(15, 5))

        ctk.CTkButton(
            btn_bar, text="➕  Ajouter des fichiers",
            command=self._add_files,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            corner_radius=8,
            height=36,
            font=ctk.CTkFont(size=13, weight="bold"),
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            btn_bar, text="🗑  Vider la liste",
            command=self._clear_files,
            fg_color="transparent",
            border_width=1,
            border_color=COLORS["accent"],
            text_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            corner_radius=8,
            height=36,
            font=ctk.CTkFont(size=13),
        ).pack(side="left")

        self.file_count_label = ctk.CTkLabel(
            btn_bar, text="Aucun fichier sélectionné",
            text_color=COLORS["text_dim"],
            font=ctk.CTkFont(size=12),
        )
        self.file_count_label.pack(side="right")

        # Liste des fichiers (Textbox)
        self.file_list = ctk.CTkTextbox(
            file_frame,
            fg_color=COLORS["bg_dark"],
            text_color=COLORS["text"],
            corner_radius=8,
            font=ctk.CTkFont(family="Consolas", size=12),
            state="disabled",
            height=180,
        )
        self.file_list.pack(fill="both", expand=True, padx=15, pady=(5, 15))

        # ── Dossier de sortie (obligatoire) ──────────────────────────
        output_frame = ctk.CTkFrame(self, fg_color=COLORS["bg_card"],
                                    corner_radius=12, border_width=2,
                                    border_color=COLORS["accent_gold"])
        output_frame.pack(fill="x", padx=30, pady=10)

        output_inner = ctk.CTkFrame(output_frame, fg_color="transparent")
        output_inner.pack(fill="x", padx=15, pady=14)

        ctk.CTkLabel(
            output_inner, text="📁  Dossier de destination des PDF :",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=COLORS["accent_gold"],
        ).pack(side="left")

        ctk.CTkButton(
            output_inner, text="Choisir le dossier…",
            command=self._choose_output,
            width=160, height=34,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            corner_radius=8,
            font=ctk.CTkFont(size=13, weight="bold"),
        ).pack(side="right")

        self.output_label = ctk.CTkLabel(
            output_inner,
            text="⚠️ Sélectionnez un dossier avant de convertir",
            text_color=COLORS["accent_amber"],
            font=ctk.CTkFont(size=12),
        )
        self.output_label.pack(side="right", padx=12)

        # ── Barre de progression + bouton Convertir ─────────────────
        bottom = ctk.CTkFrame(self, fg_color="transparent")
        bottom.pack(fill="x", padx=30, pady=(10, 20))

        self.progress_bar = ctk.CTkProgressBar(
            bottom,
            progress_color=COLORS["success"],
            fg_color=COLORS["bg_card"],
            height=8,
            corner_radius=4,
        )
        self.progress_bar.pack(fill="x", pady=(0, 8))
        self.progress_bar.set(0)

        self.status_label = ctk.CTkLabel(
            bottom, text="Prêt.",
            text_color=COLORS["text_dim"],
            font=ctk.CTkFont(size=11),
        )
        self.status_label.pack(side="left")

        self.convert_btn = ctk.CTkButton(
            bottom, text="🚀  Convertir en PDF",
            command=self._start_conversion,
            fg_color=COLORS["success"],
            hover_color=COLORS["success_hover"],
            corner_radius=10,
            height=42,
            width=200,
            font=ctk.CTkFont(size=15, weight="bold"),
        )
        self.convert_btn.pack(side="right")

    # ================================================================
    #  ACTIONS
    # ================================================================

    def _toggle_theme(self):
        mode = self.theme_switch.get()
        ctk.set_appearance_mode(mode)

    def _add_files(self):
        filetypes = [
            ("Documents supportés", "*.txt *.docx"),
            ("Fichiers texte", "*.txt"),
            ("Documents Word", "*.docx"),
            ("Tous les fichiers", "*.*"),
        ]
        paths = filedialog.askopenfilenames(
            title="Sélectionnez les fichiers à convertir",
            filetypes=filetypes,
        )
        if paths:
            for p in paths:
                if p not in self.files_to_convert:
                    self.files_to_convert.append(p)
            self._refresh_file_list()

    def _clear_files(self):
        self.files_to_convert.clear()
        self._refresh_file_list()

    def _refresh_file_list(self):
        self.file_list.configure(state="normal")
        self.file_list.delete("1.0", "end")
        for i, f in enumerate(self.files_to_convert, 1):
            name = Path(f).name
            ext = Path(f).suffix.upper().replace('.', '')
            self.file_list.insert("end", f"  {i}.  [{ext}]  {name}\n")
        self.file_list.configure(state="disabled")
        count = len(self.files_to_convert)
        self.file_count_label.configure(
            text=f"{count} fichier(s) sélectionné(s)" if count else "Aucun fichier sélectionné"
        )

    def _choose_output(self):
        """Ouvre le sélecteur de dossier pour choisir la destination des PDF."""
        directory = filedialog.askdirectory(
            title="Choisir le dossier de destination des fichiers PDF",
            mustexist=True,
        )
        if directory:
            self.output_directory = directory
            display = directory if len(directory) < 55 else f"…{directory[-52:]}"
            self.output_label.configure(
                text=display,
                text_color=COLORS["success"],
            )

    def _start_conversion(self):
        if not self.files_to_convert:
            messagebox.showwarning(
                "Ciacems-Papyrus",
                "Ajoutez au moins un fichier à convertir !",
            )
            return

        if not self.output_directory:
            messagebox.showwarning(
                "Ciacems-Papyrus",
                "Veuillez d'abord choisir le dossier de destination des PDF "
                "en cliquant sur « Choisir le dossier… ».",
            )
            return

        self.convert_btn.configure(state="disabled", text="⏳  Conversion…")
        self.progress_bar.set(0)

        thread = threading.Thread(target=self._run_conversion, daemon=True)
        thread.start()

    def _run_conversion(self):
        total = len(self.files_to_convert)
        success_count = 0
        errors = []

        for idx, filepath in enumerate(self.files_to_convert):
            input_path = Path(filepath)
            out_dir = self.output_directory
            output_path = Path(out_dir) / f"{input_path.stem}.pdf"

            # Éviter d'écraser
            counter = 1
            while output_path.exists():
                output_path = Path(out_dir) / f"{input_path.stem}_{counter}.pdf"
                counter += 1

            def progress_cb(pct, msg):
                overall = (idx + pct) / total
                self.after(0, self._update_progress, overall,
                           f"[{idx+1}/{total}] {input_path.name} — {msg}")

            try:
                self.converter.convert(str(input_path), str(output_path), progress_cb)
                success_count += 1
            except Exception as e:
                errors.append(f"{input_path.name} : {e}")

        self.after(0, self._conversion_done, success_count, total, errors)

    def _update_progress(self, value: float, message: str):
        self.progress_bar.set(value)
        self.status_label.configure(text=message)

    def _conversion_done(self, success: int, total: int, errors: list):
        self.convert_btn.configure(state="normal", text="🚀  Convertir en PDF")
        self.progress_bar.set(1.0 if not errors else success / total)

        if errors:
            err_msg = "\n".join(errors)
            self.status_label.configure(
                text=f"✅ {success}/{total} converti(s) — ⚠️ {len(errors)} erreur(s)",
                text_color=COLORS["accent_amber"],
            )
            messagebox.showwarning(
                "Ciacems-Papyrus — Erreurs",
                f"{success}/{total} fichier(s) converti(s).\n\nErreurs :\n{err_msg}",
            )
        else:
            self.status_label.configure(
                text=f"✅  {success}/{total} fichier(s) converti(s) avec succès !",
                text_color=COLORS["success"],
            )
            messagebox.showinfo(
                "Ciacems-Papyrus",
                f"🎉 {success} fichier(s) converti(s) en PDF avec succès !",
            )


# ════════════════════════════════════════════════════════════════════
#  POINT D'ENTRÉE
# ════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    app = PapyrusApp()
    app.mainloop()