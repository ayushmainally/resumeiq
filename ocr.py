"""
ResumeIQ - OCR: read text from scanned PDFs and photos of resumes.
Optional: if the OCR tools are not installed, the app still runs without it.
"""
import io

import numpy as np

_engine = None  # loaded the first time it is needed (takes a few seconds)


def available():
    try:
        import pypdfium2  # noqa: F401
        import rapidocr  # noqa: F401
        return True
    except ImportError:
        return False


def _read(img):
    global _engine
    if _engine is None:
        from rapidocr import RapidOCR
        _engine = RapidOCR()
    out = _engine(np.array(img.convert("RGB")))
    return "\n".join(out.txts) if out.txts else ""


def text_from_pdf(data, max_pages=3):
    import pypdfium2 as pdfium
    pdf = pdfium.PdfDocument(data)
    return "\n".join(_read(pdf[i].render(scale=2).to_pil()) for i in range(min(len(pdf), max_pages)))


def text_from_image(data):
    from PIL import Image
    return _read(Image.open(io.BytesIO(data)))
