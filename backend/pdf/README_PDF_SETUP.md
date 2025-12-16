PDF setup notes

Overview:
- The project uses FPDF for PDF generation. FPDF is pure-Python, no native dependencies required.
- PDFs are generated on-demand and saved to MEDIA_ROOT/pdfs.
- On registration edit, the PDF is regenerated and overwrites the previous file.

Installation:
- FPDF is included in requirements.txt: `fpdf==1.7.2`
- Install with: `pip install -r requirements.txt`

Usage:
- PDFs are generated programmatically using FPDF's API.
- No HTML templates or external fonts needed.
- Files are saved under MEDIA_ROOT/pdfs and served via FileResponse.

Testing:
- Ensure MEDIA_ROOT is writable.
- Run `python manage.py runserver` and test PDF download from admin panel.