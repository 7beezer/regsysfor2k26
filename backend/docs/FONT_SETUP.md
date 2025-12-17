# Font Configuration Guide

## Overview

The CODE2K26 Registration System uses custom fonts for PDF generation and web interface styling. This guide covers font installation, configuration, and troubleshooting.

## Font Requirements

### System Fonts

**Primary Font**: Consolas (Monospace)
- Used throughout the web interface
- Fallback font for pixelated design
- System font (no installation required)

**PDF Font**: Roboto Bold
- Used for PDF generation
- Required for proper PDF rendering
- Must be downloaded and installed manually

## Web Interface Fonts

### Consolas Font

The system uses Consolas as the primary monospace font for the web interface:

```css
/* frontend/src/styles/globals.css */
body {
    font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
}
```

**Characteristics**:
- Monospace layout for consistent spacing
- Pixelated aesthetic compatible
- System font (available on most systems)
- No installation required

**Fallback Chain**:
1. Consolas (preferred)
2. Monaco (macOS)
3. Courier New (universal fallback)
4. Generic monospace

### Pixelated Design Integration

```css
/* Pixelated font styling */
.pixelated-text {
    font-family: 'Consolas', monospace;
    font-size: 14px;
    letter-spacing: 1px;
    text-rendering: optimizeSpeed;
}
```

## PDF Font Configuration

### Roboto Bold Font

**Purpose**: Used in PDF generation for consistent typography
**File**: `Roboto-Bold.ttf`
**Location**: `backend/static/fonts/`

### Installation Steps

#### 1. Download Font File

