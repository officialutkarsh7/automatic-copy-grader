# Automatic Copy Grader — Run Guide

Windows / VS Code / PowerShell reference. Run commands in the terminal, not the Python console.

## 1. Everyday startup (already installed)

```powershell
cd C:\Users\hp\automatic-copy-grader\autograder
.\.venv\Scripts\Activate.ps1
python app.py
```

Open http://127.0.0.1:5000/ in your browser. Dashboard: http://127.0.0.1:5000/start . Stop the server with Ctrl+C; optionally run `deactivate`.

If activation is blocked, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned` and retry activation. Alternatively, run `.\.venv\Scripts\python.exe app.py` without activating.

## 2. Update an existing installation

Stop the server first. Save or commit local changes before pulling.

```powershell
cd C:\Users\hp\automatic-copy-grader
git pull origin main
cd autograder
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

## 3. Fresh setup (only on a new computer or if the environment is missing)

Install Git, Python 3.11, Tesseract OCR with English language data, and Poppler for Windows. Add the Tesseract installation directory and Poppler bin directory to Windows PATH, then reopen VS Code. On the original computer the Poppler directory was `C:\poppler\poppler-26.09.0\Library\bin`; adjust for your installed version.

Verify prerequisites:

```powershell
git --version
py -3.11 --version
tesseract --version
tesseract --list-langs
pdfinfo -v
```

Clone only if the repository is not already present:

```powershell
cd $HOME
git clone https://github.com/officialutkarsh7/automatic-copy-grader.git
cd automatic-copy-grader\autograder
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python app.py
```

The first comparison may download the all-MiniLM-L6-v2 model from Hugging Face and take longer. Internet is needed for initial dependency/model downloads. No API key is required by the current application.

## 4. Common errors

| Error | Fix |
| --- | --- |
| Can't open file app.py | Change into the `autograder` folder before running Python. |
| Scripts disabled | Use the process-scoped execution policy command above or invoke the venv Python directly. |
| ModuleNotFoundError | Activate the correct venv and run `python -m pip install -r requirements.txt`. |
| Tesseract not found | Check installation and PATH with `tesseract --version`. |
| Poppler not found | Check PATH with `pdfinfo -v`. |
| Port 5000 already in use | Stop the previous server, or run `python -m flask --app app run --port 5001` and open http://127.0.0.1:5001/. |
| First comparison slow | Allow time for model download and initialization. |

## 5. Quick smoke test

Use dummy documents, not sensitive personal records. Upload identical documents and then unrelated documents. Verify extracted text and similarity. PNG, JPG, JPEG and PDF are supported; PDFs are limited to 10 pages each and combined uploads to 20 MB. The score represents semantic similarity, not a definitive academic grade.

Deployment is optional; local startup is sufficient.
