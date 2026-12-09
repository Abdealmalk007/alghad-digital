from pathlib import Path
import re,sys
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/"scripts"))
from build_software_hub import microsoft_panel
from software_sources import render_windows10_ltsc
for lang in ("ar","en"):
    p=R/("en/software/windows/index.html" if lang=="en" else "software/windows/index.html")
    html=p.read_text(encoding="utf8")
    panel=microsoft_panel(lang)
    assert panel in html
    assert panel.count('class="hub-ms-row"')==6
    assert panel.index('id="windows10-pro"')<panel.index('id="windows10-ltsc"')<panel.index("Office 2024")
    urls=re.findall(r'href="([^"]+\.iso)"',render_windows10_ltsc(lang))
    assert len(urls)==2 and all(u in panel for u in urls)
    assert "90" in panel and "windows10ISO" in panel
print("WINDOWS10_HUB_ROWS_PASS ar/en 6 rows")
