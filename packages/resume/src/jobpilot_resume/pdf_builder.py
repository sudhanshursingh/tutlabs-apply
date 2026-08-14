import fitz  # PyMuPDF
import os
from typing import Dict, Any

class PDFResumeBuilder:
    """Renders high-fidelity ATS-friendly single-page PDF resumes using PyMuPDF."""

    @classmethod
    def generate_pdf(cls, resume_data: Dict[str, Any], output_path: str) -> str:
        """
        Builds an ATS-compliant PDF resume document and saves to output_path.
        Returns: output_path string
        """
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        doc = fitz.open()
        page = doc.new_page(width=595, height=842) # A4 size in points (72 dpi)

        # Margins & Font setup
        left = 40
        top = 40
        y = top
        line_height = 14

        header = resume_data.get("header", {})
        name = header.get("name", "Candidate Name")
        title = header.get("title", "Software Engineer")
        contact = f"{header.get('email', '')} | {header.get('phone', '')} | {header.get('location', '')}"

        # 1. Render Header (Name & Contact)
        page.insert_text((left, y), name, fontsize=18, fontname="helv", color=(0.0, 0.3, 0.6))
        y += 20
        page.insert_text((left, y), title.upper(), fontsize=11, fontname="helv", color=(0.3, 0.3, 0.3))
        y += 16
        page.insert_text((left, y), contact, fontsize=9, fontname="helv", color=(0.4, 0.4, 0.4))
        y += 24

        # Divider line
        page.draw_line(fitz.Point(left, y), fitz.Point(555, y), color=(0.7, 0.7, 0.7), width=0.8)
        y += 18

        # 2. Render Professional Summary Section
        page.insert_text((left, y), "PROFESSIONAL SUMMARY", fontsize=11, fontname="helv", color=(0.0, 0.3, 0.6))
        y += 16
        summary = resume_data.get("summary", "")
        # Wrap summary text
        rect = fitz.Rect(left, y, 555, y + 40)
        page.insert_textbox(rect, summary, fontsize=9.5, fontname="helv", color=(0.2, 0.2, 0.2))
        y += 35

        # 3. Render Technical Skills Section
        page.insert_text((left, y), "TECHNICAL SKILLS", fontsize=11, fontname="helv", color=(0.0, 0.3, 0.6))
        y += 16
        skills_str = ", ".join(resume_data.get("skills", []))
        page.insert_text((left, y), f"Core Competencies: {skills_str}", fontsize=9.5, fontname="helv", color=(0.2, 0.2, 0.2))
        y += 25

        # 4. Render Professional Experience Section
        page.insert_text((left, y), "PROFESSIONAL EXPERIENCE", fontsize=11, fontname="helv", color=(0.0, 0.3, 0.6))
        y += 18

        for exp in resume_data.get("experience", []):
            role_header = f"{exp.get('role')} — {exp.get('company')} ({exp.get('period')})"
            page.insert_text((left, y), role_header, fontsize=10, fontname="helv", color=(0.1, 0.1, 0.1))
            y += 16
            for bullet in exp.get("bullets", []):
                bullet_text = f"•  {bullet}"
                page.insert_text((left + 10, y), bullet_text, fontsize=9, fontname="helv", color=(0.2, 0.2, 0.2))
                y += 14

        y += 10
        # 5. Render Education Section
        page.insert_text((left, y), "EDUCATION", fontsize=11, fontname="helv", color=(0.0, 0.3, 0.6))
        y += 16
        for edu in resume_data.get("education", []):
            edu_str = f"{edu.get('degree')} — {edu.get('institution')} ({edu.get('year')})"
            page.insert_text((left, y), edu_str, fontsize=9.5, fontname="helv", color=(0.2, 0.2, 0.2))
            y += 14

        doc.save(output_path)
        doc.close()
        return output_path
