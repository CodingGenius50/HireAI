from io import BytesIO
from xml.sax.saxutils import escape
from django.http import HttpResponse
from django.core.files.base import ContentFile

from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import (
    MultiPartParser,
    FormParser,
    JSONParser,
)
from rest_framework.response import Response

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.styles import (
    getSampleStyleSheet,
    ParagraphStyle,
)
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.lib.units import mm

from .models import CV
from .serializers import CVSerializer
from .utils import (
    extract_text_from_pdf,
    extract_text_from_docx,
)
from .ai_service import (
    analyze_cv,
    score_cv,
    match_cv_with_job,
)


# =========================================================
# CV CREATE / UPDATE / GET
# =========================================================

class CVView(generics.RetrieveUpdateAPIView):
    serializer_class = CVSerializer
    permission_classes = [IsAuthenticated]

    parser_classes = [
        MultiPartParser,
        FormParser,
        JSONParser,
    ]

    def get_object(self):
        cv, created = CV.objects.get_or_create(
            user=self.request.user
        )

        return cv


# =========================================================
# CV TEXT EXTRACTION
# =========================================================

class CVTextExtractView(generics.RetrieveAPIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):

        cv, created = CV.objects.get_or_create(
            user=request.user
        )

        if not cv.file:
            return Response(
                {"error": "No CV uploaded."},
                status=400
            )

        filename = cv.file.name.lower()

        if filename.endswith(".pdf"):

            text = extract_text_from_pdf(cv.file)

        elif filename.endswith(".docx"):

            text = extract_text_from_docx(cv.file)

        else:

            return Response(
                {
                    "error":
                    "Only PDF and DOCX are supported."
                },
                status=400
            )

        return Response({
            "filename": cv.file.name,
            "text": text
        })


# =========================================================
# AI CV ANALYSIS
# =========================================================

class CVAnalyzeView(generics.RetrieveAPIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):

        cv, created = CV.objects.get_or_create(
            user=request.user
        )

        if not cv.file:
            return Response(
                {"error": "No CV uploaded."},
                status=400
            )

        filename = cv.file.name.lower()

        if filename.endswith(".pdf"):

            text = extract_text_from_pdf(cv.file)

        elif filename.endswith(".docx"):

            text = extract_text_from_docx(cv.file)

        else:

            return Response(
                {
                    "error":
                    "Only PDF and DOCX are supported."
                },
                status=400
            )

        analysis = analyze_cv(text)

        return Response({
            "filename": cv.file.name,
            "analysis": analysis
        })


# =========================================================
# AI CV SCORE
# =========================================================

class CVScoreView(generics.RetrieveAPIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):

        cv, created = CV.objects.get_or_create(
            user=request.user
        )

        if not cv.file:
            return Response(
                {"error": "No CV uploaded."},
                status=400
            )

        filename = cv.file.name.lower()

        if filename.endswith(".pdf"):

            text = extract_text_from_pdf(cv.file)

        elif filename.endswith(".docx"):

            text = extract_text_from_docx(cv.file)

        else:

            return Response(
                {
                    "error":
                    "Only PDF and DOCX are supported."
                },
                status=400
            )

        score = score_cv(text)

        return Response({
            "filename": cv.file.name,
            "score": score
        })


# =========================================================
# AI CV + JOB MATCH
# =========================================================

class CVJobMatchView(generics.RetrieveAPIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):

        cv, created = CV.objects.get_or_create(
            user=request.user
        )

        if not cv.file:
            return Response(
                {"error": "No CV uploaded."},
                status=400
            )

        job_id = request.query_params.get("job_id")

        if not job_id:
            return Response(
                {
                    "error":
                    "job_id is required."
                },
                status=400
            )

        from jobs.models import Job

        try:

            job = Job.objects.get(
                id=job_id
            )

        except Job.DoesNotExist:

            return Response(
                {
                    "error":
                    "Job not found."
                },
                status=404
            )

        filename = cv.file.name.lower()

        if filename.endswith(".pdf"):

            text = extract_text_from_pdf(cv.file)

        elif filename.endswith(".docx"):

            text = extract_text_from_docx(cv.file)

        else:

            return Response(
                {
                    "error":
                    "Only PDF and DOCX are supported."
                },
                status=400
            )

        result = match_cv_with_job(
            text,
            job.title,
            job.description,
            job.skills
        )

        return Response({
            "job_id": job.id,
            "job_title": job.title,
            "match": result
        })


