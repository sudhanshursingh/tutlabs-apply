import pytest
import io
import fitz
import docx
from jobpilot_resume.resume_parser import ResumeParser
from jobpilot_core.services.candidate_service import CandidateService

def create_sample_pdf_bytes() -> bytes:
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((50, 50), "John Doe\nEmail: john.doe@example.com\nPhone: +1-555-0199\n5 years of experience\nSkills: Java 17, Spring Boot, PostgreSQL, Kafka, AWS, Docker.")
    pdf_bytes = doc.write()
    doc.close()
    return pdf_bytes

def create_sample_docx_bytes() -> bytes:
    doc = docx.Document()
    doc.add_paragraph("Jane Smith")
    doc.add_paragraph("Email: jane.smith@example.com")
    doc.add_paragraph("Phone: +1-555-0200")
    doc.add_paragraph("4 years of experience as Software Engineer")
    doc.add_paragraph("Skills: Python, FastAPI, React, Redis, Docker.")
    stream = io.BytesIO()
    doc.save(stream)
    return stream.getvalue()

def test_resume_parser_pdf():
    pdf_bytes = create_sample_pdf_bytes()
    text = ResumeParser.extract_text_from_bytes(pdf_bytes, "resume.pdf")
    assert "John Doe" in text
    assert "Java 17" in text
    assert "john.doe@example.com" in text

def test_resume_parser_docx():
    docx_bytes = create_sample_docx_bytes()
    text = ResumeParser.extract_text_from_bytes(docx_bytes, "resume.docx")
    assert "Jane Smith" in text
    assert "FastAPI" in text

@pytest.mark.asyncio
async def test_candidate_service_parse_and_import():
    from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
    from jobpilot_core.db.database import Base

    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async_session = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_session() as db_session:
        pdf_bytes = create_sample_pdf_bytes()
        result = await CandidateService.parse_and_import_resume_file(
            db_session, candidate_id="cand_test_upload", file_bytes=pdf_bytes, filename="john_resume.pdf"
        )
        profile = result["profile"]
        facts = result["facts"]

        assert profile.id == "cand_test_upload"
        assert profile.email == "john.doe@example.com"
        assert len(facts) > 0
        skill_values = [f.value for f in facts if f.category == "skill"]
        assert "Java 17" in skill_values
        assert "Spring Boot" in skill_values

