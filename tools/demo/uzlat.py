"""Modern Uzbek Latin: oʻ gʻ (U+02BB) and tutuq belgisi ʼ (U+02BC). Import to patch PIL text drawing."""
import re
from PIL import ImageDraw, ImageFont
def uz(s):
    if not isinstance(s, str): return s
    s = s.replace('’', "'").replace('‘', "'")
    s = re.sub(r"([oOgG])'", lambda m: m.group(1) + 'ʻ', s)
    return s.replace("'", 'ʼ')
_t = ImageDraw.ImageDraw.text
def _text(self, xy, text, *a, **k): return _t(self, xy, uz(text), *a, **k)
ImageDraw.ImageDraw.text = _text
_gl = ImageFont.FreeTypeFont.getlength
ImageFont.FreeTypeFont.getlength = lambda self, text, *a, **k: _gl(self, uz(text), *a, **k)
_gb = ImageFont.FreeTypeFont.getbbox
ImageFont.FreeTypeFont.getbbox = lambda self, text, *a, **k: _gb(self, uz(text), *a, **k)