# =========================================================
# PROFESSIONAL CV PDF
# =========================================================





class CVGeneratePDFView(generics.RetrieveAPIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):
        cv, _ = CV.objects.get_or_create(user=request.user)

        if not cv.name or not cv.email or not cv.education:
            return Response(
                {
                    "error": (
                        "Please complete your name, email, "
                        "and education before downloading your CV."
                    )
                },
                status=400,
            )

        buffer = BytesIO()

        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=18 * mm,
            leftMargin=18 * mm,
            topMargin=15 * mm,
            bottomMargin=15 * mm,
        )

        navy = colors.HexColor("#123B73")
        blue = colors.HexColor("#2563EB")
        dark = colors.HexColor("#1F2937")
        gray = colors.HexColor("#6B7280")
        light_gray = colors.HexColor("#E5E7EB")

        styles = getSampleStyleSheet()

        name_style = ParagraphStyle(
            "UniversalCVName",
            parent=styles["Title"],
            fontName="Helvetica-Bold",
            fontSize=23,
            leading=28,
            alignment=TA_CENTER,
            textColor=navy,
            spaceAfter=5,
        )

        subtitle_style = ParagraphStyle(
            "UniversalCVSubtitle",
            parent=styles["Normal"],
            fontSize=10,
            leading=14,
            alignment=TA_CENTER,
            textColor=blue,
            spaceAfter=5,
        )

        contact_style = ParagraphStyle(
            "UniversalCVContact",
            parent=styles["Normal"],
            fontSize=8.5,
            leading=12,
            alignment=TA_CENTER,
            textColor=gray,
            spaceAfter=12,
        )

        heading_style = ParagraphStyle(
            "UniversalCVHeading",
            parent=styles["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=11,
            leading=14,
            textColor=navy,
            spaceBefore=9,
            spaceAfter=5,
        )

        body_style = ParagraphStyle(
            "UniversalCVBody",
            parent=styles["BodyText"],
            fontName="Helvetica",
            fontSize=9.5,
            leading=14,
            textColor=dark,
            spaceAfter=5,
        )

        story = [
            Spacer(1, 2 * mm),
            Paragraph(escape(cv.name.upper()), name_style),
        ]

        if cv.department and cv.department.strip():
            story.append(
                Paragraph(
                    escape(cv.department.strip()),
                    subtitle_style,
                )
            )

        contact_parts = [
            cv.email,
            cv.phone,
            cv.address,
        ]

        contact_text = " | ".join(
            escape(value.strip())
            for value in contact_parts
            if value and value.strip()
        )

        if contact_text:
            story.append(
                Paragraph(contact_text, contact_style)
            )

        header_line = Table(
            [[""]],
            colWidths=[174 * mm],
            rowHeights=[1.2 * mm],
        )
        header_line.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), blue),
            ])
        )

        story.extend([
            header_line,
            Spacer(1, 3 * mm),
        ])

        sections = [
            ("PROFESSIONAL SUMMARY", cv.summary),
            ("EDUCATION", cv.education),
            ("SKILLS", cv.skills),
            ("PROJECTS / ACADEMIC WORK", cv.projects),
            ("EXPERIENCE / INTERNSHIP", cv.experience),
            ("LANGUAGES", cv.languages),
        ]

        for title, value in sections:
            if not value or not value.strip():
                continue

            story.append(
                Paragraph(escape(title), heading_style)
            )

            formatted_text = escape(value.strip()).replace(
                "\n", "<br/>"
            )

            story.append(
                Paragraph(formatted_text, body_style)
            )

        doc.build(story)
        pdf_data = buffer.getvalue()
        buffer.close()

        filename = (
            f"{cv.name.strip().replace(' ', '_')}_CV.pdf"
        )

        # Save the generated PDF separately.
        # Do not overwrite cv.file, which holds the uploaded CV.
        cv.generated_file.save(
            filename,
            ContentFile(pdf_data),
            save=True,
        )

        response = HttpResponse(
            pdf_data,
            content_type="application/pdf",
        )
        response["Content-Disposition"] = (
            f'attachment; filename="{filename}"'
        )

        return response
