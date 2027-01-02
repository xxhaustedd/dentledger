"""Şifreli kayıt dosyası ve giriş ekranları."""
import base64
import hashlib
import json
import os
import tkinter as tk
from tkinter import messagebox, ttk

from cryptography.fernet import Fernet, InvalidToken

DIZIN = os.path.join(os.getenv("APPDATA") or os.path.expanduser("~"), "DentLedger")
YOL = os.path.join(DIZIN, "veri.dat")
_fernet, _kasa, _veri = None, {}, {}


def _turet(metin, tuz):
    ham = hashlib.pbkdf2_hmac("sha256", metin.encode(), bytes.fromhex(tuz), 600_000)
    return Fernet(base64.urlsafe_b64encode(ham))


def _sar(metin, anahtar):
    # Ana anahtarı şifreden (veya güvenlik cevabından) türetilen anahtarla saklar.
    tuz = os.urandom(16).hex()
    return [tuz, _turet(metin, tuz).encrypt(anahtar).decode()]


def _coz(metin, sarili):
    return _turet(metin, sarili[0]).decrypt(sarili[1].encode())


def _diske():
    os.makedirs(DIZIN, exist_ok=True)
    _kasa["veri"] = _fernet.encrypt(json.dumps(_veri).encode()).decode()
    with open(YOL + ".tmp", "w", encoding="utf-8") as f:
        json.dump(_kasa, f)
    os.replace(YOL + ".tmp", YOL)


def kontrol(yol=YOL):
    with open(yol, encoding="utf-8") as f:
        kasa = json.load(f)
    if not isinstance(kasa, dict) or not {"sifre", "cevap", "soru", "veri"} <= set(kasa):
        raise ValueError("bozuk dosya")
    return kasa


def dil():
    try:
        return kontrol().get("dil", "")
    except (OSError, ValueError):
        return ""


def oku(ad):
    return json.loads(json.dumps(_veri.get(ad, [])))


def yaz(ad, veri):
    _veri[ad] = veri
    if ad == "profil.json":
        _kasa["dil"] = veri.get("dil", "")  # giriş ekranının dili
    _diske()


def _ac_anahtarla(anahtar):
    global _fernet, _veri
    _fernet = Fernet(anahtar)
    _veri = json.loads(_fernet.decrypt(_kasa["veri"].encode()))
    profil = _veri.get("profil.json", {})
    if isinstance(profil, dict) and profil.get("dil") in (
            "Türkçe", "English", "Македонски", "Shqip"):
        _kasa["dil"] = profil["dil"]
        _diske()


def _ortala(w):
    w.update_idletasks()  # pencerenin gerçek boyutu hesaplansın
    x = (w.winfo_screenwidth() - w.winfo_reqwidth()) // 2
    y = (w.winfo_screenheight() - w.winfo_reqheight()) // 2
    w.geometry(f"+{max(x, 0)}+{max(y, 0)}")


def _zemin(pencere):
    return ttk.Style(pencere).lookup(".", "background") or "#ffffff"


def _form(pencere, baslik, alanlar, dugmeler, uyari=""):
    """alanlar: (etiket, gizli_mi). dugmeler: (metin, işlev); işlev True dönerse kapanır."""
    w = tk.Toplevel(pencere, bg=_zemin(pencere), padx=28, pady=22)
    w.title("DentLedger")
    w.resizable(False, False)
    sonuc = []
    ttk.Label(w, text=baslik, font=("", 16, "bold"), wraplength=420).pack(pady=(0, 12))
    if uyari:
        ttk.Label(w, text=uyari, wraplength=420, foreground="#c62828",
                  font=("", 12, "bold")).pack(anchor="w", pady=(0, 12))
    kutular = []
    for etiket, gizli in alanlar:
        ttk.Label(w, text=etiket, wraplength=420).pack(anchor="w")
        e = ttk.Entry(w, width=36, show="•" if gizli else "", font="TkTextFont")
        e.pack(fill="x", pady=(0, 8))
        kutular.append(e)

    def calistir(islev):
        if islev(w, [k.get() for k in kutular]):
            sonuc.append(True)
            w.destroy()

    for metin, islev in dugmeler:
        ttk.Button(w, text=metin, command=lambda i=islev: calistir(i)).pack(fill="x", pady=3)
    w.bind("<Return>", lambda _: calistir(dugmeler[0][1]))
    _ortala(w)
    w.wait_visibility()
    w.grab_set()
    kutular[0].focus_force()
    pencere.wait_window(w)
    return bool(sonuc)


def _uyar(w, T, metin):
    messagebox.showwarning("DentLedger", T(metin), parent=w)


