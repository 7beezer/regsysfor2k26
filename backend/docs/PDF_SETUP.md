# PDF Generation Setup Guide

## Overview

The CODE2K26 Registration System uses PDF generation to create downloadable registration reports for administrators. The system generates PDFs on-demand containing registration details, participant information, and event data.

## Technology Stack

- **Primary**: FPDF (Python library)
- **Alternative**: WeasyPrint (HTML to PDF conversion)
- **Storage**: Local filesystem (`MEDIA_ROOT/pdfs/`)
- **Delivery**: Django FileResponse

## Current Implementation

### Using FPDF

The current implementation uses FPDF for PDF generation:

```python
# Key features:
- Pure Python, no native dependencies
- On-demand generation
- Saved to MEDIA_ROOT/pdfs/
- Regenerated on registration edit
```

### Dependencies

FPDF is included in `requirements.txt`:
```txt
fpdf==1.7.2
```

Install with:
```bash
pip install -r requirements.txt
```

## File Structure

```
backend/
├── pdf/
│   ├── __init__.py
│   ├── generator.py          # Main PDF generation logic
│   └── templates/            # HTML templates (if using WeasyPrint)
│       └── pdf_template.html
├── media/
│   └── pdfs/                 # Generated PDFs stored here
│       ├── CODE2K26_Event_encredx_Participants.pdf
│       └── CODE2K26_Event_filmmaking_Participants.pdf
└── static/
    └── fonts/
        └── Roboto-Bold.ttf   # Font file for PDF generation
```

## PDF Generation Process

### 1. Trigger Points

PDFs are generated automatically during:
- New registration creation
- Registration updates/edits
- Manual download via admin panel

### 2. Generation Logic

```python
# backend/pdf/generator.py
def generate_registration_pdf(registration):
    """
    Generate PDF for a registration
    """
    # Create PDF instance
    pdf = FPDF()
    
    # Add content
    pdf.add_page()
    pdf.set_font('Arial', 'B', 16)
    pdf.cell(0, 10, 'CODE2K26 Registration', ln=True)
    
    # Add registration details
    # Add participant information
    # Add formatting
    
    # Save to file
    filename = f"CODE2K26_Registration_{registration.registration_id}.pdf"
    filepath = os.path.join(settings.MEDIA_ROOT, 'pdfs', filename)
    pdf.output(filepath)
    
    return filepath
```

### 3. Content Structure

Each PDF includes:
- **Header**: CODE2K26 branding
- **Registration Details**:
  - Registration ID
  - School name and code
  - Teacher information
  - Contact details
- **Event Information**:
  - List of registered events
  - Participant names and grades per event
- **Timestamps**: Creation and update dates

## Configuration

### Django Settings

```python
# backend/config/settings.py

# Media files configuration
MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

# PDF-specific settings
PDF_FONT_PATH = os.path.join(STATIC_ROOT, 'fonts', 'Roboto-Bold.ttf')
PDF_OUTPUT_DIR = 'pdfs'
```

### Font Configuration

For proper PDF rendering:

1. **Font File**: Place `Roboto-Bold.ttf` in `backend/static/fonts/`
2. **Static Files**: Run `python manage.py collectstatic` in production
3. **Development**: Ensure static files are served correctly

## Usage

### Automatic Generation

PDFs are generated automatically when:
1. A new registration is created
2. An existing registration is updated
3. An admin requests PDF download

### Manual Generation

```python
# Generate PDF for specific registration
from pdf.generator import generate_registration_pdf
from api.models import Registration

registration = Registration.objects.get(id=1)
pdf_path = generate_registration_pdf(registration)
```

### API Endpoint

Generate and download PDF via API:
```
GET /api/admin/registrations/{id}/pdf/
```

**Response**: PDF file download

## Customization

### Styling

Modify `backend/pdf/generator.py` to customize:
- Font styles and sizes
- Layout and spacing
- Colors and formatting
- Header/footer content

### Template System

For more complex layouts, consider switching to WeasyPrint:

```python
# Alternative implementation with WeasyPrint
from weasyprint import HTML, CSS
from django.template.loader import render_to_string

def generate_pdf_weasyprint(registration):
    html_content = render_to_string('pdf_template.html', {
        'registration': registration
    })
    
    css = CSS(string='''
        body { font-family: Arial, sans-serif; }
        .header { font-size: 18px; font-weight: bold; }
    ''')
    
    pdf_file = HTML(string=html_content).write_pdf()
    return pdf_file
```

## Error Handling

### Common Issues

1. **Font Not Found**:
   ```
   Error: Font file not found
   ```
   **Solution**: Ensure `Roboto-Bold.ttf` exists in `backend/static/fonts/`

