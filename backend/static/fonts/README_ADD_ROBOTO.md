Place the Roboto Bold TrueType font file here for PDF generation.

Filename expected: Roboto-Bold.ttf

How to obtain:
- Download from Google Fonts (https://fonts.google.com/specimen/Roboto) and extract the Roboto-Bold.ttf file.
- Or use the official Google fonts repository.

After adding the file, run `python manage.py collectstatic` (in production) so `STATIC_ROOT` contains the font file and WeasyPrint can resolve it via `base_url`.

For development on Windows, you can also point `settings.STATIC_ROOT` to this `backend/static` folder or ensure static files are served so the template's `{% static 'fonts/Roboto-Bold.ttf' %}` URL is resolvable by WeasyPrint using the `base_url` setting in `generate_registration_pdf`.