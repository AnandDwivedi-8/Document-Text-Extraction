# Document Text Extraction

A Django application for extracting text from uploaded documents and images. It supports document storage and extraction sessions, direct text extraction for office and PDF files, and OCR fallback for images and scanned PDFs.
## Project's Demo Video 
Link - https://drive.google.com/file/d/1NBt6PaTJAmyq7x1gvJo6IfjHTlDj33jT/view?usp=sharing
## Features

- Batch upload of documents
- Text extraction from PDF, Word, PowerPoint, Excel, text, and common image formats
- OCR with Tesseract for images and scanned PDFs
- Extraction status, character count, word count, page count, and processing time
- Extraction-session and document-detail views
- Django admin support for reviewing records and extraction errors

## Supported Formats

- PDF: `.pdf`
- Word: `.docx`, `.doc`
- PowerPoint: `.pptx`, `.ppt`
- Excel: `.xlsx`, `.xls`
- Text: `.txt`
- Images: `.png`, `.jpg`, `.jpeg`, `.tiff`, `.tif`, `.bmp`, `.gif`

## Technology Stack

- Django
- SQLite (default development database)
- Tesseract OCR and PyTesseract
- OpenCV and NumPy
- PyMuPDF and PyPDF2
- python-docx, python-pptx, and openpyxl

## Prerequisites

- Python 3.10 or newer
- `pip` and `venv`
- Tesseract OCR available on your system `PATH`
- Git, if cloning the repository

### Install Tesseract

- **Windows:** Download and run the installer from [UB Mannheim](https://github.com/UB-Mannheim/tesseract/wiki), then confirm the installation with `tesseract --version`.
- **macOS:** `brew install tesseract`
- **Ubuntu/Debian:** `sudo apt update && sudo apt install tesseract-ocr`

## Installation

### 1. Clone the repository

```sh
git clone https://github.com/AnandDwivedi-8/Document-Text-Extraction.git
cd Document-Text-Extraction
```

### 2. Create and activate a virtual environment

**Windows:**

```powershell
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**

```sh
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Python dependencies

```sh
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install pymupdf pillow python-docx PyPDF2 python-pptx openpyxl
```

The additional packages are used by the multi-format document processor.

### 4. Apply database migrations

```sh
python manage.py migrate
```

The project uses SQLite by default. The database is stored in `db.sqlite3` and is excluded from Git.

### 5. Create an administrator account

```sh
python manage.py createsuperuser
```

### 6. Start the development server

```sh
python manage.py runserver
```

Open:

- Application: http://127.0.0.1:8000/
- Upload page: http://127.0.0.1:8000/upload/
- Django admin: http://127.0.0.1:8000/admin/

## Usage

1. Open the application and optionally enter a session name.
2. Select one or more supported files.
3. Submit the files for processing.
4. Review extraction status and text for each document.
5. Open an individual document result for detailed information and processing errors.

OCR accuracy depends heavily on image quality, scan resolution, orientation, contrast, and font clarity.

## Running Tests

```sh
python manage.py test
```

Run `python test_pdf_extraction.py` only when the repository's test PDF fixture and its local environment are available.

## Project Structure

```text
doc_verifier/       Django project settings and URL configuration
verification/       Upload views, models, templates, and document-processing utilities
static/             Static assets
media/              Uploaded files generated during local use
manage.py           Django management entry point
requirements.txt    Python dependencies
```

## Troubleshooting

- **Tesseract not found:** Confirm `tesseract --version` works in the same terminal used to run Django. On Windows, add the Tesseract installation directory to `PATH`.
- **Dependency installation fails:** Upgrade `pip` and install packages inside the active virtual environment.
- **Unsupported-format error:** Check the file extension against the supported list above.
- **Migration or database error:** Run `python manage.py makemigrations` followed by `python manage.py migrate`.
- **Scanned PDF or image returns poor text:** Improve scan resolution and contrast, straighten the image, and use a document font rather than handwriting.

## Contributing

Contributions are welcome. Please open an issue describing a bug or enhancement before submitting a focused pull request.

## Support

Report issues at https://github.com/AnandDwivedi-8/Document-Text-Extraction/issues. Include the operating system, Python version, command run, complete error message, and steps to reproduce.