2. **Permission Denied**:
   ```
   Error: Cannot write to MEDIA_ROOT/pdfs/
   ```
   **Solution**: Check file permissions on media directory

3. **Memory Issues**:
   ```
   Error: PDF generation failed - memory error
   ```
   **Solution**: Optimize PDF content or increase server memory

### Error Handling Code

```python
def generate_registration_pdf_safe(registration):
    try:
        pdf_path = generate_registration_pdf(registration)
        return pdf_path
    except Exception as e:
        # Log error
        logger.error(f"PDF generation failed for registration {registration.id}: {str(e)}")
        # Return None or raise custom exception
        return None
```

## Storage Management

### File Organization

- **Naming Convention**: `CODE2K26_Registration_{registration_id}.pdf`
- **Location**: `MEDIA_ROOT/pdfs/`
- **Cleanup**: Implement cleanup for old PDFs if needed

### Storage Optimization

```python
# Consider implementing cleanup for old PDFs
import os
import time
from datetime import datetime, timedelta

def cleanup_old_pdfs(days_old=30):
    """Remove PDFs older than specified days"""
    pdf_dir = os.path.join(settings.MEDIA_ROOT, 'pdfs')
    cutoff_date = datetime.now() - timedelta(days=days_old)
    
    for filename in os.listdir(pdf_dir):
        if filename.endswith('.pdf'):
            filepath = os.path.join(pdf_dir, filename)
            file_modified = datetime.fromtimestamp(os.path.getmtime(filepath))
            
            if file_modified < cutoff_date:
                os.remove(filepath)
```

## Performance Considerations

### Optimization Tips

1. **Lazy Loading**: Generate PDFs only when requested
2. **Caching**: Cache generated PDFs to avoid regeneration
3. **Async Generation**: Consider background tasks for heavy PDF generation
4. **Compression**: Optimize PDF file sizes

### Monitoring

Track PDF generation performance:
- Generation time
- File sizes
- Error rates
- Storage usage

## Testing

### Test Cases

1. **Basic Generation**:
   ```python
   # Test PDF generation for a registration
   registration = Registration.objects.first()
   pdf_path = generate_registration_pdf(registration)
   assert os.path.exists(pdf_path)
   ```

2. **Content Validation**:
   ```python
   # Verify PDF contains expected content
   with open(pdf_path, 'rb') as f:
       pdf_content = f.read()
       assert b'CODE2K26' in pdf_content
       assert registration.school_name.encode() in pdf_content
   ```

3. **Error Scenarios**:
   - Test with missing font file
   - Test with invalid registration data
   - Test with permission issues

### Manual Testing

1. Create a test registration
2. Download PDF via admin panel
3. Verify content and formatting
4. Check file size and quality

## Production Deployment

### Environment Setup

1. **Dependencies**: Ensure all PDF libraries are installed
2. **Permissions**: Set correct permissions for media directory
3. **Fonts**: Configure font files for server environment
4. **Storage**: Consider cloud storage for scalability

### Configuration

```python
# Production settings
PDF_FONT_PATH = '/var/www/static/fonts/Roboto-Bold.ttf'
MEDIA_ROOT = '/var/www/media'
PDF_CLEANUP_ENABLED = True
PDF_CACHE_ENABLED = True
```

## Troubleshooting

### Debug Steps

1. **Check Dependencies**:
   ```bash
   pip list | grep fpdf
   ```

2. **Verify File Paths**:
   ```python
   import os
   print(f"Media root: {settings.MEDIA_ROOT}")
   print(f"Font path: {PDF_FONT_PATH}")
   print(f"Files exist: {os.path.exists(PDF_FONT_PATH)}")
   ```

3. **Test Generation**:
   ```python
   # Simple test
   from pdf.generator import generate_registration_pdf
   registration = Registration.objects.first()
   result = generate_registration_pdf(registration)
   print(f"Result: {result}")
   ```

### Log Analysis

Check Django logs for PDF generation errors:
```bash
tail -f backend/logs/django.log | grep PDF
```

## Future Enhancements

### Potential Improvements

1. **Template System**: Switch to HTML templates for easier customization
2. **Batch Generation**: Generate PDFs for multiple registrations
3. **Email Integration**: Attach PDFs to confirmation emails
4. **Digital Signatures**: Add digital signatures to PDFs
5. **Custom Branding**: Allow custom logos and branding

### API Improvements

- PDF preview endpoint
- Bulk PDF generation
- PDF status tracking
- Custom PDF templates per event

---

**Last Updated:** December 17, 2025  
**Version:** 1.0  
**System:** CODE2K26 Registration System