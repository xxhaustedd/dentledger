"""Diş Laboratuvarı Gelir-Gider: işlerden kâr, aylık ve yıllık hesap."""
import csv
import json
import math
import os
import shutil
import sys
import time
import tkinter as tk
from datetime import date, datetime
from tkinter import font as tkfont
from tkinter import filedialog, messagebox, ttk

import kasa

KLASOR = os.path.dirname(sys.executable if getattr(sys, "frozen", False)
                         else os.path.abspath(__file__))
ESKI = ["isler.json", "kazanclar.json", "harcamalar.json", "tahsilat.json", "profil.json"]
VERI = ["veri.dat"]
KIRMIZI = "#c62828"
BICIM = "%d-%m-%Y"
TURLER = ["Zircon", "Cutback zircon", "Full zircon", "Laser metal", "Dolderli metal"]
AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz",
         "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]


DILLER = ["Türkçe", "English", "Македонски", "Shqip"]
PROFIL = {}
# Türkçe metin: (İngilizce, Makedonca, Arnavutça)
SOZLUK = {
    "Diş Laboratuvarı Gelir-Gider": ("Dental Lab Ledger", "Приходи и расходи на забна лабораторија", "Financat e laboratorit dentar"),
    "Doktor": ("Doctor", "Доктор", "Mjeku"),
    "İş türü": ("Job type", "Вид работа", "Lloji i punës"),
    "Diş sayısı": ("Teeth", "Број на заби", "Numri i dhëmbëve"),
    "Diş başı geliş": ("Cost per tooth", "Набавна по заб", "Kosto për dhëmb"),
    "Diş başı satış": ("Price per tooth", "Продажна по заб", "Çmimi për dhëmb"),
    "Tarih": ("Date", "Датум", "Data"),
    "Ekle": ("Add", "Додај", "Shto"),
    "Seçileni sil": ("Delete selected", "Избриши избрано", "Fshi të zgjedhurën"),
    "Sil": ("Delete", "Бришење", "Fshirje"),
    "Seçili kayıt silinsin mi?": ("Delete the selected record?", "Да се избрише избраниот запис?", "Të fshihet regjistrimi i zgjedhur?"),
    "Hatalı bilgi": ("Invalid input", "Погрешен внес", "Të dhëna të gabuara"),
    "Boş alan bırakmayın. Fiyatlar sayı, tarih GG-AA-YYYY olmalı.": (
        "Fill in all fields. Prices must be numbers, date DD-MM-YYYY.",
        "Пополнете ги сите полиња. Цените мора да се броеви, датумот ДД-ММ-ГГГГ.",
        "Plotësoni të gjitha fushat. Çmimet duhet të jenë numra, data DD-MM-VVVV."),
    "Geliş": ("Cost", "Набавна", "Kosto"),
    "Satış": ("Sales", "Продажба", "Shitje"),
    "Kâr": ("Profit", "Добивка", "Fitimi"),
    "İşler": ("Jobs", "Работи", "Punët"),
    "Diğer gelirler": ("Other income", "Други приходи", "Të ardhura të tjera"),
    "Diğer giderler": ("Other expenses", "Други расходи", "Shpenzime të tjera"),
    "Açıklama": ("Description", "Опис", "Përshkrimi"),
    "Miktar": ("Amount", "Износ", "Shuma"),
    "Aylık / yıllık rapor": ("Monthly / yearly report", "Месечен / годишен извештај", "Raporti mujor / vjetor"),
    "Yıl": ("Year", "Година", "Viti"),
    "Göster": ("Show", "Прикажи", "Shfaq"),
    "Ay": ("Month", "Месец", "Muaji"),
    "İş maliyeti": ("Job costs", "Трошоци за работи", "Kosto e punëve"),
    "Diğer gelir": ("Other income", "Друг приход", "Të ardhura tjera"),
    "Diğer gider": ("Other expense", "Друг расход", "Shpenzim tjetër"),
    "Net kâr": ("Net profit", "Нето добивка", "Fitimi neto"),
    "Toplam gelir": ("Total income", "Вкупен приход", "Të ardhurat totale"),
    "Toplam gider": ("Total expenses", "Вкупен расход", "Shpenzimet totale"),
    "Ocak": ("January", "Јануари", "Janar"), "Şubat": ("February", "Февруари", "Shkurt"),
    "Mart": ("March", "Март", "Mars"), "Nisan": ("April", "Април", "Prill"),
    "Mayıs": ("May", "Мај", "Maj"), "Haziran": ("June", "Јуни", "Qershor"),
    "Temmuz": ("July", "Јули", "Korrik"), "Ağustos": ("August", "Август", "Gusht"),
    "Eylül": ("September", "Септември", "Shtator"), "Ekim": ("October", "Октомври", "Tetor"),
    "Kasım": ("November", "Ноември", "Nëntor"), "Aralık": ("December", "Декември", "Dhjetor"),
    "Profil": ("Profile", "Профил", "Profili"),
    "Ad soyad": ("Full name", "Име и презиме", "Emri dhe mbiemri"),
    "Laboratuvar adı": ("Lab name", "Име на лабораторијата", "Emri i laboratorit"),
    "Telefon": ("Phone", "Телефон", "Telefoni"),
    "Adres": ("Address", "Адреса", "Adresa"),
    "Para birimi": ("Currency", "Валута", "Valuta"),
    "Dil": ("Language", "Јазик", "Gjuha"),
    "Güncelle": ("Update", "Ажурирај", "Përditëso"),
    "Vazgeç": ("Cancel", "Откажи", "Anulo"),
    "Ara": ("Search", "Пребарај", "Kërko"),
    "Temizle": ("Clear", "Исчисти", "Pastro"),
    "Başlangıç": ("From", "Од", "Nga"),
    "Bitiş": ("To", "До", "Deri"),
    "Tümü": ("All", "Сите", "Të gjitha"),
    "Analiz": ("Analysis", "Анализа", "Analiza"),
    "İş türüne göre": ("By job type", "По вид работа", "Sipas llojit të punës"),
    "Doktorlara göre": ("By doctor", "По доктор", "Sipas mjekut"),
    "Ciro": ("Revenue", "Промет", "Qarkullimi"),
    "Döküm": ("Statement", "Преглед", "Pasqyra"),
    "Fişi kaydet": ("Save statement", "Зачувај преглед", "Ruaj pasqyrën"),
    "CSV aktar (maliyet dahil)": ("Export CSV (with costs)", "Извези CSV (со трошоци)", "Eksporto CSV (me kosto)"),
    "Dosya kaydedildi.": ("File saved.", "Датотеката е зачувана.", "Skedari u ruajt."),
    "Dosya kaydedilemedi.": ("Could not save the file.", "Датотеката не може да се зачува.", "Skedari nuk u ruajt."),
    "Dönem": ("Period", "Период", "Periudha"),
    "Toplam": ("Total", "Вкупно", "Totali"),
    "Borç takibi": ("Debts", "Долгови", "Borxhet"),
    "Toplam iş": ("Total billed", "Вкупно работа", "Totali i punëve"),
    "Ödenen": ("Paid", "Платено", "E paguar"),
    "Kalan borç": ("Balance due", "Преостанат долг", "Borxhi i mbetur"),
    "Grafik": ("Chart", "Графикон", "Grafiku"),
    "Aylık net kâr": ("Monthly net profit", "Месечна нето добивка", "Fitimi neto mujor"),
    "Yedekle": ("Back up", "Направи копија", "Kopje rezervë"),
    "Geri yükle": ("Restore", "Врати копија", "Rikthe kopjen"),
    "Yedek alındı:": ("Backup saved:", "Копијата е зачувана:", "Kopja u ruajt:"),
    "İşlem yapılamadı.": ("The operation failed.", "Операцијата не успеа.", "Veprimi dështoi."),
    "Bu klasörde yedek bulunamadı.": ("No backup in this folder.", "Нема копија во оваа папка.", "Nuk ka kopje në këtë dosje."),
    "Mevcut kayıtların üzerine yazılsın mı?": ("Overwrite current records?", "Да се заменат сегашните записи?", "Të zëvendësohen regjistrimet aktuale?"),
    "Bu ay gelir": ("Income this month", "Приход овој месец", "Të ardhurat këtë muaj"),
    "Bu ay gider": ("Expenses this month", "Расход овој месец", "Shpenzimet këtë muaj"),
    "Bu ay net kâr": ("Net profit this month", "Добивка овој месец", "Fitimi këtë muaj"),
    "Bu ay diş sayısı": ("Teeth this month", "Заби овој месец", "Dhëmbë këtë muaj"),
    "Şifre belirleyin": ("Set a password", "Поставете лозинка", "Vendosni një fjalëkalim"),
    "Yeni şifre": ("New password", "Нова лозинка", "Fjalëkalimi i ri"),
    "Şifre tekrar": ("Repeat password", "Повторете ја лозинката", "Përsëriteni fjalëkalimin"),
    "Güvenlik sorusu (kendiniz yazın)": ("Security question (write your own)", "Безбедносно прашање (напишете свое)", "Pyetja e sigurisë (shkruani vetë)"),
    "Cevap": ("Answer", "Одговор", "Përgjigjja"),
    "Şifrenizi girin": ("Enter your password", "Внесете ја лозинката", "Shkruani fjalëkalimin"),
    "Şifre": ("Password", "Лозинка", "Fjalëkalimi"),
    "Giriş": ("Sign in", "Најави се", "Hyr"),
    "Şifremi unuttum": ("Forgot password", "Ја заборавив лозинката", "Harrova fjalëkalimin"),
    "Şifre yanlış.": ("Wrong password.", "Погрешна лозинка.", "Fjalëkalim i gabuar."),
    "Cevap yanlış.": ("Wrong answer.", "Погрешен одговор.", "Përgjigje e gabuar."),
    "Şifre en az 6 karakter olmalı.": ("Password needs at least 6 characters.", "Лозинката мора да има барем 6 знаци.", "Fjalëkalimi duhet të ketë së paku 6 shenja."),
    "Şifreler aynı değil.": ("Passwords do not match.", "Лозинките не се исти.", "Fjalëkalimet nuk përputhen."),
    "Güvenlik sorusu ve en az 3 harfli cevap girin.": ("Enter a question and an answer of 3+ letters.", "Внесете прашање и одговор од барем 3 букви.", "Shkruani pyetjen dhe përgjigjen me së paku 3 shkronja."),
    "Eski şifresiz kayıt dosyaları silinsin mi?": ("Delete the old unencrypted record files?", "Да се избришат старите нешифрирани датотеки?", "Të fshihen skedarët e vjetër të pashifruar?"),
    "Bu şifreyi bir yere not etmeyi unutmayın. Aksi takdirde programa erişemezseniz verileriniz de kaybolur.": (
        "Remember to write this password down. Otherwise, if you cannot access the program, your data will be lost too.",
        "Не заборавајте да ја запишете лозинката. Во спротивно, ако не можете да пристапите до програмата, ќе ги изгубите и податоците.",
        "Mos harroni ta shënoni fjalëkalimin. Përndryshe, nëse nuk mund të hyni në program, do të humbni edhe të dhënat."),
    "Cevabını yalnızca sizin bileceğiniz bir güvenlik sorusu seçin.": (
        "Choose a security question whose answer only you know.",
        "Изберете безбедносно прашање чиј одговор го знаете само вие.",
        "Zgjidhni një pyetje sigurie, përgjigjen e së cilës e dini vetëm ju."),
    "Kaydet": ("Save", "Зачувај", "Ruaj"),
}


