"""Diş Laboratuvarı Gelir-Gider: işlerden kâr, aylık ve yıllık hesap."""
import json
import math
import os
import tkinter as tk
from datetime import date, datetime
from tkinter import font as tkfont
from tkinter import messagebox, ttk

KLASOR = os.path.dirname(os.path.abspath(__file__))
BICIM = "%d-%m-%Y"
TURLER = ["Zircon", "Cutback zircon", "Full zircon", "Laser metal", "Dolderli metal", "Implant", "Vizil", "Diğer"]
AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz",
         "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]


def yukle(ad):
    try:
        with open(os.path.join(KLASOR, ad), encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return []


def kaydet(ad, veri):
    yol = os.path.join(KLASOR, ad)
    with open(yol + ".tmp", "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, indent=2)
    os.replace(yol + ".tmp", yol)


def sayi(metin):
    x = float(metin.strip().replace(",", "."))
    if not math.isfinite(x) or x < 0:
        raise ValueError
    return x


def dis_sayisi(metin):
    x = int(metin.strip())
    if x <= 0:
        raise ValueError
    return x


def tarih(metin):
    return datetime.strptime(metin.strip(), BICIM).strftime(BICIM)


def eski_isi_cevir(k):
    # Önceki sürümde girilen işler: tutar satış sayılır, geliş fiyatı 0 olur.
    if "satis" in k:
        k.setdefault("dis_sayisi", 0)
        return k
    return {"doktor": k["klinik"], "tur": k["tur"], "alis": 0,
            "satis": k["adet"] * k["fiyat"], "dis_sayisi": k["adet"],
            "tarih": k["gelis"]}


MAVI, KOYU, ACIK, BEYAZ, YAZI = "#1565c0", "#0d47a1", "#e3f2fd", "#ffffff", "#10243e"


def tema_uygula(pencere):
    for ad in ("TkDefaultFont", "TkTextFont", "TkHeadingFont"):
        tkfont.nametofont(ad).configure(size=13)
    pencere.configure(background=BEYAZ)
    st = ttk.Style(pencere)
    st.theme_use("clam")
    st.configure(".", background=BEYAZ, foreground=YAZI, bordercolor="#90caf9",
                 lightcolor=BEYAZ, darkcolor=BEYAZ, focuscolor=MAVI)
    st.configure("TNotebook", borderwidth=0)
    st.configure("TNotebook.Tab", padding=(18, 9), background=ACIK, foreground=KOYU)
    st.map("TNotebook.Tab", background=[("selected", MAVI)], foreground=[("selected", BEYAZ)])
    st.configure("TButton", padding=(18, 8), background=MAVI, foreground=BEYAZ)
    st.map("TButton", background=[("active", KOYU)])
    for tur in ("TEntry", "TCombobox"):
        st.configure(tur, padding=6, fieldbackground=BEYAZ)
        st.map(tur, bordercolor=[("focus", MAVI)])
    satir = tkfont.nametofont("TkDefaultFont").metrics("linespace") + 12
    st.configure("Treeview", rowheight=satir, fieldbackground=BEYAZ)
    st.map("Treeview", background=[("selected", MAVI)], foreground=[("selected", BEYAZ)])
    st.configure("Treeview.Heading", background=KOYU, foreground=BEYAZ, padding=8)
    st.map("Treeview.Heading", background=[("active", MAVI)])


def serit(t):
    # Satırlar okunabilsin diye bir beyaz, bir açık mavi.
    t.tag_configure("cift", background=ACIK)
    for n, oge in enumerate(t.get_children()):
        t.item(oge, tags=("cift",) if n % 2 else ())


class Bolum:
    """Form + liste: hem işler hem diğer gelir/giderler için."""

    def __init__(self, program, baslik, dosya, liste, alanlar, sutunlar, satir, oku):
        self.program, self.dosya, self.liste = program, dosya, liste
        self.satir, self.oku = satir, oku
        s = program.sayfa(baslik)
        form = ttk.Frame(s)
        form.pack(fill="x")
        self.f = {}
        for n, (ad, secenekler) in enumerate(alanlar):
            ttk.Label(form, text=ad).grid(row=0, column=n, sticky="w", padx=4)
            w = (ttk.Combobox(form, values=secenekler, width=14, font="TkTextFont")
                 if secenekler is not None
                 else ttk.Entry(form, width=14, font="TkTextFont"))
            w.grid(row=1, column=n, sticky="ew", padx=4, pady=4)
            form.columnconfigure(n, weight=1)
            self.f[ad] = w
        self.f["Tarih"].insert(0, date.today().strftime(BICIM))
        dugme = ttk.Frame(s)
        dugme.pack(fill="x")
        ttk.Button(dugme, text="Ekle", command=self.ekle).pack(side="left", padx=4)
        ttk.Button(dugme, text="Seçileni sil", command=self.sil).pack(side="left", padx=4)
        self.t = program.tablo(s, sutunlar)

    def ekle(self):
        try:
            kayit = self.oku({ad: w.get().strip() for ad, w in self.f.items()})
        except ValueError:
            messagebox.showwarning("Hatalı bilgi", "Boş alan bırakmayın. Fiyatlar sayı, "
                                   "diş sayısı tam sayı, tarih GG-AA-YYYY olmalı.")
            return
        self.liste.append(kayit)
        kaydet(self.dosya, self.liste)
        for ad, w in self.f.items():
            if ad != "Tarih":
                w.delete(0, "end")
        self.program.yenile()

    def sil(self):
        secim = self.t.selection()
        if secim and messagebox.askyesno("Sil", "Seçili kayıt silinsin mi?"):
            self.liste.pop(int(secim[0]))
            kaydet(self.dosya, self.liste)
            self.program.yenile()

    def yenile(self):
        self.t.delete(*self.t.get_children())
        sirali = sorted(range(len(self.liste)), reverse=True,
                        key=lambda n: datetime.strptime(self.liste[n]["tarih"], BICIM))
        for n in sirali:
            self.t.insert("", "end", iid=str(n), values=self.satir(self.liste[n]))
        serit(self.t)


def is_oku(v):
    if not v["Doktor"] or not v["İş türü"]:
        raise ValueError
    adet = dis_sayisi(v["Diş sayısı"])
    return {"doktor": v["Doktor"], "tur": v["İş türü"],
            "alis": sayi(v["Geliş birim fiyatı"]) * adet,
            "satis": sayi(v["Satış birim fiyatı"]) * adet,
            "dis_sayisi": adet,
            "tarih": tarih(v["Tarih"])}


def diger_oku(oku_isim, oku_miktar):
    def oku(v):
        if not v["Açıklama"]:
            raise ValueError
        return {oku_isim: v["Açıklama"], oku_miktar: sayi(v["Miktar"]),
                "tarih": tarih(v["Tarih"])}
    return oku


class Program:
    def __init__(self, pencere):
        self.isler = [eski_isi_cevir(k) for k in yukle("isler.json")]
        # "is_id" taşıyan gelirler işlerden gelmiştir; iki kez sayılmaz.
        self.gelirler = [k for k in yukle("kazanclar.json") if "is_id" not in k]
        self.giderler = yukle("harcamalar.json")
        pencere.title("Diş Laboratuvarı Gelir-Gider")
        pencere.geometry("1150x760")
        tema_uygula(pencere)
        tk.Label(pencere, text="Diş Laboratuvarı Gelir-Gider", bg=MAVI, fg=BEYAZ,
                 font=("", 20, "bold"), anchor="w", padx=18, pady=12).pack(fill="x")
        self.sekmeler = ttk.Notebook(pencere)
        self.sekmeler.pack(fill="both", expand=True, padx=8, pady=8)

        self.bolumler = [Bolum(
            self, "İşler", "isler.json", self.isler,
            [("Doktor", []), ("İş türü", TURLER), ("Geliş birim fiyatı", None),
             ("Satış birim fiyatı", None), ("Diş sayısı", None), ("Tarih", None)],
            ["Tarih", "Doktor", "İş türü", "Diş sayısı", "Geliş", "Satış", "Kâr"],
            lambda k: (k["tarih"], k["doktor"], k["tur"], k["dis_sayisi"],
                       f"{k['alis']:.2f}", f"{k['satis']:.2f}",
                       f"{k['satis'] - k['alis']:.2f}"), is_oku)]
        doktor = self.bolumler[0].f["Doktor"]
        doktor.configure(postcommand=lambda: doktor.configure(
            values=sorted({k["doktor"] for k in self.isler})))

        for baslik, dosya, liste, isim, miktar in (
                ("Diğer gelirler", "kazanclar.json", self.gelirler, "gelirisim", "gelirmiktar"),
                ("Diğer giderler", "harcamalar.json", self.giderler, "isim", "miktar")):
            self.bolumler.append(Bolum(
                self, baslik, dosya, liste,
                [("Açıklama", None), ("Miktar", None), ("Tarih", None)],
                ["Tarih", "Açıklama", "Miktar (eur)"],
                lambda k, i=isim, m=miktar: (k["tarih"], k[i], f"{k[m]:.2f}"),
                diger_oku(isim, miktar)))

        s = self.sayfa("Aylık / yıllık rapor")
        ust = ttk.Frame(s)
        ust.pack(fill="x")
        ttk.Label(ust, text="Yıl:").pack(side="left", padx=4)
        self.yil = ttk.Entry(ust, width=8, font="TkTextFont")
        self.yil.insert(0, date.today().year)
        self.yil.pack(side="left")
        ttk.Button(ust, text="Göster", command=self.rapor).pack(side="left", padx=4)
        self.toplam = ttk.Label(s, font=("", 16, "bold"), foreground=KOYU)
        self.toplam.pack(side="bottom", anchor="w", padx=4, pady=6)
        self.t_rapor = self.tablo(s, ["Ay", "Diş sayısı", "Satış", "İş maliyeti", "Diğer gelir",
                                      "Diğer gider", "Net kâr"])
        self.yenile()

    def sayfa(self, ad):
        s = ttk.Frame(self.sekmeler, padding=8)
        self.sekmeler.add(s, text=ad)
        return s

    def tablo(self, ana, sutunlar):
        t = ttk.Treeview(ana, columns=sutunlar, show="headings", height=12)
        for b in sutunlar:
            t.heading(b, text=b)
            t.column(b, width=120)
        kaydirma = ttk.Scrollbar(ana, command=t.yview)
        t.configure(yscrollcommand=kaydirma.set)
        cubuk_alani = dict(side="right", fill="y", pady=8)
        kaydirma.pack(**cubuk_alani)
        t.pack(fill="both", expand=True, pady=8)
        return t

    def rapor(self):
        yil = self.yil.get().strip()
        self.t_rapor.delete(*self.t_rapor.get_children())
        toplamlar = [0] * 6
        for ay, ad in enumerate(AYLAR, 1):
            donem = f"-{ay:02d}-{yil}"

            def topla(liste, alan):
                return sum(k[alan] for k in liste if k["tarih"].endswith(donem))

            satis, alis = topla(self.isler, "satis"), topla(self.isler, "alis")
            dis_sayisi = sum(k.get("dis_sayisi", 0) for k in self.isler
                             if k["tarih"].endswith(donem))
            gelir = topla(self.gelirler, "gelirmiktar")
            gider = topla(self.giderler, "miktar")
            degerler = [dis_sayisi, satis, alis, gelir, gider,
                        satis - alis + gelir - gider]
            toplamlar = [a + b for a, b in zip(toplamlar, degerler)]
            parasal_degerler = [f"{d:.2f}" for d in degerler[1:]]
            self.t_rapor.insert("", "end", values=[ad, dis_sayisi] + parasal_degerler)
        serit(self.t_rapor)
        dis_sayisi, satis, alis, gelir, gider, net = toplamlar
        self.toplam.config(text=f"{yil} toplam diş sayısı: {dis_sayisi:.0f}    "
                                f"toplam gelir: {satis + gelir:.2f} eur    "
                                f"gider: {alis + gider:.2f} eur    net kâr: {net:.2f} eur")

    def yenile(self):
        for bolum in self.bolumler:
            bolum.yenile()
        self.rapor()


if __name__ == "__main__":
    pencere = tk.Tk()
    try:
        Program(pencere)
    except json.JSONDecodeError:
        messagebox.showerror("Dosya okunamadı", "Kayıt dosyalarından biri bozuk. "
                             "Verileri ezmemek için program kapatılıyor.")
        pencere.destroy()
    else:
        pencere.mainloop()
