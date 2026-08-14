import os
import pytest
from jobpilot_resume.pdf_builder import PDFResumeBuilder

def test_pdf_builder_generation(tmp_path):
    output_pdf = os.path.join(tmp_path, "test_resume.pdf")

    resume_data = {
        "header": {
            "name": "Jane Candidate",
            "title": "Senior Java Backend Engineer",
            "email": "jane@example.com",
            "phone": "+919876543210",
            "location": "Mumbai"
        },
        "summary": "Experienced Java Developer building microservices.",
        "skills": ["Java 17", "Spring Boot", "SQL"],
        "experience": [
            {
                "role": "Java Engineer",
                "company": "Fintech Solutions",
                "period": "2024 - Present",
                "bullets": ["Designed payment APIs."]
            }
        ],
        "education": [
            {
                "degree": "B.Tech Computer Science",
                "institution": "Mumbai University",
                "year": "2024"
            }
        ]
    }

    pdf_path = PDFResumeBuilder.generate_pdf(resume_data, output_pdf)
    assert os.path.exists(pdf_path)
    assert os.path.getsize(pdf_path) > 1000 # Valid non-empty PDF file