def T(metin):
    dil = PROFIL.get("dil", DILLER[0])
    if dil == DILLER[0] or dil not in DILLER:
        return metin
    return SOZLUK[metin][DILLER.index(dil) - 1]


def para():
    return PROFIL.get("para", "EUR")


def yukle(ad):
    return kasa.oku(ad)


def kaydet(ad, veri):
    kasa.yaz(ad, veri)


def sayi(metin):
    x = float(metin.strip().replace(",", "."))
    if not math.isfinite(x) or x < 0:
        raise ValueError
    return x


def tarih(metin):
    return datetime.strptime(metin.strip(), BICIM).strftime(BICIM)


def eski_isi_cevir(k):
    # Önceki sürümde girilen işler: tutar satış sayılır, geliş fiyatı 0 olur.
    if "satis" in k:
        return k
    return {"doktor": k["klinik"], "tur": k["tur"], "alis": 0,
            "satis": k["adet"] * k["fiyat"], "tarih": k["gelis"]}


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
    st.configure("TNotebook.Tab", padding=(12, 9), background=ACIK, foreground=KOYU)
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
    st.layout("Gizli.TNotebook.Tab", [])
    st.configure("Gizli.TNotebook", borderwidth=0)
    for ad, renk, koyu in (("Sil", KIRMIZI, "#8e0000"), ("Gri", "#607d8b", "#455a64"),
                           ("Menu", KOYU, MAVI)):
        st.configure(ad + ".TButton", background=renk)
        st.map(ad + ".TButton", background=[("active", koyu)])
    st.configure("Menu.TButton", anchor="w", padding=(18, 12), bordercolor=KOYU)
    st.configure("Secili.Menu.TButton", background=BEYAZ, foreground=KOYU)
    st.map("Secili.Menu.TButton", background=[("active", BEYAZ)])


