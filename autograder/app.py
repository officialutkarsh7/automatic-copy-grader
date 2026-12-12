from flask import Flask, render_template, request, jsonify
from checkanswer import process_images
from pathlib import Path
from tempfile import TemporaryDirectory
from pdf2image import convert_from_path

app = Flask(__name__)
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'pdf'}

def allowed_file(filename):
    return bool(filename and '.' in filename and
                filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS)

def prepare_image(upload, folder):
    folder.mkdir()
    extension = upload.filename.rsplit('.', 1)[1].lower()
    path = folder / f"submission.{extension}"
    upload.save(str(path))
    if extension == 'pdf':
        # Only the first page is evaluated in the current version.
        images = convert_from_path(str(path), first_page=1, last_page=1)
        if not images:
            raise ValueError("PDF has no readable pages")
        image_path = folder / "page_0.png"
        images[0].save(str(image_path), 'PNG')
        return str(image_path)
    return str(path)

@app.route('/')
def home():
    return render_template('home2.html')

@app.route('/start')
def start():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_images():
    original = request.files.get('originalImage')
    student = request.files.get('studentImage')
    if not (original and student):
        return jsonify({'message': 'Both images or PDFs are required.'}), 400
    if not (allowed_file(original.filename) and allowed_file(student.filename)):
        return jsonify({'message': 'Invalid file format. Only PNG, JPG, JPEG, and PDF files are allowed.'}), 400
    try:
        with TemporaryDirectory(prefix='autograder-') as directory:
            root = Path(directory)
            original_path = prepare_image(original, root / 'reference')
            student_path = prepare_image(student, root / 'student')
            result = process_images(original_path, student_path)
            if result:
                return jsonify(result), 200
            return jsonify({'message': 'Could not extract or process text from both documents. Check image quality and OCR setup.'}), 422
    except Exception:
        app.logger.exception('Document processing failed')
        return jsonify({'message': 'Document processing failed. Check the server logs.'}), 500

if __name__ == '__main__':
    app.run(debug=True)
