"""CBT Maker - Flask server. Run:  python app.py"""
import datetime
import os
import uuid

from flask import Flask, jsonify, request, send_from_directory

from cbt.answer_parsers import parse_answers
from cbt.extract import extract_pdf, ocr_status
from cbt.question_parsers import parse_questions

try:  # boto3 is optional: app still runs locally without AWS
    import boto3
except ImportError:
    boto3 = None

app = Flask(__name__, static_folder="static", static_url_path="")
app.config["MAX_CONTENT_LENGTH"] = 60 * 1024 * 1024

# AWS S3 archive of uploaded PDFs (enabled only when UPLOAD_BUCKET env var is set, e.g. by Terraform/ECS)
UPLOAD_BUCKET = os.environ.get("UPLOAD_BUCKET")
_s3 = boto3.client("s3") if (boto3 and UPLOAD_BUCKET) else None


def _archive_to_s3(data, kind):
    """Best-effort copy of the uploaded PDF to S3. Never breaks the request."""
    if not _s3:
        return
    try:
        key = f"uploads/{datetime.date.today():%Y/%m/%d}/{kind}-{uuid.uuid4().hex}.pdf"
        _s3.put_object(Bucket=UPLOAD_BUCKET, Key=key, Body=data, ServerSideEncryption="AES256")
    except Exception as e:
        app.logger.warning("S3 archive failed: %s", e)


def _qresponse(text, parser, extra=None, alt=None):
    res, chosen, cands = parse_questions(text, parser)
    if alt and alt != text:  # PDF reading order differs per layout: keep the better parse
        r2, c2, k2 = parse_questions(alt, parser)
        if r2.score > res.score:
            res, chosen, cands, text = r2, c2, k2, alt
    out = {"rawText": text, "parser": chosen, "candidates": cands,
           "questions": [q.to_dict() for q in res.questions], "warnings": res.warnings}
    out.update(extra or {})
    return out


def _aresponse(text, parser, extra=None, alt=None, total=0):
    res, chosen, cands = parse_answers(text, parser, total)
    if alt and alt != text:
        r2, c2, k2 = parse_answers(alt, parser, total)
        if r2.score > res.score:
            res, chosen, cands, text = r2, c2, k2, alt
    out = {"rawText": text, "parser": chosen, "candidates": cands,
           "answers": res.answers, "warnings": res.warnings}
    out.update(extra or {})
    return out


def _extract_from_request():
    f = request.files.get("file")
    if not f:
        raise ValueError("No file uploaded.")
    data = f.read()
    _archive_to_s3(data, request.path.rsplit("/", 1)[-1])
    ex = extract_pdf(data, force_ocr=request.form.get("force_ocr") == "1",
                     ocr_lang=request.form.get("lang") or "hin+eng")
    return ("\f".join(ex.pages), "\f".join(ex.pages_alt)), {"ocrPages": ex.ocr_pages, "pageCount": len(ex.pages),
                                  "extractWarnings": ex.warnings, "ocrLang": ex.ocr_lang}


@app.get("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.get("/api/health")
def health():
    return jsonify({"ok": True, "ocr": ocr_status(), "s3_archive": bool(_s3)})


@app.post("/api/parse/questions")
def api_questions():
    try:
        (text, alt), extra = _extract_from_request()
        return jsonify(_qresponse(text, request.form.get("parser") or None, extra, alt))
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.post("/api/parse/answers")
def api_answers():
    try:
        (text, alt), extra = _extract_from_request()
        return jsonify(_aresponse(text, request.form.get("parser") or None, extra, alt, int(request.form.get("total") or 0)))
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.post("/api/reparse")
def api_reparse():
    """Re-run parsing on (edited) raw text / another parser - no re-upload, no re-OCR."""
    d = request.get_json(force=True)
    fn = _qresponse if d.get("kind") == "questions" else _aresponse
    if d.get("kind") == "questions":
        return jsonify(fn(d.get("text", ""), d.get("parser") or None))
    return jsonify(fn(d.get("text", ""), d.get("parser") or None, total=int(d.get("total") or 0)))


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print(f"CBT Maker running on http://localhost:{port}")
    app.run(host="0.0.0.0", port=port, debug=False, threaded=True)
