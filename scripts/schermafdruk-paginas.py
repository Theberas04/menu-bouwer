"""Rendert elke pagina van de PDF naar PNG om na te kijken."""
import sys
from pathlib import Path
import pypdfium2 as pdfium

pdf = Path(sys.argv[1])
uit = Path(sys.argv[2]); uit.mkdir(parents=True, exist_ok=True)
doc = pdfium.PdfDocument(pdf)
for i in range(len(doc)):
    pagina = doc[i]
    beeld = pagina.render(scale=110/72).to_pil()
    pad = uit / f"pagina-{i+1}.png"
    beeld.save(pad)
    print(pad, beeld.size)