def serit(t):
    # Satırlar okunabilsin diye bir beyaz, bir açık mavi.
    t.tag_configure("cift", background=ACIK)
    for n, oge in enumerate(t.get_children()):
        t.item(oge, tags=("cift",) if n % 2 else ())


def yaz(kutu, deger):
    kutu.delete(0, "end")
    kutu.insert(0, deger)


def donemde(k, yil, ay):
    _, a, y = k["tarih"].split("-")
    return y == yil and (ay == T("Tümü") or int(a) == int(ay))


def is_doldur(k):
    adet = k.get("adet", 1)
    return {"Doktor": k["doktor"], "İş türü": k["tur"], "Diş sayısı": adet,
            "Diş başı geliş": round(k["alis"] / adet, 4),
            "Diş başı satış": round(k["satis"] / adet, 4), "Tarih": k["tarih"]}


def kopyala(kaynak, hedef):
    os.makedirs(hedef, exist_ok=True)
    for ad in VERI:
        yol = os.path.join(kaynak, ad)
        if os.path.exists(yol):
            shutil.copy2(yol, os.path.join(hedef, ad))


def damga():
    return datetime.now().strftime("%Y%m%d-%H%M%S")


def odeme_oku(v):
    if not v["Doktor"]:
        raise ValueError
    return {"doktor": v["Doktor"], "miktar": sayi(v["Miktar"]), "tarih": tarih(v["Tarih"])}


def renklendir(ana):
    for w in ana.winfo_children():
        if isinstance(w, ttk.Button):
            if w.cget("text") == T("Seçileni sil"):
                w.configure(style="Sil.TButton")
            elif w.cget("text") in (T("Vazgeç"), T("Temizle")):
                w.configure(style="Gri.TButton")
        renklendir(w)


