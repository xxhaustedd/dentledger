"""PDF çıktıları: tablo (döküm, yıllık rapor) ve sütun grafiği."""
import os

from fpdf import FPDF


def _belge(baslik, yatay):
    pdf = FPDF(orientation="L" if yatay else "P", format="A4")
    # Kiril, Türkçe harfler ve € ₺ için Windows'un Arial yazı tipi kullanılır.
    fontlar = os.path.join(os.getenv("WINDIR", r"C:\Windows"), "Fonts")
    pdf.add_font("yazi", "", os.path.join(fontlar, "arial.ttf"))
    pdf.add_font("yazi", "B", os.path.join(fontlar, "arialbd.ttf"))
    pdf.add_page()
    pdf.set_font("yazi", "B", 16)
    pdf.set_text_color(13, 71, 161)
    pdf.cell(0, 10, baslik)
    pdf.ln(12)
    pdf.set_text_color(16, 36, 62)
    pdf.set_font("yazi", "", 10)
    return pdf


def tablo(yol, baslik, ust, sutunlar, satirlar, alt):
    pdf = _belge(baslik, len(sutunlar) > 5)
    for metin in ust:
        pdf.cell(0, 6, metin)
        pdf.ln()
    pdf.ln(3)
    en = pdf.epw / len(sutunlar)

    def satir(degerler, kalin=False):
        pdf.set_font("yazi", "B" if kalin else "", 10)
        for n, deger in enumerate(degerler):
            boy = 10
            pdf.set_font_size(boy)
            while boy > 5 and pdf.get_string_width(str(deger)) > en - 2:  # sığmayan yazı küçülür
                boy -= .5
                pdf.set_font_size(boy)
            pdf.cell(en, 7, str(deger), border="B", align="L" if n == 0 else "R")
        pdf.ln()

    satir(sutunlar, True)
    for degerler in satirlar:
        if pdf.will_page_break(7):  # yeni sayfada başlıklar tekrarlanır
            pdf.add_page()
            satir(sutunlar, True)
        satir(degerler)
    pdf.ln(4)
    pdf.set_font("yazi", "B", 11)
    for metin in alt:
        pdf.multi_cell(0, 7, metin)
        pdf.ln(0)
    pdf.output(yol)


def grafik(yol, baslik, etiketler, seriler, yazi):
    """seriler: [(ad, "#rrggbb", değerler)]"""
    pdf = _belge(baslik, True)

    def renk(kod):
        return tuple(int(kod[i:i + 2], 16) for i in (1, 3, 5))

    for ad, kod, degerler in seriler:
        pdf.set_text_color(*renk(kod))
        pdf.cell(min(80, pdf.epw / len(seriler)), 6, f"{ad}: {yazi(sum(degerler))}")
    pdf.set_text_color(16, 36, 62)
    tum = [v for _, _, degerler in seriler for v in degerler]
    ust, alt = max([0, *tum]), min([0, *tum])
    olcek = 130 / ((ust - alt) or 1)
    sifir = 45 + ust * olcek
    adim = pdf.epw / max(len(etiketler), 1)
    en = adim * .7 / len(seriler)
    pdf.set_font("yazi", "", 8)

    def ortala(x, y, metin):
        pdf.text(x - pdf.get_string_width(metin) / 2, y, metin)

    for n, (_, kod, degerler) in enumerate(seriler):
        for i, v in enumerate(degerler):
            x = pdf.l_margin + i * adim + adim * .15 + n * en
            tepe = sifir - v * olcek
            pdf.set_fill_color(*renk(kod))
            if v:
                pdf.rect(x, min(tepe, sifir), en, abs(sifir - tepe), style="F")
                ortala(x + en / 2, min(tepe, sifir) - 1.5, yazi(v))
    for i, etiket in enumerate(etiketler):
        ortala(pdf.l_margin + i * adim + adim / 2, 185, etiket)
    pdf.line(pdf.l_margin, sifir, pdf.w - pdf.r_margin, sifir)
    pdf.output(yol)