**Option A: Google Fonts**
1. Visit [Google Fonts](https://fonts.google.com/specimen/Roboto)
2. Download Roboto Bold (TTF format)
3. Save as `Roboto-Bold.ttf`

**Option B: Direct Download**
```bash
# Download from Google Fonts repository
wget https://github.com/google/fonts/raw/main/apache/roboto/Roboto-Bold.ttf
```

#### 2. Place Font File

```bash
# Copy font to the correct location
cp Roboto-Bold.ttf backend/static/fonts/
```

#### 3. Verify Installation

```bash
# Check if file exists
ls -la backend/static/fonts/Roboto-Bold.ttf

# Should show:
# -rw-r--r-- 1 user group size date backend/static/fonts/Roboto-Bold.ttf
```

### Font Configuration in Code

#### Django Settings

```python
# backend/config/settings.py

# Font paths for PDF generation
FONT_CONFIG = {
    'pdf_font_path': os.path.join(STATIC_ROOT, 'fonts', 'Roboto-Bold.ttf'),
    'pdf_font_name': 'Roboto',
    'pdf_font_style': 'Bold'
}
```

#### PDF Generator Integration

```python
# backend/pdf/generator.py

from django.conf import settings
import os

def get_pdf_font_path():
    """Get path to PDF font file"""
    font_path = getattr(settings, 'FONT_CONFIG', {}).get('pdf_font_path')
    if font_path and os.path.exists(font_path):
        return font_path
    return None

def setup_pdf_fonts(pdf):
    """Setup fonts for PDF generation"""
    font_path = get_pdf_font_path()
    if font_path:
        pdf.add_font('Roboto', '', font_path)
        pdf.set_font('Roboto', '', 12)
    else:
        # Fallback to built-in font
        pdf.set_font('Arial', '', 12)
```

## Development Setup

### Local Development

For development environments:

#### Option 1: Static Files Serving

```python
# backend/config/settings.py (development)

# Serve static files during development
STATICFILES_DIRS = [
    os.path.join(BASE_DIR, 'static'),
]

# Font configuration
FONT_CONFIG = {
    'pdf_font_path': os.path.join(BASE_DIR, 'static', 'fonts', 'Roboto-Bold.ttf'),
}
```

#### Option 2: Direct Path Reference

```python
# Use absolute path during development
FONT_CONFIG = {
    'pdf_font_path': '/full/path/to/project/backend/static/fonts/Roboto-Bold.ttf',
}
```

### Testing Font Setup

```python
# Test font configuration
def test_font_setup():
    font_path = get_pdf_font_path()
    
    if font_path:
        print(f"✅ Font found at: {font_path}")
        
        # Test file accessibility
        if os.access(font_path, os.R_OK):
            print("✅ Font file is readable")
        else:
            print("❌ Font file is not readable")
            
        # Test file size
        size = os.path.getsize(font_path)
        print(f"Font file size: {size} bytes")
        
    else:
        print("❌ Font file not found")
```

## Production Deployment

### Static Files Collection

For production deployments:

```bash
# Collect static files including fonts
python manage.py collectstatic

# This will copy fonts to STATIC_ROOT
# Ensure STATIC_ROOT is accessible by the web server
```

### Font Configuration for Production

```python
# backend/config/settings.py (production)

# Production font configuration
FONT_CONFIG = {
    'pdf_font_path': '/var/www/static/fonts/Roboto-Bold.ttf',
    'pdf_font_name': 'Roboto',
    'pdf_font_style': 'Bold',
    'fallback_enabled': True,
}

# Static files configuration
STATIC_ROOT = '/var/www/static/'
STATIC_URL = '/static/'
```

### Server Configuration

#### Nginx Configuration

```nginx
# /etc/nginx/sites-available/code2k26
server {
    location /static/ {
        alias /var/www/static/;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
}
```

#### Apache Configuration

```apache
# /etc/apache2/sites-available/code2k26.conf
Alias /static /var/www/static
<Directory /var/www/static>
    Require all granted
</Directory>
```

## Font Optimization

### Web Fonts (Future Enhancement)

For web font optimization, consider:

```css
/* Preload critical fonts */
@font-face {
    font-family: 'Consolas';
    src: local('Consolas');
    font-display: swap;
}

/* Font loading optimization */
.pixelated-text {
    font-display: swap;
    font-weight: 400;
}
```

### PDF Font Optimization

```python
# Optimize PDF font loading
def optimize_pdf_fonts():
    """Preload and cache fonts for PDF generation"""
    font_cache = {}
    
    # Preload Roboto Bold
    font_path = get_pdf_font_path()
    if font_path:
        font_cache['roboto_bold'] = font_path
    
    return font_cache
```

## Troubleshooting

### Common Issues

#### 1. Font File Not Found

**Error**: 
```
FileNotFoundError: Font file not found: Roboto-Bold.ttf
```

**Solutions**:
```bash
# Check file existence
ls -la backend/static/fonts/

# Verify path configuration
python manage.py shell
>>> from django.conf import settings
>>> print(settings.FONT_CONFIG)
```

#### 2. Permission Denied

**Error**:
```
PermissionError: [Errno 13] Permission denied: 'Roboto-Bold.ttf'
```

**Solutions**:
```bash
# Fix file permissions
chmod 644 backend/static/fonts/Roboto-Bold.ttf
chown www-data:www-data backend/static/fonts/Roboto-Bold.ttf
```

#### 3. Font Not Loading in PDF

**Error**: PDF uses default font instead of Roboto

**Debug Steps**:
```python
# Debug font loading
def debug_pdf_fonts():
    font_path = get_pdf_font_path()
    
    print(f"Font path: {font_path}")
    print(f"File exists: {os.path.exists(font_path) if font_path else False}")
    print(f"Settings FONT_CONFIG: {getattr(settings, 'FONT_CONFIG', 'Not set')}")
    
    # Test font loading
    try:
        from fpdf import FPDF
        pdf = FPDF()
        pdf.add_page()
        if font_path:
            pdf.add_font('Roboto', '', font_path)
            pdf.set_font('Roboto', '', 12)
            print("✅ Font loaded successfully")
        else:
            print("⚠️ Using fallback font")
    except Exception as e:
        print(f"❌ Font loading failed: {e}")
```

### Debug Commands

#### Check Font Setup

```bash
# Check font file
file backend/static/fonts/Roboto-Bold.ttf

# Check permissions
ls -l backend/static/fonts/

# Test Django settings
cd backend
python manage.py shell -c "
from django.conf import settings
print('Font config:', settings.FONT_CONFIG)
"
```

#### Test PDF Generation

```bash
# Test PDF generation with font
cd backend
python manage.py shell -c "
from pdf.generator import generate_registration_pdf
from api.models import Registration
registration = Registration.objects.first()
if registration:
    result = generate_registration_pdf(registration)
    print('PDF generated:', result)
else:
    print('No registrations found')
"
```

## Font Alternatives

### Alternative PDF Fonts

If Roboto Bold is not available:

```python
# Fallback font configuration
FONT_ALTERNATIVES = [
    'Arial-Bold.ttf',
    'Helvetica-Bold.ttf',
    'LiberationSans-Bold.ttf',
]

def find_available_font():
    """Find first available font from alternatives"""
    for font_name in FONT_ALTERNATIVES:
        font_path = os.path.join(settings.STATIC_ROOT, 'fonts', font_name)
        if os.path.exists(font_path):
            return font_path
    return None
```

### Web Font Fallbacks

Enhanced fallback chain for web fonts:

```css
/* Enhanced font stack */
.pixelated-font {
    font-family: 
        'Consolas', 
        'Monaco', 
        'Menlo', 
        'Ubuntu Mono', 
        'Courier New', 
        monospace;
}
```

## Performance Considerations

### Font Loading Performance

1. **System Fonts**: Use system fonts when possible (faster loading)
2. **Font Caching**: Cache loaded fonts in PDF generator
3. **Lazy Loading**: Load fonts only when needed
4. **Compression**: Use compressed font formats when possible

### Memory Usage

```python
# Monitor font memory usage
import psutil
import os

def monitor_font_memory():
    """Monitor memory usage of font loading"""
    process = psutil.Process(os.getpid())
    memory_before = process.memory_info().rss
    
    # Load font
    load_pdf_font()
    
    memory_after = process.memory_info().rss
    memory_diff = memory_after - memory_before
    
    print(f"Font loading memory usage: {memory_diff / 1024 / 1024:.2f} MB")
```

## Future Enhancements

### Planned Improvements

1. **Font Loading Optimization**:
   - Preload fonts during startup
   - Font caching system
   - Async font loading

2. **Multiple Font Support**:
   - Support for different fonts per document type
   - Dynamic font selection
   - Font preview system

3. **Web Font Integration**:
   - Custom web fonts for pixelated design
   - Font loading optimization
   - Progressive font enhancement

### Implementation Roadmap

1. **Phase 1**: Optimize current font setup
2. **Phase 2**: Add font caching system
3. **Phase 3**: Implement web font loading
4. **Phase 4**: Add font management interface

---

**Last Updated:** December 17, 2025  
**Version:** 1.0  
**System:** CODE2K26 Registration System