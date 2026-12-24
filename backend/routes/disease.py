import uuid
from io import BytesIO

from bson import ObjectId
from flask import Blueprint, current_app, g, jsonify, request, send_from_directory
from PIL import Image, UnidentifiedImageError
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer
from werkzeug.utils import secure_filename
from xml.sax.saxutils import escape

from backend.agents.disease_agent import analyze_leaf
from backend.agents.gemini import AgentUnavailable
from backend.common import api_error, require_auth, utc_now

disease_bp = Blueprint("disease", __name__, url_prefix="/api/disease")


@disease_bp.post("/analyze")
@require_auth
def disease_analyze():
    image = request.files.get("image")
    crop = str(request.form.get("crop", "")).strip()[:80]
    if not image or not image.filename:
        return api_error("Choose a crop leaf image to analyze.")
    extension = secure_filename(image.filename).rsplit(".", 1)[-1].lower() if "." in image.filename else ""
    if extension not in current_app.config["ALLOWED_IMAGE_EXTENSIONS"]:
        return api_error("Upload a JPG, PNG, or WEBP image.")
    mime_type = image.mimetype
    if mime_type not in {"image/jpeg", "image/png", "image/webp"}:
        return api_error("The uploaded file is not a supported image.")
    image_bytes = image.read(current_app.config["MAX_CONTENT_LENGTH"] + 1)
    if not image_bytes or len(image_bytes) > current_app.config["MAX_CONTENT_LENGTH"]:
        return api_error("Image is empty or exceeds the upload size limit.")
    try:
        with Image.open(BytesIO(image_bytes)) as decoded:
            actual_format = decoded.format
            width, height = decoded.size
            decoded.verify()
        expected_format = {
            "image/jpeg": ("JPEG", {"jpg", "jpeg"}),
            "image/png": ("PNG", {"png"}),
            "image/webp": ("WEBP", {"webp"}),
        }[mime_type]
        if actual_format != expected_format[0] or extension not in expected_format[1] or width * height > 20_000_000:
            return api_error("Image contents are invalid or the image dimensions are too large.")
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
        return api_error("The uploaded file could not be decoded as a safe image.")
    try:
        result = analyze_leaf(image_bytes, mime_type, crop)
    except AgentUnavailable as exc:
        return api_error(str(exc), 503)
    except ValueError as exc:
        return api_error(str(exc), 502)
    if result.get("status") not in {"possible_match", "uncertain", "unavailable"}:
        return api_error("Image analysis returned an invalid result.", 502)
    if result.get("status") != "possible_match":
        result["possible_disease"] = None
        result["confidence"] = None
    elif not result.get("possible_disease"):
        result["status"] = "uncertain"
        result["confidence"] = None
    confidence = result.get("confidence")
    if confidence is not None:
        try:
            confidence = float(confidence)
        except (TypeError, ValueError):
            return api_error("Image analysis returned an invalid confidence score.", 502)
        if not 0 <= confidence <= 1:
            return api_error("Image analysis returned an invalid confidence score.", 502)
        result["confidence"] = confidence
    for key in ("visible_symptoms", "preventive_measures"):
        if not isinstance(result.get(key, []), list):
            return api_error("Image analysis returned invalid symptom guidance.", 502)
    result["expert_verification_required"] = True
    filename = f"{uuid.uuid4().hex}.{extension}"
    current_app.config["UPLOAD_FOLDER"].mkdir(parents=True, exist_ok=True)
    (current_app.config["UPLOAD_FOLDER"] / filename).write_bytes(image_bytes)
    document = {
        "user_id": g.user_id,
        "crop": crop,
        "image_reference": filename,
        "result": result,
        "created_at": utc_now(),
    }
    inserted = g.db.disease_reports.insert_one(document)
    result["report_id"] = str(inserted.inserted_id)
    return jsonify(result)


@disease_bp.get("/reports/<report_id>/download")
@require_auth
def download_report(report_id):
    if not ObjectId.is_valid(report_id):
        return api_error("Disease report was not found.", 404)
    report = g.db.disease_reports.find_one({
        "_id": ObjectId(report_id),
        "user_id": g.user_id,
    })
    if not report:
        return api_error("Disease report was not found.", 404)
    result = report.get("result") or {}
    buffer = BytesIO()
    styles = getSampleStyleSheet()
    styles["Title"].textColor = colors.HexColor("#204c35")
    document = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=0.7 * inch,
        leftMargin=0.7 * inch,
        topMargin=0.7 * inch,
        bottomMargin=0.7 * inch,
    )

    def safe_paragraph(value, style="BodyText"):
        text = str(value).encode("ascii", "replace").decode("ascii")
        return Paragraph(escape(text).replace("\n", "<br/>"), styles[style])

    story = [
        safe_paragraph("AgroSmart AI - Crop Health Review", "Title"),
        Spacer(1, 12),
        safe_paragraph(f"Report ID: {report_id}"),
        safe_paragraph(f"Date: {report['created_at'].strftime('%Y-%m-%d %H:%M UTC')}"),
        safe_paragraph(f"Farmer-reported crop: {report.get('crop') or 'Not supplied'}"),
        safe_paragraph(f"Review status: {result.get('status', 'uncertain')}"),
        safe_paragraph(f"Possible disease: {result.get('possible_disease') or 'No confident match'}"),
    ]
    confidence = result.get("confidence")
    if isinstance(confidence, (int, float)):
        story.append(safe_paragraph(f"AI confidence estimate: {confidence:.0%}"))
    story.extend([
        Spacer(1, 10),
        safe_paragraph("Visible symptoms", "Heading2"),
        safe_paragraph("\n".join(f"- {item}" for item in result.get("visible_symptoms", [])) or "No symptoms identified."),
        Spacer(1, 8),
        safe_paragraph("General preventive measures", "Heading2"),
        safe_paragraph("\n".join(f"- {item}" for item in result.get("preventive_measures", [])) or "No measures provided."),
        Spacer(1, 14),
        safe_paragraph(
            "Preliminary AI information only. Image results can be incorrect. "
            "Have a local agricultural expert verify the plant before choosing treatment."
        ),
    ])
    document.build(story)
    buffer.seek(0)
    return current_app.response_class(
        buffer.getvalue(),
        mimetype="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="agrosmart-report-{report_id}.pdf"'},
    )


@disease_bp.get("/images/<filename>")
@require_auth
def disease_image(filename):
    report = g.db.disease_reports.find_one({
        "user_id": g.user_id,
        "image_reference": filename,
    })
    if not report:
        return api_error("Image not found.", 404)
    return send_from_directory(current_app.config["UPLOAD_FOLDER"], filename)
