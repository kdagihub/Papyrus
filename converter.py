"""
Papyrus - Module de conversion TXT/DOCX vers PDF
Utilise reportlab pour une génération PDF robuste et professionnelle.
"""

import os
from pathlib import Path
from docx import Document
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib.colors import HexColor
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
)
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


class PapyrusConverter:
    """Convertisseur de fichiers TXT et DOCX vers PDF."""

    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()

    def _setup_custom_styles(self):
        """Configure des styles PDF personnalisés."""
        self.styles.add(ParagraphStyle(
            name='PapyrusBody',
            parent=self.styles['Normal'],
            fontSize=11,
            leading=16,
            alignment=TA_JUSTIFY,
            spaceAfter=8,
        ))
        self.styles.add(ParagraphStyle(
            name='PapyrusHeading1',
            parent=self.styles['Heading1'],
            fontSize=18,
            leading=24,
            textColor=HexColor('#2B2D42'),
            spaceAfter=12,
        ))
        self.styles.add(ParagraphStyle(
            name='PapyrusHeading2',
            parent=self.styles['Heading2'],
            fontSize=14,
            leading=20,
            textColor=HexColor('#8D99AE'),
            spaceAfter=10,
        ))

    def convert(self, input_path: str, output_path: str,
                progress_callback=None) -> str:
        """
        Convertit un fichier TXT ou DOCX en PDF.

        Args:
            input_path: Chemin du fichier source
            output_path: Chemin du fichier PDF de sortie
            progress_callback: Fonction callback(pourcentage, message)

        Returns:
            Chemin du fichier PDF généré

        Raises:
            ValueError: Si le format n'est pas supporté
            FileNotFoundError: Si le fichier source n'existe pas
        """
        input_path = Path(input_path)
        output_path = Path(output_path)

        if not input_path.exists():
            raise FileNotFoundError(f"Fichier introuvable : {input_path}")

        ext = input_path.suffix.lower()

        if ext == '.txt':
            return self._convert_txt(input_path, output_path, progress_callback)
        elif ext == '.docx':
            return self._convert_docx(input_path, output_path, progress_callback)
        else:
            raise ValueError(f"Format non supporté : {ext}")

    def _convert_txt(self, input_path: Path, output_path: Path,
                     progress_callback=None) -> str:
        """Convertit un fichier TXT en PDF."""
        if progress_callback:
            progress_callback(0.1, "Lecture du fichier texte...")

        with open(input_path, 'r', encoding='utf-8', errors='replace') as f:
            content = f.read()

        lines = content.split('\n')
        total_lines = len(lines)

        if progress_callback:
            progress_callback(0.3, "Création du PDF...")

        doc = SimpleDocTemplate(
            str(output_path),
            pagesize=A4,
            rightMargin=2 * cm,
            leftMargin=2 * cm,
            topMargin=2.5 * cm,
            bottomMargin=2.5 * cm,
        )

        story = []
        # Titre du document = nom du fichier
        title = input_path.stem
        story.append(Paragraph(title, self.styles['PapyrusHeading1']))
        story.append(Spacer(1, 12))

        for i, line in enumerate(lines):
            if line.strip() == '':
                story.append(Spacer(1, 6))
            else:
                # Échapper les caractères spéciaux XML
                safe_line = self._escape_xml(line)
                story.append(Paragraph(safe_line, self.styles['PapyrusBody']))

            if progress_callback and total_lines > 0:
                progress = 0.3 + (0.6 * (i + 1) / total_lines)
                progress_callback(progress, f"Traitement ligne {i+1}/{total_lines}")

        if progress_callback:
            progress_callback(0.95, "Génération du PDF...")

        doc.build(story)

        if progress_callback:
            progress_callback(1.0, "Conversion terminée !")

        return str(output_path)

    def _convert_docx(self, input_path: Path, output_path: Path,
                      progress_callback=None) -> str:
        """Convertit un fichier DOCX en PDF avec mise en forme."""
        if progress_callback:
            progress_callback(0.1, "Lecture du document Word...")

        docx = Document(str(input_path))
        total_paragraphs = len(docx.paragraphs)

        if progress_callback:
            progress_callback(0.25, "Analyse de la structure...")

        doc = SimpleDocTemplate(
            str(output_path),
            pagesize=A4,
            rightMargin=2 * cm,
            leftMargin=2 * cm,
            topMargin=2.5 * cm,
            bottomMargin=2.5 * cm,
        )

        story = []

        for i, para in enumerate(docx.paragraphs):
            text = para.text.strip()
            if not text:
                story.append(Spacer(1, 6))
                continue

            safe_text = self._escape_xml(text)

            # Détecter le style du paragraphe
            style_name = para.style.name.lower() if para.style else ''

            if 'heading 1' in style_name or 'titre 1' in style_name:
                story.append(Paragraph(safe_text, self.styles['PapyrusHeading1']))
            elif 'heading 2' in style_name or 'titre 2' in style_name:
                story.append(Paragraph(safe_text, self.styles['PapyrusHeading2']))
            elif 'heading' in style_name or 'titre' in style_name:
                story.append(Paragraph(safe_text, self.styles['Heading3']))
            else:
                # Appliquer le gras/italique au niveau des runs
                formatted = self._format_runs(para)
                story.append(Paragraph(formatted, self.styles['PapyrusBody']))

            if progress_callback and total_paragraphs > 0:
                progress = 0.25 + (0.65 * (i + 1) / total_paragraphs)
                progress_callback(progress, f"Paragraphe {i+1}/{total_paragraphs}")

        if progress_callback:
            progress_callback(0.95, "Génération du PDF...")

        doc.build(story)

        if progress_callback:
            progress_callback(1.0, "Conversion terminée !")

        return str(output_path)

    def _format_runs(self, paragraph) -> str:
        """Formate les runs d'un paragraphe DOCX en balises ReportLab."""
        parts = []
        for run in paragraph.runs:
            text = self._escape_xml(run.text)
            if not text:
                continue
            if run.bold and run.italic:
                text = f"<b><i>{text}</i></b>"
            elif run.bold:
                text = f"<b>{text}</b>"
            elif run.italic:
                text = f"<i>{text}</i>"
            if run.underline:
                text = f"<u>{text}</u>"
            parts.append(text)
        return ''.join(parts) if parts else self._escape_xml(paragraph.text)

    @staticmethod
    def _escape_xml(text: str) -> str:
        """Échappe les caractères spéciaux pour XML/ReportLab."""
        text = text.replace('&', '&amp;')
        text = text.replace('<', '&lt;')
        text = text.replace('>', '&gt;')
        text = text.replace('"', '&quot;')
        return text

    @staticmethod
    def get_supported_formats() -> list:
        """Retourne la liste des extensions supportées."""
        return ['.txt', '.docx']