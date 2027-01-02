"""exocad projelerini (.dentalProject) okur. Hasta bilgisi alınmaz."""
import glob
import os
import re
import string
import xml.etree.ElementTree as ET

_onbellek = {}


def _oku(yol):
    with open(yol, "rb") as f:  # yalnızca okunur ve hemen kapatılır
        veri = f.read()
    r = ET.fromstring(veri)
    disler = []  # yalnızca yapılan dişler; komşu ve karşıt dişler atlanır
    for d in r.iter("Tooth"):
        tip, malzeme = d.findtext("ReconstructionType", ""), d.findtext("MaterialName", "")
        if tip not in ("HealthyTooth", "Antagonist", "Missing") and malzeme not in ("", "Healthy"):
            disler.append(malzeme)
    g = r.findtext("DateTime", "")
    return {"id": r.findtext("ProjectGUID") or os.path.basename(yol),
            "tarih": f"{g[8:10]}-{g[5:7]}-{g[:4]}",
            "doktor": (r.findtext("Practice/PracticeName") or "").strip(), "disler": disler}


def projeler(klasor, bas=""):
    """bas (YYYY-AA-GG) tarihinden eski projeler atlanır."""
    for yol in glob.glob(os.path.join(glob.escape(klasor), "*", "*.dentalProject")):
        ad = os.path.basename(os.path.dirname(yol))
        if re.match(r"\d{4}-\d\d-\d\d", ad) and ad[:10] < bas:
            continue  # klasör adı eski: dosya hiç açılmaz
        try:
            an = os.path.getmtime(yol)
            if _onbellek.get(yol, (0,))[0] != an:
                _onbellek[yol] = an, _oku(yol)
        except Exception:
            continue  # yarım veya bozuk proje programı durdurmaz
        p = _onbellek[yol][1]
        if "-".join(reversed(p["tarih"].split("-"))) >= bas:
            yield p


def ara():
    """CAD-Data klasörlerini arar, en son değişeni döner (yoksa boş)."""
    kokler = [os.path.expanduser("~")] + [f"{h}:\\" for h in string.ascii_uppercase[2:]]
    bulunan = []
    for kok in kokler:
        for yer, alt, _ in os.walk(kok):
            if "CAD-Data" in alt:
                bulunan.append(os.path.join(yer, "CAD-Data"))
            derin = os.path.relpath(yer, kok).count(os.sep) >= 5
            alt[:] = [] if derin else [a for a in alt if a not in (
                "CAD-Data", "Windows", "AppData", "node_modules") and not a.startswith((".", "$"))]
    return max(bulunan, key=os.path.getmtime, default="")