def _gecerli(w, T, sifre, tekrar):
    if len(sifre) < 6:
        _uyar(w, T, "Şifre en az 6 karakter olmalı.")
    elif sifre != tekrar:
        _uyar(w, T, "Şifreler aynı değil.")
    else:
        return True
    return False


def dil_sec(pencere, diller):
    """İlk açılışta dil sorar; pencere kapatılırsa boş döner."""
    w = tk.Toplevel(pencere, bg=_zemin(pencere), padx=36, pady=24)
    w.title("DentLedger")
    w.resizable(False, False)
    sonuc = [""]
    ttk.Label(w, text="Language · Dil · Јазик · Gjuha",
              font=("", 16, "bold")).pack(pady=(0, 16))

    def sec(dil):
        sonuc[0] = dil
        w.destroy()

    for dil in diller:
        ttk.Button(w, text=dil, command=lambda d=dil: sec(d)).pack(fill="x", pady=4)
    _ortala(w)
    w.wait_visibility()
    w.grab_set()
    w.focus_force()
    pencere.wait_window(w)
    return sonuc[0]


def kur(pencere, T, ilk_veri):
    def tamam(w, v):
        global _fernet, _kasa, _veri
        sifre, tekrar, soru, cevap = v
        if not _gecerli(w, T, sifre, tekrar):
            return False
        cevap = cevap.strip().casefold()
        if not soru.strip() or len(cevap) < 3:
            _uyar(w, T, "Güvenlik sorusu ve en az 3 harfli cevap girin.")
            return False
        anahtar = Fernet.generate_key()
        _fernet, _veri = Fernet(anahtar), dict(ilk_veri)
        _kasa = {"sifre": _sar(sifre, anahtar), "cevap": _sar(cevap, anahtar),
                 "soru": soru.strip(), "dil": _veri.get("profil.json", {}).get("dil", "")}
        _diske()
        return True

    return _form(pencere, T("Şifre belirleyin"),
                 [(T("Yeni şifre"), True), (T("Şifre tekrar"), True),
                  (T("Güvenlik sorusu (kendiniz yazın)"), False), (T("Cevap"), True)],
                 [(T("Kaydet"), tamam)],
                 uyari=T("Bu şifreyi bir yere not etmeyi unutmayın. Aksi takdirde "
                         "programa erişemezseniz verileriniz de kaybolur.")
                 + "\n\n" + T("Cevabını yalnızca sizin bileceğiniz bir güvenlik sorusu seçin."))


def soru_degistir(pencere, T):
    """Mevcut şifreyle doğrulayıp güvenlik sorusunu ve cevabını değiştirir."""
    def tamam(w, v):
        sifre, soru, cevap = v
        try:
            anahtar = _coz(sifre, _kasa["sifre"])
        except InvalidToken:
            _uyar(w, T, "Şifre yanlış.")
            return False
        cevap = cevap.strip().casefold()
        if not soru.strip() or len(cevap) < 3:
            _uyar(w, T, "Güvenlik sorusu ve en az 3 harfli cevap girin.")
            return False
        _kasa["soru"], _kasa["cevap"] = soru.strip(), _sar(cevap, anahtar)
        _diske()
        return True

    return _form(pencere, T("Güvenlik sorusunu değiştir"),
                 [(T("Mevcut şifre"), True), (T("Yeni güvenlik sorusu"), False),
                  (T("Yeni cevap"), True)], [(T("Kaydet"), tamam)])


def giris(pencere, T):
    global _kasa
    _kasa = kontrol()

    def gir(w, v):
        try:
            _ac_anahtarla(_coz(v[0], _kasa["sifre"]))
            return True
        except InvalidToken:
            _uyar(w, T, "Şifre yanlış.")
            return False

    def unuttum(w, _):
        def sifirla(w2, v):
            cevap, sifre, tekrar = v
            if not _gecerli(w2, T, sifre, tekrar):
                return False
            try:
                anahtar = _coz(cevap.strip().casefold(), _kasa["cevap"])
            except InvalidToken:
                _uyar(w2, T, "Cevap yanlış.")
                return False
            _ac_anahtarla(anahtar)
            _kasa["sifre"] = _sar(sifre, anahtar)
            _diske()
            return True

        w.grab_release()
        acildi = _form(w, _kasa["soru"], [(T("Cevap"), True), (T("Yeni şifre"), True),
                                          (T("Şifre tekrar"), True)], [(T("Kaydet"), sifirla)])
        if not acildi:
            w.grab_set()
        return acildi

    return _form(pencere, T("Şifrenizi girin"), [(T("Şifre"), True)],
                 [(T("Giriş"), gir), (T("Şifremi unuttum"), unuttum)])