class Bolum:
    """Form + liste: hem işler hem diğer gelir/giderler için."""

    def __init__(self, program, baslik, dosya, liste, alanlar, sutunlar, satir, oku, doldur):
        self.program, self.dosya, self.liste = program, dosya, liste
        self.satir, self.oku, self.doldur = satir, oku, doldur
        self.duzenlenen, self.suzgec = None, lambda k: True
        s = program.sayfa(baslik)
        form = ttk.Frame(s)
        form.pack(fill="x")
        self.f = {}
        for n, (ad, secenekler) in enumerate(alanlar):
            ttk.Label(form, text=T(ad)).grid(row=0, column=n, sticky="w", padx=4)
            w = (ttk.Combobox(form, values=secenekler, width=14, font="TkTextFont")
                 if secenekler is not None
                 else ttk.Entry(form, width=14, font="TkTextFont"))
            w.grid(row=1, column=n, sticky="ew", padx=4, pady=4)
            form.columnconfigure(n, weight=1)
            self.f[ad] = w
        self.f["Tarih"].insert(0, date.today().strftime(BICIM))
        dugme = ttk.Frame(s)
        dugme.pack(fill="x")
        self.ekle_dugmesi = ttk.Button(dugme, text=T("Ekle"), command=self.ekle)
        self.ekle_dugmesi.pack(side="left", padx=4)
        ttk.Button(dugme, text=T("Vazgeç"),
                   command=lambda: self.temizle(True)).pack(side="left", padx=4)
        ttk.Button(dugme, text=T("Seçileni sil"), command=self.sil).pack(side="left", padx=4)
        self.ust = ttk.Frame(s)
        self.ust.pack(fill="x")
        self.t = program.tablo(s, sutunlar)
        self.t.bind("<Double-1>", self.duzenle)

    def ekle(self):
        try:
            kayit = self.oku({ad: w.get().strip() for ad, w in self.f.items()})
        except ValueError:
            messagebox.showwarning(T("Hatalı bilgi"), T(
                "Boş alan bırakmayın. Fiyatlar sayı, tarih GG-AA-YYYY olmalı."))
            return
        duzenleme = self.duzenlenen is not None
        if duzenleme:
            self.liste[self.duzenlenen] = kayit
        else:
            self.liste.append(kayit)
        kaydet(self.dosya, self.liste)
        self.temizle(duzenleme)
        self.program.yenile()

    def temizle(self, tarih_de=False):
        self.duzenlenen = None
        self.ekle_dugmesi.config(text=T("Ekle"))
        for ad, w in self.f.items():
            if ad != "Tarih":
                w.delete(0, "end")
            elif tarih_de:
                yaz(w, date.today().strftime(BICIM))

    def duzenle(self, olay):
        oge = self.t.identify_row(olay.y)
        if oge:
            self.duzenlenen = int(oge)
            for ad, deger in self.doldur(self.liste[int(oge)]).items():
                yaz(self.f[ad], deger)
            self.ekle_dugmesi.config(text=T("Güncelle"))

    def sil(self):
        secim = self.t.selection()
        if secim and messagebox.askyesno(T("Sil"), T("Seçili kayıt silinsin mi?")):
            self.temizle(True)
            self.liste.pop(int(secim[0]))
            kaydet(self.dosya, self.liste)
            self.program.yenile()

    def yenile(self):
        self.t.delete(*self.t.get_children())
        sirali = sorted((n for n, k in enumerate(self.liste) if self.suzgec(k)), reverse=True,
                        key=lambda n: datetime.strptime(self.liste[n]["tarih"], BICIM))
        for n in sirali:
            self.t.insert("", "end", iid=str(n), values=self.satir(self.liste[n]))
        serit(self.t)


