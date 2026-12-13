from flask import Flask, render_template, request, jsonify
from pathlib import Path
from tempfile import TemporaryDirectory
from pdf2image import convert_from_path
from pypdf import PdfReader
from recog import perform_ocr
from checkanswer import compare_texts

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "pdf"}
MAX_PAGES = 10

def allowed_file(filename):
    return bool(filename and "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS)

def extract_document(upload, folder):
    folder.mkdir()
    extension = upload.filename.rsplit(".", 1)[1].lower()
    path = folder / f"submission.{extension}"
    upload.save(str(path))
    if extension != "pdf":
        return perform_ocr(str(path))
    reader = PdfReader(str(path))
    if reader.is_encrypted:
        raise ValueError("Password-protected PDFs are not supported.")
    if len(reader.pages) > MAX_PAGES:
        raise ValueError("PDFs must contain at most 10 pages each.")
    texts = []
    for i, page in enumerate(reader.pages, 1):
        text = (page.extract_text() or "").strip()
        if not text:
            images = convert_from_path(str(path), dpi=250, first_page=i, last_page=i, timeout=60)
            image_path = folder / f"page_{i}.png"
            images[0].save(str(image_path), "PNG")
            text = perform_ocr(str(image_path))
        texts.append(text)
    return "\n\n".join(texts)

@app.route("/")
def home():
    return render_template("home2.html")

@app.route("/start")
def start():
    return render_template("index.html")

@app.errorhandler(413)
def too_large(error):
    return jsonify(message="Combined upload must be under 20 MB."), 413

@app.route("/upload", methods=["POST"])
def upload_images():
    original = request.files.get("originalImage")
    student = request.files.get("studentImage")
    if not (original and student):
        return jsonify(message="Both documents are required."), 400
    if not (allowed_file(original.filename) and allowed_file(student.filename)):
        return jsonify(message="Only PNG, JPG, JPEG and PDF are supported."), 400
    try:
        with TemporaryDirectory(prefix="autograder-") as directory:
            root = Path(directory)
            teacher_text = extract_document(original, root / "reference")
            student_text = extract_document(student, root / "student")
            return jsonify(compare_texts(teacher_text, student_text))
    except ValueError as error:
        return jsonify(message=str(error)), 422
    except Exception as error:
        app.logger.error("Document processing failed: %s", type(error).__name__)
        return jsonify(message="Document processing failed. Check file validity and OCR setup."), 500

if __name__ == "__main__":
    app.run()