def is_oku(v):
    if not v["Doktor"] or not v["İş türü"]:
        raise ValueError
    adet = int(v["Diş sayısı"])
    if adet < 1:
        raise ValueError
    # alis ve satis toplam tutardır: diş başı fiyat x diş sayısı
    return {"doktor": v["Doktor"], "tur": v["İş türü"], "adet": adet,
            "alis": round(adet * sayi(v["Diş başı geliş"]), 2),
            "satis": round(adet * sayi(v["Diş başı satış"]), 2),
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
        PROFIL.clear()
        PROFIL.update(yukle("profil.json") or {})
        self.pencere = pencere
        self.isler = [eski_isi_cevir(k) for k in yukle("isler.json")]
        # "is_id" taşıyan gelirler işlerden gelmiştir; iki kez sayılmaz.
        self.gelirler = [k for k in yukle("kazanclar.json") if "is_id" not in k]
        self.giderler = yukle("harcamalar.json")
        self.tahsilatlar = yukle("tahsilat.json")
        pencere.title(T("Diş Laboratuvarı Gelir-Gider"))
        tema_uygula(pencere)
        tk.Label(pencere, text=PROFIL.get("lab") or T("Diş Laboratuvarı Gelir-Gider"), bg=MAVI, fg=BEYAZ,
                 font=("", 20, "bold"), anchor="w", padx=18, pady=12).pack(fill="x")
        yan = tk.Frame(pencere, bg=KOYU)
        yan.pack(side="left", fill="y")
        sag = ttk.Frame(pencere)
        sag.pack(fill="both", expand=True)
        self.kart_kur(sag)
        self.sekmeler = ttk.Notebook(sag, style="Gizli.TNotebook")
        self.sekmeler.pack(fill="both", expand=True, padx=8, pady=8)

        self.bolumler = [Bolum(
            self, "İşler", "isler.json", self.isler,
            [("Doktor", []), ("İş türü", TURLER), ("Diş sayısı", None),
             ("Diş başı geliş", None), ("Diş başı satış", None), ("Tarih", None)],
            [T(x) for x in ("Tarih", "Doktor", "İş türü", "Diş sayısı", "Geliş", "Satış", "Kâr")],
            lambda k: (k["tarih"], k["doktor"], k["tur"], k.get("adet", 1), f"{k['alis']:.2f}",
                       f"{k['satis']:.2f}", f"{k['satis'] - k['alis']:.2f}"), is_oku, is_doldur)]
        self.suzgec_kur(self.bolumler[0])
        doktor = self.bolumler[0].f["Doktor"]
        doktor.configure(postcommand=lambda: doktor.configure(
            values=sorted({k["doktor"] for k in self.isler})))

        for baslik, dosya, liste, isim, miktar in (
                ("Diğer gelirler", "kazanclar.json", self.gelirler, "gelirisim", "gelirmiktar"),
                ("Diğer giderler", "harcamalar.json", self.giderler, "isim", "miktar")):
            self.bolumler.append(Bolum(
                self, baslik, dosya, liste,
                [("Açıklama", None), ("Miktar", None), ("Tarih", None)],
                [T("Tarih"), T("Açıklama"), f"{T('Miktar')} ({para()})"],
                lambda k, i=isim, m=miktar: (k["tarih"], k[i], f"{k[m]:.2f}"),
                diger_oku(isim, miktar),
                lambda k, i=isim, m=miktar: {"Açıklama": k[i], "Miktar": k[m],
                                             "Tarih": k["tarih"]}))

        borc = Bolum(
            self, "Borç takibi", "tahsilat.json", self.tahsilatlar,
            [("Doktor", []), ("Miktar", None), ("Tarih", None)],
            [T("Tarih"), T("Doktor"), f"{T('Ödenen')} ({para()})"],
            lambda k: (k["tarih"], k["doktor"], f"{k['miktar']:.2f}"), odeme_oku,
            lambda k: {"Doktor": k["doktor"], "Miktar": k["miktar"], "Tarih": k["tarih"]})
        self.bolumler.append(borc)
        secim = borc.f["Doktor"]
        secim.configure(postcommand=lambda: secim.configure(
            values=sorted({k["doktor"] for k in self.isler})))
        self.t_borc = self.tablo(borc.ust, [T(x) for x in (
            "Doktor", "Toplam iş", "Ödenen", "Kalan borç")])
        self.t_borc.configure(height=5)

        s = self.sayfa("Aylık / yıllık rapor")
        yil_metni = T("Yıl") + ":"
        ust = ttk.Frame(s)
        ust.pack(fill="x")
        ttk.Label(ust, text=yil_metni).pack(side="left", padx=4)
        self.yil = ttk.Entry(ust, width=8, font="TkTextFont")
        self.yil.insert(0, date.today().year)
        self.yil.pack(side="left")
        ttk.Button(ust, text=T("Göster"), command=self.rapor).pack(side="left", padx=4)
        self.toplam = ttk.Label(s, font=("", 16, "bold"), foreground=KOYU)
        self.toplam.pack(side="bottom", anchor="w", padx=4, pady=6)
        self.t_rapor = self.tablo(s, [T(x) for x in (
            "Ay", "Satış", "İş maliyeti", "Diğer gelir", "Diğer gider", "Net kâr")])
        self.grafik_sekmesi()
        self.analiz_sekmesi()
        self.dokum_sekmesi()
        self.profil_sekmesi()
        self.menu_kur(yan)
        renklendir(pencere)
        self.yenile()

    def sayfa(self, ad):
        s = ttk.Frame(self.sekmeler, padding=8)
        self.sekmeler.add(s, text=T(ad))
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
        toplamlar = [0] * 5
        self.netler = []
        for ay, ad in enumerate(AYLAR, 1):
            donem = f"-{ay:02d}-{yil}"

            def topla(liste, alan):
                return sum(k[alan] for k in liste if k["tarih"].endswith(donem))

            satis, alis = topla(self.isler, "satis"), topla(self.isler, "alis")
            gelir = topla(self.gelirler, "gelirmiktar")
            gider = topla(self.giderler, "miktar")
            degerler = [satis, alis, gelir, gider, satis - alis + gelir - gider]
            toplamlar = [a + b for a, b in zip(toplamlar, degerler)]
            self.netler.append(degerler[4])
            self.t_rapor.insert("", "end", values=[T(ad)] + [f"{d:.2f}" for d in degerler])
        serit(self.t_rapor)
        self.ciz_grafik()
        satis, alis, gelir, gider, net = toplamlar
        self.toplam.config(text=f"{yil}    {T('Toplam gelir')}: {satis + gelir:.2f} {para()}    "
                                f"{T('Toplam gider')}: {alis + gider:.2f} {para()}    "
                                f"{T('Net kâr')}: {net:.2f} {para()}")

    # 2) süzme
    def suzgec_kur(self, b):
        kutular = []
        for n, ad in enumerate(("Doktor", "İş türü", "Başlangıç", "Bitiş")):
            ttk.Label(b.ust, text=T(ad)).grid(row=0, column=n, sticky="w", padx=4)
            w = (ttk.Combobox(b.ust, values=[""] + TURLER, width=14, font="TkTextFont")
                 if ad == "İş türü" else ttk.Entry(b.ust, width=14, font="TkTextFont"))
            w.grid(row=1, column=n, padx=4, pady=4)
            kutular.append(w)

        def uygula():
            doktor, tur, bas, bit = (w.get().strip() for w in kutular)
            try:
                bas = datetime.strptime(bas, BICIM) if bas else datetime.min
                bit = datetime.strptime(bit, BICIM) if bit else datetime.max
            except ValueError:
                messagebox.showwarning(T("Hatalı bilgi"), "DD-MM-YYYY")
                return
            b.suzgec = lambda k: (
                doktor.lower() in k["doktor"].lower() and tur in ("", k["tur"])
                and bas <= datetime.strptime(k["tarih"], BICIM) <= bit)
            b.temizle(True)
            b.yenile()

        def sifirla():
            for w in kutular:
                w.delete(0, "end")
            uygula()

        for n, (ad, komut) in enumerate((("Ara", uygula), ("Temizle", sifirla)), 4):
            ttk.Button(b.ust, text=T(ad), command=komut).grid(row=1, column=n, padx=4)

    def donem_satiri(self, s):
        ust = ttk.Frame(s)
        ust.pack(fill="x")
        kutular = []
        for ad, degerler, ilk in (
                ("Yıl", [], date.today().year),
                ("Ay", [T("Tümü")] + [str(a) for a in range(1, 13)], T("Tümü"))):
            ttk.Label(ust, text=T(ad) + ":").pack(side="left", padx=4)
            w = ttk.Combobox(ust, values=degerler, width=8, font="TkTextFont")
            w.set(ilk)
            if degerler:
                w.configure(state="readonly")
            w.pack(side="left", padx=4)
            kutular.append(w)
        return ust, kutular

    # 3) kırılım
    def analiz_sekmesi(self):
        s = self.sayfa("Analiz")
        ust, self.an = self.donem_satiri(s)
        ttk.Button(ust, text=T("Göster"), command=self.analiz).pack(side="left", padx=8)
        self.kirilim = []
        for baslik, alan, ad in (("İş türüne göre", "tur", "İş türü"),
                                 ("Doktorlara göre", "doktor", "Doktor")):
            ttk.Label(s, text=T(baslik), font=("", 15, "bold"),
                      foreground=KOYU).pack(anchor="w", pady=(8, 0))
            kutu = ttk.Frame(s)
            kutu.pack(fill="both", expand=True)
            t = self.tablo(kutu, [T(x) for x in (ad, "Diş sayısı", "Ciro", "Net kâr")])
            t.configure(height=4)
            self.kirilim.append((t, alan))

    def analiz(self):
        yil, ay = (w.get().strip() for w in self.an)
        for t, alan in self.kirilim:
            toplam = {}
            for k in self.isler:
                if donemde(k, yil, ay):
                    d = toplam.setdefault(k[alan], [0, 0, 0])
                    d[0] += k.get("adet", 1)
                    d[1] += k["satis"]
                    d[2] += k["satis"] - k["alis"]
            t.delete(*t.get_children())
            for ad, (dis, ciro, kar) in sorted(toplam.items(), key=lambda x: -x[1][2]):
                t.insert("", "end", values=(ad, dis, f"{ciro:.2f}", f"{kar:.2f}"))
            serit(t)

    # 4 ve 5) döküm, dışa aktarma
    def dokum_sekmesi(self):
        s = self.sayfa("Döküm")
        ust, self.dk = self.donem_satiri(s)
        ttk.Label(ust, text=T("Doktor") + ":").pack(side="left", padx=4)
        doktor = ttk.Combobox(ust, width=18, state="readonly", font="TkTextFont")
        doktor.configure(postcommand=lambda: doktor.configure(
            values=[T("Tümü")] + sorted({k["doktor"] for k in self.isler})))
        doktor.set(T("Tümü"))
        doktor.pack(side="left", padx=4)
        self.dk.append(doktor)
        dugme = ttk.Frame(s)
        dugme.pack(fill="x", pady=8)
        for ad, komut in (("Göster", self.dokum), ("Fişi kaydet", self.fis_kaydet),
                          ("CSV aktar (maliyet dahil)", self.csv_aktar)):
            ttk.Button(dugme, text=T(ad), command=komut).pack(side="left", padx=4)
        self.fis = tk.Text(s, font=("Courier New", 12), bg=BEYAZ, fg=YAZI, wrap="none")
        self.fis.pack(fill="both", expand=True)

    def secili_isler(self):
        yil, ay, doktor = (w.get().strip() for w in self.dk)
        isler = [k for k in self.isler if donemde(k, yil, ay)
                 and doktor in (T("Tümü"), k["doktor"])]
        isler.sort(key=lambda k: datetime.strptime(k["tarih"], BICIM))
        return yil, ay, doktor, isler

    def dokum(self):
        # Doktora verilecek fiş: maliyet ve kâr yazılmaz.
        yil, ay, doktor, isler = self.secili_isler()
        satirlar = [PROFIL[a] for a in ("lab", "ad", "telefon", "adres") if PROFIL.get(a)]
        donem = yil if ay == T("Tümü") else f"{int(ay):02d}-{yil}"
        satirlar += ["", f"{T('Doktor')}: {doktor}", f"{T('Dönem')}: {donem}", "-" * 56]
        for k in isler:
            satirlar.append(f"{k['tarih']}  {k['tur']:<18}{k.get('adet', 1):>4}"
                            f"{k['satis']:>14.2f}")
            if doktor == T("Tümü"):
                satirlar.append(f"            {k['doktor']}")
        satirlar += ["-" * 56, f"{T('Diş sayısı')}: {sum(k.get('adet', 1) for k in isler)}",
                     f"{T('Toplam')}: {sum(k['satis'] for k in isler):.2f} {para()}"]
        if doktor != T("Tümü"):
            is_, odenen = self.borclar().get(doktor, (0, 0))
            satirlar.append(f"{T('Kalan borç')}: {is_ - odenen:.2f} {para()}")
        self.fis.config(state="normal")
        self.fis.delete("1.0", "end")
        self.fis.insert("1.0", "\n".join(satirlar))
        self.fis.config(state="disabled")

    def dosyaya_yaz(self, uzanti, yazici):
        yil = self.dk[0].get().strip()
        yol = filedialog.asksaveasfilename(defaultextension=uzanti,
                                           initialfile=f"dokum-{yil}{uzanti}")
        if not yol:
            return
        try:
            with open(yol, "w", encoding="utf-8-sig", newline="") as f:
                yazici(f)
        except OSError:
            messagebox.showerror("CSV / TXT", T("Dosya kaydedilemedi."))
            return
        messagebox.showinfo("CSV / TXT", T("Dosya kaydedildi."))

    def fis_kaydet(self):
        self.dokum()
        self.dosyaya_yaz(".txt", lambda f: f.write(self.fis.get("1.0", "end")))

    def csv_aktar(self):
        yil, ay, doktor, isler = self.secili_isler()

        def s(x):
            return f"{x:.2f}".replace(".", ",")

        satirlar = [[T(x) for x in ("Tarih", "Doktor", "İş türü", "Diş sayısı",
                                    "Geliş", "Satış", "Kâr")]]
        satirlar += [[k["tarih"], k["doktor"], k["tur"], k.get("adet", 1), s(k["alis"]),
                      s(k["satis"]), s(k["satis"] - k["alis"])] for k in isler]
        if doktor == T("Tümü"):
            for liste, isim, alan, ad, isaret in (
                    (self.gelirler, "gelirisim", "gelirmiktar", "Diğer gelir", 1),
                    (self.giderler, "isim", "miktar", "Diğer gider", -1)):
                for k in liste:
                    if donemde(k, yil, ay):
                        m = k[alan]
                        satirlar.append([k["tarih"], k[isim], T(ad), "",
                                         s(m) if isaret < 0 else "",
                                         s(m) if isaret > 0 else "", s(isaret * m)])
        self.dosyaya_yaz(".csv", lambda f: csv.writer(f, delimiter=";").writerows(satirlar))

    def borclar(self):
        d = {}
        for k in self.isler:
            d.setdefault(k["doktor"], [0, 0])[0] += k["satis"]
        for k in self.tahsilatlar:
            d.setdefault(k["doktor"], [0, 0])[1] += k["miktar"]
        return d

    def kart_kur(self, ana):
        kutu = ttk.Frame(ana)
        kutu.pack(fill="x", padx=8, pady=(10, 0))
        self.kartlar = []
        for n, ad in enumerate(("Bu ay gelir", "Bu ay gider", "Bu ay net kâr",
                                "Bu ay diş sayısı", "Kalan borç")):
            k = tk.Frame(kutu, bg=ACIK, padx=12, pady=8)
            k.grid(row=0, column=n, sticky="nsew", padx=4)
            kutu.columnconfigure(n, weight=1, uniform="kart")
            tk.Label(k, text=T(ad), bg=ACIK, fg=YAZI, font=("", 10)).pack(anchor="w")
            deger = tk.Label(k, bg=ACIK, fg=KOYU, font=("", 18, "bold"))
            deger.pack(anchor="w")
            self.kartlar.append(deger)

    def borc_yenile(self):
        borclar = self.borclar()
        self.t_borc.delete(*self.t_borc.get_children())
        for ad, (toplam, odenen) in sorted(borclar.items(), key=lambda x: x[1][1] - x[1][0]):
            self.t_borc.insert("", "end", values=(
                ad, f"{toplam:.2f}", f"{odenen:.2f}", f"{toplam - odenen:.2f}"))
        serit(self.t_borc)
        ay = date.today().strftime("-%m-%Y")

        def topla(liste, alan):
            return sum(k[alan] for k in liste if k["tarih"].endswith(ay))

        gelir = topla(self.isler, "satis") + topla(self.gelirler, "gelirmiktar")
        gider = topla(self.isler, "alis") + topla(self.giderler, "miktar")
        dis = sum(k.get("adet", 1) for k in self.isler if k["tarih"].endswith(ay))
        kalan = sum(max(t - o, 0) for t, o in borclar.values())
        for etiket, metin in zip(self.kartlar, (
                f"{gelir:.2f}", f"{gider:.2f}", f"{gelir - gider:.2f}", dis, f"{kalan:.2f}")):
            etiket.config(text=metin)

    def grafik_sekmesi(self):
        s = self.sayfa("Grafik")
        self.netler = [0] * 12
        self.cizim = tk.Canvas(s, bg=BEYAZ, highlightthickness=0)
        self.cizim.pack(fill="both", expand=True)
        self.cizim.bind("<Configure>", lambda e: self.ciz_grafik())

    def ciz_grafik(self):
        c = self.cizim
        c.delete("all")
        g, y = c.winfo_width(), c.winfo_height()
        if g < 100 or y < 150 or len(self.netler) != 12:
            return
        c.create_text(12, 16, anchor="w", fill=KOYU, font=("", 15, "bold"),
                      text=f"{T('Aylık net kâr')} {self.yil.get()} ({para()})")
        ust, alt = max(0, *self.netler), min(0, *self.netler)
        olcek = (y - 120) / ((ust - alt) or 1)
        sifir, adim = 70 + ust * olcek, g / 12
        for i, net in enumerate(self.netler):
            x, tepe = i * adim, sifir - net * olcek
            c.create_rectangle(x + adim * .2, min(tepe, sifir), x + adim * .8,
                               max(tepe, sifir), width=0, fill=MAVI if net >= 0 else KIRMIZI)
            c.create_text(x + adim / 2, min(tepe, sifir) - 12, text=f"{net:.0f}", fill=YAZI)
            c.create_text(x + adim / 2, y - 18, text=T(AYLAR[i])[:3], fill=YAZI)
        c.create_line(0, sifir, g, sifir, fill=KOYU)

    def menu_kur(self, yan):
        dugmeler = []
        for sayfa in self.sekmeler.tabs():
            b = ttk.Button(yan, text=self.sekmeler.tab(sayfa, "text"),
                           command=lambda x=sayfa: self.sekmeler.select(x))
            b.pack(fill="x")
            dugmeler.append(b)

        def boya(_=None):
            secili = self.sekmeler.index("current")
            for n, b in enumerate(dugmeler):
                b.configure(style="Secili.Menu.TButton" if n == secili else "Menu.TButton")

        self.sekmeler.bind("<<NotebookTabChanged>>", boya)
        boya()
        for ad, komut in (("Geri yükle", self.geri_yukle), ("Yedekle", self.yedekle)):
            ttk.Button(yan, text=T(ad), style="Menu.TButton",
                       command=komut).pack(side="bottom", fill="x")

    def yedekle(self):
        yer = filedialog.askdirectory()
        if not yer:
            return
        hedef = os.path.join(yer, "dentledger-yedek-" + damga())
        try:
            kopyala(kasa.DIZIN, hedef)
        except OSError:
            messagebox.showerror("DentLedger", T("İşlem yapılamadı."))
            return
        messagebox.showinfo("DentLedger", f"{T('Yedek alındı:')}\n{hedef}")

    def geri_yukle(self):
        yer = filedialog.askdirectory()
        if not yer:
            return
        kaynak = os.path.join(yer, VERI[0])
        try:
            if not os.path.exists(kaynak) or os.path.samefile(yer, kasa.DIZIN):
                messagebox.showwarning("DentLedger", T("Bu klasörde yedek bulunamadı."))
                return
            kasa.kontrol(kaynak)
            if not messagebox.askyesno("DentLedger", T("Mevcut kayıtların üzerine yazılsın mı?")):
                return
            kopyala(kasa.DIZIN, os.path.join(kasa.DIZIN, "geri-yukleme-oncesi-" + damga()))
            kopyala(yer, kasa.DIZIN)
        except (OSError, ValueError):
            messagebox.showerror("DentLedger", T("İşlem yapılamadı."))
            return

        def bastan():
            # Yedeğin kendi şifresi sorulur.
            self.pencere.withdraw()
            for w in self.pencere.winfo_children():
                w.destroy()
            if not kasa.giris(self.pencere, T):
                self.pencere.destroy()
                return
            goster(self.pencere)
            Program(self.pencere)

        self.pencere.after(10, bastan)

    def profil_sekmesi(self):
        s = self.sayfa("Profil")
        kutular = {}
        for n, (anahtar, ad) in enumerate((
                ("ad", "Ad soyad"), ("lab", "Laboratuvar adı"), ("telefon", "Telefon"),
                ("adres", "Adres"), ("para", "Para birimi"), ("dil", "Dil"))):
            ttk.Label(s, text=T(ad)).grid(row=n, column=0, sticky="w", padx=8, pady=6)
            if anahtar in ("para", "dil"):
                w = ttk.Combobox(s, width=32, state="readonly", font="TkTextFont",
                                 values=DILLER if anahtar == "dil" else ["EUR", "MKD", "ALL", "TRY"])
                w.set(PROFIL.get(anahtar, DILLER[0] if anahtar == "dil" else "EUR"))
            else:
                w = ttk.Entry(s, width=34, font="TkTextFont")
                w.insert(0, PROFIL.get(anahtar, ""))
            w.grid(row=n, column=1, sticky="w", pady=6)
            kutular[anahtar] = w

        def yeniden_kur():
            for w in self.pencere.winfo_children():
                w.destroy()
            yeni = Program(self.pencere)
            yeni.sekmeler.select(yeni.sekmeler.tabs()[-1])

        def profili_kaydet():
            kaydet("profil.json", {a: w.get().strip() for a, w in kutular.items()})
            self.pencere.after(10, yeniden_kur)

        ttk.Button(s, text=T("Kaydet"), command=profili_kaydet).grid(
            row=6, column=1, sticky="w", pady=12)

    def yenile(self):
        for bolum in self.bolumler:
            bolum.yenile()
        self.rapor()
        self.analiz()
        self.dokum()
        self.borc_yenile()


def goster(pencere):
    pencere.deiconify()
    try:
        pencere.state("zoomed")
    except tk.TclError:
        pass


def ilk_kurulum(pencere):
    # Önceki sürümün şifresiz dosyaları varsa şifreli dosyaya aktarılır.
    eski = {}
    for ad in ESKI:
        yol = os.path.join(KLASOR, ad)
        if os.path.exists(yol):
            with open(yol, encoding="utf-8") as f:
                eski[ad] = json.load(f)
    PROFIL.update(eski.get("profil.json", {}))
    PROFIL["dil"] = kasa.dil_sec(pencere, ["English", "Türkçe", "Македонски", "Shqip"])
    if not PROFIL["dil"]:
        return False
    if not kasa.kur(pencere, T, {**eski, "profil.json": dict(PROFIL)}):
        return False
    if eski and messagebox.askyesno("DentLedger", T("Eski şifresiz kayıt dosyaları silinsin mi?")):
        for ad in eski:
            os.remove(os.path.join(KLASOR, ad))
    return True


def otomatik_kilit(pencere, sure=600):
    son, kilitli = [time.monotonic()], [False]

    def hareket(_=None):
        son[0] = time.monotonic()

    for olay in ("<Key>", "<Button>", "<Motion>", "<MouseWheel>"):
        pencere.bind_all(olay, hareket, add="+")

    def denetle():
        if not kilitli[0] and time.monotonic() - son[0] >= sure:
            kilitli[0] = True
            pencere.withdraw()  # ekrandaki bilgiler kaybolmaz, yalnızca gizlenir
            if not kasa.giris(pencere, T):
                pencere.destroy()
                return
            goster(pencere)
            hareket()
            kilitli[0] = False
        pencere.after(5000, denetle)

    denetle()


if __name__ == "__main__":
    pencere = tk.Tk()
    pencere.geometry("1280x800")
    # .exe içinde logo, PyInstaller'ın geçici klasöründen okunur.
    ikon = os.path.join(getattr(sys, "_MEIPASS", KLASOR), "logo.ico")
    try:
        pencere.iconbitmap(default=ikon)
    except tk.TclError:
        pass
    tema_uygula(pencere)
    pencere.withdraw()
    PROFIL["dil"] = kasa.dil() if os.path.exists(kasa.YOL) else "English"
    try:
        if os.path.exists(kasa.YOL):
            acildi = kasa.giris(pencere, T)
        else:
            acildi = ilk_kurulum(pencere)
        if acildi:
            goster(pencere)
            Program(pencere)
            otomatik_kilit(pencere)
    except (OSError, ValueError):
        messagebox.showerror("DentLedger", T("İşlem yapılamadı."))
        acildi = False
    if not acildi:
        pencere.destroy()
    else:
        pencere.mainloop()
