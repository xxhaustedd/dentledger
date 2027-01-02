"""Diş Laboratuvarı Gelir-Gider: işlerden kâr, aylık ve yıllık hesap."""
import calendar
import json
import math
import os
import re
import shutil
import sys
import time
import tkinter as tk
from datetime import date, datetime, timedelta
from tkinter import font as tkfont
from tkinter import filedialog, messagebox, ttk

import cikti
from tkinter import simpledialog
import exocad
import kasa

KLASOR = os.path.dirname(sys.executable if getattr(sys, "frozen", False)
                         else os.path.abspath(__file__))
ESKI = ["isler.json", "kazanclar.json", "harcamalar.json", "tahsilat.json", "profil.json"]
VERI = ["veri.dat"]
KIRMIZI = "#c62828"
BICIM = "%d-%m-%Y"
TURLER = ["Zircon", "Cutback zircon", "Full zircon", "Laser metal", "İskelet protez"]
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
    "Zorunlu alanları doldurun. Fiyatlar sayı, tarih GG-AA-YYYY olmalı.": (
        "Fill in the required fields. Prices must be numbers, date DD-MM-YYYY.",
        "Пополнете ги задолжителните полиња. Цените мора да се броеви, датумот ДД-ММ-ГГГГ.",
        "Plotësoni fushat e detyrueshme. Çmimet duhet të jenë numra, data DD-MM-VVVV."),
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
    "Alınacak ödemeler": ("Receivables", "Побарувања", "Arkëtimet"),
    "Toplam iş": ("Total billed", "Вкупно работа", "Totali i punëve"),
    "Ödenen": ("Paid", "Платено", "E paguar"),
    "Alınacaklar": ("Receivables", "Побарувања", "Arkëtimet"),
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
    "Bu ay iş sayısı": ("Jobs this month", "Работи овој месец", "Punë këtë muaj"),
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
    "Gelir": ("Income", "Приход", "Të ardhurat"),
    "Gider": ("Expenses", "Расход", "Shpenzimet"),
    "Gelir / Gider": ("Income / Expenses", "Приход / Расход", "Të ardhurat / Shpenzimet"),
    "İş sayısı": ("Number of jobs", "Број на работи", "Numri i punëve"),
    "İş türüne göre kâr": ("Profit by job type", "Добивка по вид работа", "Fitimi sipas llojit"),
    "Doktorlara göre ciro": ("Revenue by doctor", "Промет по доктор", "Qarkullimi sipas mjekut"),
    "Kayıt yok": ("No records", "Нема записи", "Nuk ka regjistrime"),
    "Güvenlik sorusunu değiştir": ("Change security question", "Смени безбедносно прашање", "Ndrysho pyetjen e sigurisë"),
    "Mevcut şifre": ("Current password", "Сегашна лозинка", "Fjalëkalimi aktual"),
    "Yeni güvenlik sorusu": ("New security question", "Ново безбедносно прашање", "Pyetja e re e sigurisë"),
    "Yeni cevap": ("New answer", "Нов одговор", "Përgjigjja e re"),
    "Güvenlik sorusu değiştirildi.": ("Security question changed.", "Безбедносното прашање е сменето.", "Pyetja e sigurisë u ndryshua."),
    "PDF kaydet": ("Save PDF", "Зачувај PDF", "Ruaj PDF"),
    "TXT kaydet": ("Save TXT", "Зачувај TXT", "Ruaj TXT"),
    "YEDEK_BILGI": (
        "Back up saves a copy of all your records, in case this computer breaks.\n\n1. Plug in a USB stick.\n2. Press OK and choose the USB stick.\n3. A folder named dentledger-yedek-date is created there.\n\nThe copy opens with your current password. Do this regularly, for example every week.",
        "Резервната копија ги зачувува сите записи, ако се расипе компјутерот.\n\n1. Приклучете USB.\n2. Притиснете OK и изберете го USB.\n3. Таму се создава папка dentledger-yedek-датум.\n\nКопијата се отвора со сегашната лозинка. Правете ја редовно, на пр. секоја недела.",
        "Kopja rezervë ruan të gjitha regjistrimet, nëse prishet kompjuteri.\n\n1. Lidhni një USB.\n2. Shtypni OK dhe zgjidhni USB-në.\n3. Aty krijohet dosja dentledger-yedek-data.\n\nKopja hapet me fjalëkalimin aktual. Bëjeni rregullisht, p.sh. çdo javë."),
    "GERI_BILGI": (
        "Restore brings back the records from an earlier backup.\n\n1. Plug in the USB stick.\n2. Press OK and choose the dentledger-yedek-date folder.\n3. Confirm, then enter the password used when that backup was made.\n\nWarning: current records are replaced by the backup.",
        "Враќањето ги враќа записите од постара копија.\n\n1. Приклучете го USB.\n2. Притиснете OK и изберете ја папката dentledger-yedek-датум.\n3. Потврдете и внесете ја лозинката од времето на копијата.\n\nВнимание: сегашните записи се заменуваат со копијата.",
        "Rikthimi sjell regjistrimet nga një kopje e mëparshme.\n\n1. Lidhni USB-në.\n2. Shtypni OK dhe zgjidhni dosjen dentledger-yedek-data.\n3. Konfirmoni dhe shkruani fjalëkalimin e kohës së kopjes.\n\nKujdes: regjistrimet aktuale zëvendësohen me kopjen."),
    "Yapılacak ödemeler": ("Payables", "Обврски за плаќање", "Pagesat për t'u bërë"),
    "Toplam borç": ("Total owed", "Вкупен долг", "Borxhi total"),
    "Kalan": ("Remaining", "Преостанато", "Mbetja"),
    "ek giderlere eklendi": ("added to other expenses", "додадено во други расходи", "u shtua te shpenzimet e tjera"),
    "Doktorlara göre kâr": ("Profit by doctor", "Добивка по доктор", "Fitimi sipas mjekut"),
    "İş türüne göre sayı": ("Jobs by type", "Работи по вид", "Punët sipas llojit"),
    "Alınan / Ödenen": ("Received / Paid", "Примено / Платено", "Arkëtuar / Paguar"),
    "Alınan": ("Received", "Примено", "Arkëtuar"),
    "Yıllara göre net kâr": ("Net profit by year", "Нето добивка по години", "Fitimi neto sipas viteve"),
    "Sabit giderler": ("Fixed expenses", "Фиксни расходи", "Shpenzime fikse"),
    "SABIT_BILGI": ("Added to other expenses automatically every month, starting from the date you enter.",
                    "Секој месец автоматски се додава во другите расходи, почнувајќи од внесениот датум.",
                    "Shtohet automatikisht çdo muaj te shpenzimet e tjera, duke filluar nga data e shënuar."),
    "5 aydan uzun süredir ödemeyen:": ("No payment for over 5 months:", "Без уплата повеќе од 5 месеци:", "Pa pagesë mbi 5 muaj:"),
    "Otomatik yedek klasörü": ("Automatic backup folder", "Папка за автоматска копија", "Dosja e kopjes automatike"),
    "Klasör seç": ("Choose folder", "Избери папка", "Zgjidh dosjen"),
    "Otomatik yedeği kapat": ("Turn off auto backup", "Исклучи автоматска копија", "Fik kopjen automatike"),
    "Kapalı": ("Off", "Исклучено", "Fikur"),
    "Otomatik yedek alınamadı.": ("Automatic backup failed.", "Автоматската копија не успеа.", "Kopja automatike dështoi."),
    "Karşılaştır": ("Compare", "Спореди", "Krahaso"),
    "Tema": ("Theme", "Тема", "Tema"),
    "Açık": ("Light", "Светла", "E çelët"),
    "Koyu": ("Dark", "Темна", "E errët"),
    "geçen aya göre": ("vs last month", "од мин. месец", "nga muaji i kaluar"),
    "KISAYOL": (
        "Shortcuts\nCtrl+S  Save\nCtrl+F  Search jobs\nCtrl+N  New entry\nEnter  Add (in form)\nEsc  Clear form\nDelete  Delete selected row\nCtrl+1…9  Switch tab",
        "Кратенки\nCtrl+S  Зачувај\nCtrl+F  Барај работи\nCtrl+N  Нов запис\nEnter  Додај (во формата)\nEsc  Исчисти форма\nDelete  Избриши избран ред\nCtrl+1…9  Смени јазиче",
        "Shkurtesat\nCtrl+S  Ruaj\nCtrl+F  Kërko punë\nCtrl+N  Regjistrim i ri\nEnter  Shto (në formular)\nEsc  Pastro formularin\nDelete  Fshi rreshtin\nCtrl+1…9  Ndrro skedën"),
    "Karışık iş": ("Mixed job", "Мешана работа", "Punë e përzier"),
    "Kategori": ("Category", "Категорија", "Kategoria"),
    "Nereye": ("Paid to", "Платено на", "Paguar te"),
    "Borç": ("Owed", "Долг", "Borxhi"),
    "Diğer": ("Other", "Друго", "Tjetër"),
    "Zircon": ("Zircon", "Цирконија", "Zirkon"),
    "Metal": ("Metal", "Метал", "Metal"),
    "Cutback zircon": ("Cutback zircon", "Cutback цирконија", "Cutback zirkon"),
    "Full zircon": ("Full zircon", "Цел циркониум", "Zirkon i plotë"),
    "Laser metal": ("Laser metal", "Ласер метал", "Metal lazer"),
    "İskelet protez": ("Skeleton denture", "Скелетна протеза", "Proteza skeletore"),
    "Yıllık toplam": ("Yearly total", "Годишно вкупно", "Totali vjetor"),
    "Grafik / Analiz": ("Charts / Analysis", "Графикони / Анализа", "Grafikët / Analiza"),
    "Kaydet": ("Save", "Зачувај", "Ruaj"),
}


TURKCE = {
    "KISAYOL": "Kısayollar\nCtrl+S  Kaydet\nCtrl+F  İşlerde ara\nCtrl+N  Yeni kayıt\nEnter  Ekle (formda)\nEsc  Formu temizle\nDelete  Seçili satırı sil\nCtrl+1…9  Sekme değiştir",
    "SABIT_BILGI": "Girdiğiniz tarihten başlayarak her ay Diğer giderlere kendiliğinden eklenir.",
    "YEDEK_BILGI": "Yedekle, bilgisayar bozulursa diye tüm kayıtlarınızın bir kopyasını alır.\n\n1. USB belleği takın.\n2. Tamam'a basıp USB belleği seçin.\n3. İçinde dentledger-yedek-tarih adlı bir klasör oluşur.\n\nYedek, şu anki şifrenizle açılır. Düzenli yapın, örneğin iki haftada bir.",
    "GERI_BILGI": "Geri yükle, daha önce aldığınız yedekteki kayıtları geri getirir.\n\n1. USB belleği takın.\n2. Tamam'a basıp dentledger-yedek-tarih klasörünü seçin.\n3. Onaylayın ve yedeği aldığınız zamanki şifreyi girin.\n\nDikkat: şu anki kayıtların yerine yedektekiler gelir.",
}


def T(metin):
    dil = PROFIL.get("dil", DILLER[0])
    if dil == DILLER[0] or dil not in DILLER:
        return TURKCE.get(metin, metin)
    return SOZLUK.get(metin, (metin, metin, metin))[DILLER.index(dil) - 1]


SOZLUK.update({k: tuple(v.split("|")) for k, v in {
    "Geri al": "Undo|Врати|Zhbëj",
    "Klasördeki eski projeler de listelensin mi?": "Also list the existing projects in the folder?|Да се прикажат и постоечките проекти?|Të listohen edhe projektet ekzistuese?",
    "Stok": "Stock|Залиха|Stoku",
    "Hangi tarihten sonraki projeler gelsin? (GG-AA-YYYY)": "Import projects from which date? (DD-MM-YYYY)|Од кој датум да се земаат проектите? (ДД-ММ-ГГГГ)|Nga cila datë të merren projektet? (DD-MM-VVVV)",
    "Bu kayıt Stok sekmesinden gelir; oradan değiştirin.": "This record comes from the Stock tab; change it there.|Овој запис доаѓа од Залиха; изменете го таму.|Ky rekord vjen nga Stoku; ndryshojeni atje.",
    "okunan proje": "projects read|прочитани проекти|projekte të lexuara",
    "daha önce eklenen veya atlanan": "already added or skipped|веќе додадени или прескокнати|të shtuara ose të anashkaluara",
    "Son yedek:": "Last backup:|Последна копија:|Kopja e fundit:",
    "Malzeme": "Material|Материјал|Materiali",
    "Alınan": "Received|Примено|Marrë",
    "Kullanılan": "Used|Потрошено|Përdorur",
    "Tutar": "Amount|Износ|Shuma",
    "Zircon blok": "Zircon block|Циркон блок|Bllok zirkoni",
    "Onay bekleyenler": "Awaiting approval|Чекаат потврда|Në pritje",
    "Klasör seç": "Choose folder|Избери папка|Zgjidh dosjen",
    "Otomatik ara": "Search automatically|Пребарај автоматски|Kërko automatikisht",
    "Bağlantıyı kaldır": "Disconnect|Прекини врска|Shkëput",
    "Forma aktar": "Move to form|Префрли во формулар|Kalo në formular",
    "Listeden çıkar": "Remove from list|Отстрани од листа|Hiq nga lista",
    "CAD-Data bulunamadı. Klasörü kendiniz seçin.": "CAD-Data not found. Choose the folder yourself.|CAD-Data не е пронајдена. Изберете ја папката.|CAD-Data nuk u gjet. Zgjidheni vetë.",
    "Yeni kategori": "New category|Нова категорија|Kategori e re",
    "Bu ad zaten var.": "This name already exists.|Ова име веќе постои.|Ky emër ekziston.",
    "Bu kategori kayıtlarda kullanılıyor, silinemez.": "This category is used in records and cannot be deleted.|Категоријата се користи и не може да се избрише.|Kategoria është në përdorim dhe nuk fshihet.",
    "Fiyat listesi": "Price list|Ценовник|Lista e çmimeve",
    "Doktor raporu": "Doctor report|Извештај по доктор|Raporti i mjekëve",
    "Tüm doktorların PDF'leri": "PDFs for all doctors|PDF за сите доктори|PDF për të gjithë mjekët",
    "Ort. ödeme (gün)": "Avg. days to pay|Просек денови за плаќање|Ditë mesatare për pagesë",
    "Uzun süredir yedek alınmadı. Yedekle düğmesini kullanın.": "No recent backup. Use the Back up button.|Одамна нема резервна копија. Направете копија.|Prej kohësh s'ka kopje rezervë. Bëni një kopje.",
}.items()})


def fiyat_listesi(tur):
    """Kategorinin varsayılan (geliş, satış) diş başı fiyatı; yoksa boş metin."""
    f = PROFIL.get("fiyatlar", {}).get(grup(tur), {})
    oran = kur(PROFIL.get("para", "EUR")) / kur(f.get("para", "EUR"))
    return [f"{round(f[a] * oran, 2):g}" if f.get(a) is not None else "" for a in ("alis", "satis")]


def odeme_suresi(isler, odemeler):
    """Ödemeler en eski işten düşülür; tutara göre ağırlıklı ortalama gün (yoksa None)."""
    gun = lambda k: datetime.strptime(k["tarih"], BICIM)
    borc = [[gun(k), k["satis"]] for k in sorted(isler, key=gun)]
    toplam = agirlik = 0
    for o in sorted(odemeler, key=gun):
        para_ = o["miktar"]
        while borc and para_ > 0.005:
            pay = min(para_, borc[0][1])
            toplam += pay * max((gun(o) - borc[0][0]).days, 0)
            agirlik, para_, borc[0][1] = agirlik + pay, para_ - pay, borc[0][1] - pay
            if borc[0][1] <= 0.005:
                borc.pop(0)
    return round(toplam / agirlik) if agirlik else None


# sekme: (Türkçe, English, Македонски, Shqip)
ACIKLAMA = {
 "İşler": ("Yaptığınız işleri buraya kaydedin. Düzeltmek için satıra çift tıklayın; Geri al son silineni getirir.",
  "Record your jobs here. Double-click a row to edit; Undo restores the last deletion.",
  "Тука внесете ги работите. Двоен клик за измена; Врати го враќа последното избришано.",
  "Regjistroni punët këtu. Klikoni dy herë për ndryshim; Zhbëj kthen fshirjen e fundit."),
 "Diğer giderler": ("Bir işe bağlı olmayan harcamalarınızı buraya yazın.",
  "Enter expenses that do not belong to a job.", "Внесете трошоци што не се врзани за работа.",
  "Shënoni shpenzimet që nuk lidhen me një punë."),
 "Alınacak ödemeler": ("Doktorlardan aldığınız ödemeleri buraya girin; kalan borçlar buna göre hesaplanır.",
  "Enter payments received from doctors; remaining debts are calculated from them.",
  "Внесете ги уплатите од докторите; според нив се пресметуваат долговите.",
  "Shënoni pagesat e marra nga mjekët; borxhet llogariten prej tyre."),
 "Yapılacak ödemeler": ("İş maliyetleri için yaptığınız ödemeleri kategori ve yer seçerek girin; kalan borcunuz görünür.",
  "Enter what you pay towards job costs, with category and recipient, to see what you still owe.",
  "Внесете ги плаќањата за трошоците, со категорија и примач, за да го видите долгот.",
  "Shënoni pagesat për kostot, me kategori dhe marrës, për të parë borxhin."),
 "Sabit giderler": ("SABIT_BILGI",) ,
 "Aylık / yıllık rapor": ("Seçtiğiniz ayın veya yılın gelir, gider ve kârını gösterir.",
  "Shows income, expenses and profit for the chosen month or year.",
  "Приходи, расходи и добивка за избраниот месец или година.",
  "Të ardhurat, shpenzimet dhe fitimi për muajin ose vitin e zgjedhur."),
 "Grafik / Analiz": ("Gelir, gider ve işlerinizi grafik olarak karşılaştırın.",
  "Compare income, expenses and jobs in charts.", "Споредете приходи, расходи и работи на графикон.",
  "Krahasoni të ardhurat, shpenzimet dhe punët me grafikë."),
 "Döküm": ("Doktora verilecek döküm (maliyet ve kâr görünmez). Tüm doktorların PDF'leri düğmesi hepsini tek seferde kaydeder.",
  "Statements to give doctors (no cost or profit shown). PDFs for all doctors saves them all at once.",
  "Извод за докторот (без трошок и добивка). PDF за сите доктори ги зачувува одеднаш.",
  "Pasqyra për mjekun (pa kosto e fitim). PDF për të gjithë mjekët i ruan përnjëherë."),
 "Stok": ("Aldığınız malzemeleri tutarıyla girin; her kayıt Diğer giderlere kendiliğinden eklenir.",
  "Enter materials you bought with their amount; each one is added to Other expenses automatically.",
  "Внесете купени материјали со износ; автоматски се додаваат во другите расходи.",
  "Shënoni materialet e blera me shumën; shtohen vetë te shpenzimet e tjera."),
 "Fiyat listesi": ("Buradaki diş başı fiyatlar iş girerken kendiliğinden gelir. En alttan yeni kategori ekleyebilirsiniz.",
  "These per-tooth prices fill in automatically for new jobs. Add categories at the bottom.",
  "Овие цени по заб се пополнуваат сами. Долу можете да додадете категорија.",
  "Këto çmime për dhëmb plotësohen vetë. Poshtë mund të shtoni kategori."),
 "Doktor raporu": ("Her doktorun iş sayısı, satışı, kârı ve ortalama kaç günde ödediği.",
  "Job count, sales, profit and average days to pay for each doctor.",
  "Број на работи, продажба, добивка и денови за плаќање по доктор.",
  "Numri i punëve, shitjet, fitimi dhe ditët e pagesës për çdo mjek."),
 "Profil": ("Bilgilerinizi ve program ayarlarınızı buradan değiştirin.",
  "Change your details and program settings here.", "Тука менувајте податоци и поставки.",
  "Ndryshoni këtu të dhënat dhe cilësimet."),
 "Onay bekleyenler": ("Bu kayıtlar exocad'den otomatik çekilir ve onayınızı bekler. Forma aktar ile kontrol edip Ekle'ye basın; Listeden çıkar kaydetmeden kaldırır.",
  "These cases are read from exocad automatically and await approval. Use Move to form, then Add; Remove from list discards without saving.",
  "Овие случаи се земаат од exocad и чекаат потврда. Префрли во формулар, па Додај; Отстрани не зачувува.",
  "Këto raste merren nga exocad dhe presin miratim. Kalo në formular, pastaj Shto; Hiq nuk ruan."),
}
for _d in ACIKLAMA.values():
    if len(_d) > 1:
        SOZLUK[_d[0]] = _d[1:]


def tur_metni(tur):
    return T(tur)


def tur_kodu(metin):
    return next((tur for tur in TURLER if T(tur) == metin), metin)


SIMGELER = {"EUR": "€", "MKD": "ден", "ALL": "L", "TRY": "₺"}


def para():
    kod = PROFIL.get("para", "EUR")
    return SIMGELER.get(kod, kod)


# 1 EUR kaç birim eder (Aralık 2026). Profil sekmesinden güncellenebilir.
KURLAR = {"EUR": 1.0, "MKD": 61.5, "ALL": 89.5, "TRY": 55.1}
PARA_ALANLARI = ("alis", "satis", "miktar", "gelirmiktar")


# Yapılacak ödemelerde aynı sayılan iş türleri.
GRUPLAR = {"Zircon": ("Zircon", "Cutback zircon", "Full zircon"),
           "Metal": ("Laser metal", "Dolderli"),
           "İskelet protez": ("İskelet protez",), "Diğer": ()}


TEMEL_TURLER, TEMEL_GRUPLAR = tuple(TURLER), dict(GRUPLAR)


def kategorileri_yukle():
    """Teknisyenin eklediği her kategori, kendi grubu olan bir iş türüdür."""
    ek = PROFIL.get("kategoriler", [])
    TURLER[:] = [*TEMEL_TURLER, *ek]
    GRUPLAR.clear()
    GRUPLAR.update({**TEMEL_GRUPLAR, **{ad: (ad,) for ad in ek}})


def grup(tur):
    return next((g for g, turler in GRUPLAR.items() if tur in turler), "Diğer")


def kalemler(k):
    """Karışık işin satırları; tek türlü işte kaydın kendisi."""
    return k.get("kalemler") or [k]


def kur(kod):
    try:
        x = sayi(str(PROFIL.get("kur_" + kod, KURLAR[kod])))
    except ValueError:
        x = 0
    return x if x > 0 and kod != "EUR" else KURLAR[kod]


def yukle(ad):
    veri = kasa.oku(ad)
    if ad == "profil.json":
        return veri
    # Her kayıt girildiği para biriminde saklanır, ekranda seçili olana çevrilir.
    secili, sonuc = PROFIL.get("para", "EUR"), []
    for asil in veri:
        asil.setdefault("para", secili)
        kayit = dict(asil, _asil=asil)
        for alan in PARA_ALANLARI:
            if alan in kayit:
                kayit[alan] = kayit[alan] * kur(secili) / kur(asil["para"])
        if "kalemler" in kayit:
            oran = kur(secili) / kur(asil["para"])
            kayit["kalemler"] = [dict(x, alis=x["alis"] * oran, satis=x["satis"] * oran)
                                 for x in kayit["kalemler"]]
        sonuc.append(kayit)
    return sonuc


def kaydet(ad, veri):
    if ad != "profil.json":
        secili = PROFIL.get("para", "EUR")
        veri = [k.get("_asil") or {**k, "para": secili} for k in veri]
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


TEMALAR = {
    "Açık": dict(MAVI="#1565c0", KOYU="#0d47a1", ACIK="#e3f2fd", BEYAZ="#ffffff", YAZI="#10243e",
                 USTYAZI="#ffffff", BASLIK="#0d47a1", CIZGI="#90caf9", UZERINE="#bbdefb",
                 KIRMIZI="#c62828", YESIL="#2e7d32"),
    "Koyu": dict(MAVI="#1e6fd0", KOYU="#0b2a52", ACIK="#1f2b3d", BEYAZ="#121a26", YAZI="#e6edf5",
                 USTYAZI="#ffffff", BASLIK="#90caf9", CIZGI="#35507a", UZERINE="#2c3d57",
                 KIRMIZI="#e05252", YESIL="#66bb6a"),
}
(MAVI, KOYU, ACIK, BEYAZ, YAZI, USTYAZI, BASLIK,
 CIZGI, UZERINE, KIRMIZI, YESIL) = TEMALAR["Açık"].values()


def soluk(renk, zemin):
    """Rengi zemine doğru soldurur (önceki yılın sütunları)."""
    return "#" + "".join(f"{round(int(renk[i:i + 2], 16) * .45 + int(zemin[i:i + 2], 16) * .55):02x}"
                         for i in (1, 3, 5))


def degisim(bu, once):
    if not once:
        return "—", 0
    yuzde = (bu - once) / abs(once) * 100
    return f"{'▲' if yuzde > 0 else '▼' if yuzde < 0 else '='} {abs(yuzde):.0f}%", yuzde


def gecen_donem(bugun):
    """Geçen ayın başı ve bugüne denk gelen günü (ay sonunda ayın tamamı)."""
    bas = bugun.replace(day=1)
    son_gun = (bugun + timedelta(1)).day == 1
    bit = bas - timedelta(1) if son_gun else ay_ekle(bugun, -1)
    return bit.replace(day=1), bit


def tema_uygula(pencere):
    globals().update(TEMALAR.get(PROFIL.get("tema"), TEMALAR["Açık"]))
    for ad, renk in (("background", BEYAZ), ("foreground", YAZI),
                     ("selectBackground", MAVI), ("selectForeground", USTYAZI)):
        pencere.option_add(f"*TCombobox*Listbox.{ad}", renk)
    for ad in ("TkDefaultFont", "TkTextFont", "TkHeadingFont"):
        tkfont.nametofont(ad).configure(size=13)
    pencere.configure(background=BEYAZ)
    st = ttk.Style(pencere)
    st.theme_use("clam")
    st.configure(".", background=BEYAZ, foreground=YAZI, bordercolor=CIZGI,
                 lightcolor=BEYAZ, darkcolor=BEYAZ, focuscolor=MAVI)
    st.configure("TNotebook", borderwidth=0)
    st.configure("TNotebook.Tab", padding=(12, 9), background=ACIK, foreground=BASLIK)
    st.map("TNotebook.Tab", background=[("selected", MAVI)], foreground=[("selected", BEYAZ)])
    st.configure("TButton", padding=(18, 8), background=MAVI, foreground=USTYAZI)
    st.map("TButton", background=[("active", KOYU)])
    for tur in ("TEntry", "TCombobox"):
        st.configure(tur, padding=6, fieldbackground=BEYAZ, insertcolor=YAZI)
        st.map(tur, bordercolor=[("focus", MAVI)])
    st.map("TCheckbutton", background=[("active", BEYAZ)])
    genis_ok(pencere, st)
    # Salt okunur kutular da diğer alanlar gibi beyaz görünsün.
    st.map("TCombobox", fieldbackground=[("readonly", BEYAZ)],
           selectbackground=[("readonly", BEYAZ)], selectforeground=[("readonly", YAZI)])
    satir = tkfont.nametofont("TkDefaultFont").metrics("linespace") + 12
    st.configure("Treeview", rowheight=satir, fieldbackground=BEYAZ)
    st.map("Treeview", background=[("selected", MAVI)], foreground=[("selected", BEYAZ)])
    st.configure("Treeview.Heading", background=KOYU, foreground=USTYAZI, padding=8)
    st.map("Treeview.Heading", background=[("active", MAVI)])
    st.layout("Gizli.TNotebook.Tab", [])
    st.configure("Gizli.TNotebook", borderwidth=0)
    for ad, renk, koyu in (("Sil", KIRMIZI, "#8e0000"), ("Gri", "#607d8b", "#455a64"),
                           ("Menu", KOYU, MAVI)):
        st.configure(ad + ".TButton", background=renk)
        st.map(ad + ".TButton", background=[("active", koyu)])
    st.configure("Pasif.TButton", background=ACIK, foreground=BASLIK)
    st.map("Pasif.TButton", background=[("active", UZERINE)])
    st.configure("Menu.TButton", anchor="w", padding=(18, 12), bordercolor=KOYU)
    st.configure("Secili.Menu.TButton", background=BEYAZ, foreground=BASLIK)
    st.map("Secili.Menu.TButton", background=[("active", BEYAZ)])


OK_RESMI = []


def genis_ok(pencere, st):
    # 44 piksellik tıklama alanının ortasında ince bir ok.
    ok = f"Genis{YAZI[1:]}.downarrow"
    if ok not in st.element_names():
        resim = tk.PhotoImage(master=pencere, width=44, height=30)
        resim.put(CIZGI, to=(0, 0, 1, 30))  # ayırıcı çizgi, çerçeve renginde
        for i in range(6):
            for x in (17 + i, 27 - i):
                resim.put(YAZI, to=(x, 12 + i, x + 1, 14 + i))
        OK_RESMI.append(resim)  # silinmesin diye saklanır
        st.element_create(ok, "image", resim, sticky="")
    # Combobox.field sağ kenarı çizmediği için Entry.field kullanılır.
    st.layout("TCombobox", [("Entry.field", {"sticky": "nswe", "children": [
        (ok, {"side": "right", "sticky": "ns"}),
        ("Combobox.padding", {"expand": "1", "sticky": "nswe", "children": [
            ("Combobox.textarea", {"sticky": "nswe"})]})]})])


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


def ay_ekle(gun, n):
    yil, ay = divmod(gun.year * 12 + gun.month - 1 + n, 12)
    return date(yil, ay + 1, min(gun.day, calendar.monthrange(yil, ay + 1)[1]))


def sabit_uret(sabitler, giderler, bugun):
    """Günü gelmiş ayları giderlere ekler; 'son' silinen kaydın geri gelmesini önler."""
    eklendi = False
    for k in sabitler:
        ilk = datetime.strptime(k["tarih"], BICIM).date()
        n = 0
        while (gun := ay_ekle(ilk, n)) <= bugun:
            n += 1
            ay = gun.strftime("%Y-%m")
            if ay <= k.get("son", ""):
                continue
            yeni = {"isim": k["isim"], "miktar": k["miktar"], "tarih": gun.strftime(BICIM)}
            if "_asil" in k:  # girildiği para birimi korunur
                asil = dict(yeni, miktar=k["_asil"]["miktar"], para=k["_asil"]["para"])
                yeni["_asil"] = asil
                k["_asil"]["son"] = ay
            giderler.append(yeni)
            k["son"], eklendi = ay, True
    return eklendi


def gecikenler(isler, tahsilatlar, bugun):
    """Borcu olup 5 aydan uzun süredir ödemeyen doktorlar."""
    gun = lambda k: datetime.strptime(k["tarih"], BICIM).date()
    sinir, sonuc = ay_ekle(bugun, -5), []
    for doktor in {k["doktor"] for k in isler}:
        odemeler = [k for k in tahsilatlar if k["doktor"] == doktor]
        kalan = sum(k["miktar"] for k in odemeler)
        # Ödemeler en eski işten başlayarak düşülür.
        for k in sorted((k for k in isler if k["doktor"] == doktor), key=gun):
            kalan -= k["satis"]
            if kalan < -0.005:
                if max([gun(k), *map(gun, odemeler)]) < sinir:
                    sonuc.append(doktor)
                break
    return sorted(sonuc)


# Seçili yıla bağlı olmayan grafikler.
TUM_ZAMAN = ("Alınacaklar", "Yıllara göre net kâr")


def kalem_doldur(k):
    adet = k.get("adet", 1)
    bolen = adet or 1
    return {"İş türü": k["tur"], "Diş sayısı": adet or "",
            "Diş başı geliş": "" if k.get("gidersiz") else round(k["alis"] / bolen, 4),
            "Diş başı satış": round(k["satis"] / bolen, 4)}


def is_doldur(k):
    ortak = {"Doktor": k["doktor"], "Tarih": k["tarih"]}
    if "kalemler" not in k:
        return {**ortak, **kalem_doldur(k)}
    return {**ortak, "İş türü": T("Karışık iş"), "Diş sayısı": "", "Diş başı geliş": "",
            "Diş başı satış": "", "kalemler": [kalem_doldur(x) for x in k["kalemler"]]}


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


class Karma:
    """Karışık işte işaretlenen her tür için adet ve diş başı fiyat satırı."""

    ALANLAR = ("Diş sayısı", "Diş başı geliş", "Diş başı satış")

    def __init__(self, bolum):
        self.bolum = bolum
        self.cerceve = ttk.Frame(bolum.sayfa)
        secenekler = ttk.Frame(self.cerceve)
        secenekler.grid(row=0, column=0, columnspan=4, sticky="w")
        self.secili, self.satirlar = {}, {}
        for n, ad in enumerate(self.ALANLAR, 1):
            ttk.Label(self.cerceve, text=T(ad)).grid(row=1, column=n, sticky="w", padx=4)
        for n, tur in enumerate(TURLER, 2):
            self.secili[tur] = tk.BooleanVar(master=self.cerceve)
            ttk.Checkbutton(secenekler, text=tur_metni(tur), variable=self.secili[tur],
                            command=lambda t=tur: (self.diz(), self.fiyatla(t))).grid(
                row=(n - 2) // 6, column=(n - 2) % 6, sticky="w", padx=6)
            parcalar = [ttk.Label(self.cerceve, text=tur_metni(tur))]
            for ad in self.ALANLAR:
                if ad == "Diş sayısı":
                    w = ttk.Entry(self.cerceve, width=14, font="TkTextFont")
                else:
                    w = ttk.Combobox(self.cerceve, width=14, font="TkTextFont")
                    w.configure(postcommand=lambda w=w, a="alis" if "geliş" in ad else "satis":
                                w.configure(values=bolum.program.eski_fiyatlar(a)))
                w.bind("<Return>", lambda e: bolum.ekle())
                parcalar.append(w)
            for sutun, w in enumerate(parcalar):
                w.grid(row=n, column=sutun, sticky="ew", padx=4, pady=2)
                w.grid_remove()
            self.satirlar[tur] = parcalar

    def fiyatla(self, tur):
        if self.secili[tur].get():
            for w, fiyat in zip(self.satirlar[tur][2:], fiyat_listesi(tur)):
                if not w.get():
                    yaz(w, fiyat)

    def diz(self):
        for tur, parcalar in self.satirlar.items():
            for w in parcalar:
                w.grid() if self.secili[tur].get() else w.grid_remove()

    def goster(self):
        self.acik = True
        for ad in self.ALANLAR:
            self.bolum.f[ad].delete(0, "end")
            self.bolum.f[ad].state(["disabled"])
        self.cerceve.pack(fill="x", before=self.bolum.dugme)

    def kapat(self):
        self.acik = False
        self.cerceve.pack_forget()
        for ad in self.ALANLAR:
            self.bolum.f[ad].state(["!disabled"])
        for tur, parcalar in self.satirlar.items():
            self.secili[tur].set(False)
            for w in parcalar[1:]:
                w.delete(0, "end")
        self.diz()

    def tur_degisti(self, olay=None):
        secildi = self.bolum.f["İş türü"].get() == T("Karışık iş")
        if secildi and not self.acik:
            self.goster()
        elif not secildi and self.acik:
            self.kapat()

    def oku(self):
        return [{"İş türü": tur, **{ad: w.get().strip() for ad, w in zip(self.ALANLAR, p[1:])}}
                for tur, p in self.satirlar.items() if self.secili[tur].get()]

    def doldur(self, satirlar):
        self.goster()
        for x in satirlar:
            if x["İş türü"] in self.satirlar:
                self.secili[x["İş türü"]].set(True)
                for ad, w in zip(self.ALANLAR, self.satirlar[x["İş türü"]][1:]):
                    yaz(w, x[ad])
        self.diz()


class Bolum:
    """Form + liste: hem işler hem diğer gelir/giderler için."""

    def __init__(self, program, baslik, dosya, liste, alanlar, sutunlar, satir, oku, doldur):
        self.program, self.dosya, self.liste = program, dosya, liste
        self.satir, self.oku, self.doldur = satir, oku, doldur
        self.duzenlenen, self.suzgec, self.karma = None, lambda k: True, None
        self.silinen = []
        self.bekleyen = None  # forma aktarılan exocad projesi
        s = self.sayfa = program.sayfa(baslik)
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
        dugme = self.dugme = ttk.Frame(s)
        dugme.pack(fill="x")
        self.ekle_dugmesi = ttk.Button(dugme, text=T("Ekle"), command=self.ekle)
        self.ekle_dugmesi.pack(side="left", padx=4)
        ttk.Button(dugme, text=T("Vazgeç"),
                   command=lambda: self.temizle(True)).pack(side="left", padx=4)
        ttk.Button(dugme, text=T("Seçileni sil"), command=self.sil).pack(side="left", padx=4)
        ttk.Button(dugme, text=T("Geri al"), command=self.geri_al).pack(side="left", padx=4)
        self.ust = ttk.Frame(s)
        self.ust.pack(fill="x")
        self.t = program.tablo(s, sutunlar)
        self.t.bind("<Double-1>", self.duzenle)
        self.t.bind("<Delete>", lambda e: self.sil())
        for w in self.f.values():
            w.bind("<Return>", lambda e: self.ekle())

    def ekle(self):
        try:
            degerler = {ad: w.get().strip() for ad, w in self.f.items()}
            if self.karma and self.karma.acik:
                degerler["kalemler"] = self.karma.oku()
            kayit = self.oku(degerler)
        except ValueError:
            messagebox.showwarning(T("Hatalı bilgi"), T(
                "Zorunlu alanları doldurun. Fiyatlar sayı, tarih GG-AA-YYYY olmalı."))
            return
        duzenleme = self.duzenlenen is not None
        if duzenleme:
            eski = self.liste[self.duzenlenen]
            if "son" in eski:
                kayit["son"] = eski["son"]
            self.liste[self.duzenlenen] = kayit
        else:
            self.liste.append(kayit)
        kaydet(self.dosya, self.liste)
        if self.bekleyen and not duzenleme:
            self.program.exo_gorildi([self.bekleyen])
        self.temizle(duzenleme)
        self.program.yenile()

    def temizle(self, tarih_de=False):
        self.duzenlenen = self.bekleyen = None
        self.ekle_dugmesi.config(text=T("Ekle"))
        if self.karma:
            self.karma.kapat()
        for ad, w in self.f.items():
            if ad != "Tarih":
                w.delete(0, "end")
            elif tarih_de:
                yaz(w, date.today().strftime(BICIM))

    def duzenle(self, olay):
        oge = self.t.identify_row(olay.y)
        if oge and self.liste[int(oge)].get("stok"):
            messagebox.showinfo("DentLedger", T("Bu kayıt Stok sekmesinden gelir; oradan değiştirin."))
        elif oge:
            self.duzenlenen = int(oge)
            degerler = self.doldur(self.liste[int(oge)])
            satirlar = degerler.pop("kalemler", None)
            if self.karma:
                self.karma.kapat()
            for ad, deger in degerler.items():
                yaz(self.f[ad], deger)
            if satirlar:
                self.karma.doldur(satirlar)
            self.ekle_dugmesi.config(text=T("Güncelle"))

    def sil(self):
        secim = [i for i in self.t.selection() if not self.liste[int(i)].get("stok")]
        if self.t.selection() and not secim:
            messagebox.showinfo("DentLedger", T("Bu kayıt Stok sekmesinden gelir; oradan değiştirin."))
        if secim and messagebox.askyesno(
                T("Sil"), f"{T('Seçili kayıt silinsin mi?')} ({len(secim)})"):
            self.temizle(True)
            self.silinen.append([(n, self.liste.pop(n))  # sondan başa
                                 for n in sorted(map(int, secim), reverse=True)])
            kaydet(self.dosya, self.liste)
            self.program.yenile()

    def geri_al(self):
        if self.silinen:
            self.temizle(True)
            for n, kayit in reversed(self.silinen.pop()):
                self.liste.insert(n, kayit)
            kaydet(self.dosya, self.liste)
            self.program.yenile()

    def yenile(self):
        self.t.delete(*self.t.get_children())
        sirali = sorted((n for n, k in enumerate(self.liste) if self.suzgec(k)), reverse=True,
                        key=lambda n: datetime.strptime(self.liste[n]["tarih"], BICIM))
        for n in sirali:
            self.t.insert("", "end", iid=str(n), values=self.satir(self.liste[n]))
        serit(self.t)


def kalem_oku(v):
    tur = tur_kodu(v["İş türü"])
    if not tur or tur == "Karışık iş" or v["İş türü"] == T("Karışık iş"):
        raise ValueError
    adet = int(v["Diş sayısı"] or 0)
    if adet < 0 or (v["Diş sayısı"] and not adet):
        raise ValueError
    # alis ve satis toplam tutardır; diş sayısı boşsa yazılan fiyat toplamdır
    carpan, gelis = adet or 1, v["Diş başı geliş"]
    return {"tur": tur, "adet": adet, "gidersiz": not gelis,
            "alis": round(carpan * sayi(gelis), 2) if gelis else 0,
            "satis": round(carpan * sayi(v["Diş başı satış"]), 2)}


def is_oku(v):
    if not v["Doktor"]:
        raise ValueError
    satirlar = [kalem_oku(x) for x in v.get("kalemler", [v])]
    if not satirlar:
        raise ValueError
    ortak = {"doktor": v["Doktor"], "tarih": tarih(v["Tarih"])}
    if len(satirlar) == 1:
        return {**ortak, **satirlar[0]}
    return {**ortak, "tur": " + ".join(x["tur"] for x in satirlar),
            "adet": sum(x["adet"] for x in satirlar),
            "alis": round(sum(x["alis"] for x in satirlar), 2),
            "satis": round(sum(x["satis"] for x in satirlar), 2),
            "gidersiz": all(x["gidersiz"] for x in satirlar), "kalemler": satirlar}


def odeme_yap_oku(v):
    kategori = next((g for g in GRUPLAR if T(g) == v["Kategori"]), None)
    if not kategori or not v["Nereye"]:
        raise ValueError
    return {"kategori": kategori, "nereye": v["Nereye"], "isim": v["Açıklama"],
            "miktar": sayi(v["Miktar"]), "tarih": tarih(v["Tarih"])}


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
        kategorileri_yukle()
        self.pencere = pencere
        self.isler = [eski_isi_cevir(k) for k in yukle("isler.json")]
        self.giderler = yukle("harcamalar.json")
        self.tahsilatlar = yukle("tahsilat.json")
        self.odemeler = yukle("odemeler.json")
        self.sabitler = yukle("sabit.json")
        pencere.protocol("WM_DELETE_WINDOW", self.kapat)
        pencere.bind("<Control-KeyPress>", self.kisayol)
        pencere.bind("<Escape>", self.vazgec)
        pencere.title("DentLedger")
        tema_uygula(pencere)
        tk.Label(pencere, text=PROFIL.get("lab") or "DentLedger", bg=MAVI, fg=USTYAZI,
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
            [("Doktor", []), ("İş türü", [tur_metni(tur) for tur in TURLER] + [T("Karışık iş")]), ("Diş sayısı", None),
             ("Diş başı geliş", []), ("Diş başı satış", []), ("Tarih", None)],
            [T(x) for x in ("Tarih", "Doktor", "İş türü", "Diş sayısı", "Geliş", "Satış", "Kâr")],
            lambda k: (k["tarih"], k["doktor"], k["tur"], k.get("adet", 1) or "-",
                       T("ek giderlere eklendi") if k.get("gidersiz") else f"{k['alis']:.2f}",
                       f"{k['satis']:.2f}", f"{k['satis'] - k['alis']:.2f}"), is_oku, is_doldur)]
        self.suzgec_kur(self.bolumler[0])
        for ad, alan in (("Diş başı geliş", "alis"), ("Diş başı satış", "satis")):
            kutu = self.bolumler[0].f[ad]
            kutu.configure(postcommand=lambda k=kutu, a=alan: k.configure(
                values=self.eski_fiyatlar(a)))
        doktor = self.bolumler[0].f["Doktor"]
        doktor.configure(postcommand=lambda: doktor.configure(
            values=sorted({k["doktor"] for k in self.isler})))

        for baslik, dosya, liste, isim, miktar in (
                ("Diğer giderler", "harcamalar.json", self.giderler, "isim", "miktar"),):
            self.bolumler.append(Bolum(
                self, baslik, dosya, liste,
                [("Açıklama", None), ("Miktar", None), ("Tarih", None)],
                [T("Tarih"), T("Açıklama"), f"{T('Miktar')} ({para()})"],
                lambda k, i=isim, m=miktar: (k["tarih"], k[i], f"{k[m]:.2f}"),
                diger_oku(isim, miktar),
                lambda k, i=isim, m=miktar: {"Açıklama": k[i], "Miktar": k[m],
                                             "Tarih": k["tarih"]}))

        borc = Bolum(
            self, "Alınacak ödemeler", "tahsilat.json", self.tahsilatlar,
            [("Doktor", []), ("Miktar", None), ("Tarih", None)],
            [T("Tarih"), T("Doktor"), f"{T('Ödenen')} ({para()})"],
            lambda k: (k["tarih"], k["doktor"], f"{k['miktar']:.2f}"), odeme_oku,
            lambda k: {"Doktor": k["doktor"], "Miktar": k["miktar"], "Tarih": k["tarih"]})
        self.bolumler.append(borc)
        secim = borc.f["Doktor"]
        secim.configure(postcommand=lambda: secim.configure(
            values=sorted({k["doktor"] for k in self.isler})))
        self.t_borc = self.tablo(borc.ust, [T(x) for x in (
            "Doktor", "Toplam iş", "Ödenen", "Alınacaklar")])
        self.t_borc.configure(height=5)
        self.gecikme = ttk.Label(borc.ust, foreground=KIRMIZI, font=("", 13, "bold"), wraplength=900)
        self.gecikme.pack(anchor="w", padx=4)

        odeme = Bolum(
            self, "Yapılacak ödemeler", "odemeler.json", self.odemeler,
            [("Kategori", [T(g) for g in GRUPLAR]), ("Nereye", []), ("Açıklama", None),
             ("Miktar", None), ("Tarih", None)],
            [T("Tarih"), T("Kategori"), T("Nereye"), T("Açıklama"), f"{T('Ödenen')} ({para()})"],
            lambda k: (k["tarih"], T(k.get("kategori", "-")), k.get("nereye", "-"),
                       k["isim"], f"{k['miktar']:.2f}"),
            odeme_yap_oku,
            lambda k: {"Kategori": T(k["kategori"]) if "kategori" in k else "",
                       "Nereye": k.get("nereye", ""), "Açıklama": k["isim"],
                       "Miktar": k["miktar"], "Tarih": k["tarih"]})
        yerler = odeme.f["Nereye"]
        yerler.configure(postcommand=lambda: yerler.configure(
            values=sorted({k["nereye"] for k in self.odemeler if k.get("nereye")})))
        self.bolumler.append(odeme)
        self.odeme_ozeti = ttk.Label(odeme.ust, font=("", 16, "bold"), foreground=BASLIK)
        self.odeme_ozeti.pack(anchor="w", padx=4, pady=(8, 0))
        self.t_grup = self.tablo(odeme.ust, [T("Kategori"), f"{T('Borç')} ({para()})",
                                             T("Ödenen"), T("Kalan"), T("Nereye")])
        self.t_grup.configure(height=4)
        self.t_gider = self.tablo(odeme.ust, [T("Tarih"), T("Doktor"), T("İş türü"),
                                              f"{T('Geliş')} ({para()})"])
        self.t_gider.configure(height=4)

        sabit = Bolum(
            self, "Sabit giderler", "sabit.json", self.sabitler,
            [("Açıklama", None), ("Miktar", None), ("Tarih", None)],
            [T("Tarih"), T("Açıklama"), f"{T('Miktar')} ({para()})"],
            lambda k: (k["tarih"], k["isim"], f"{k['miktar']:.2f}"),
            diger_oku("isim", "miktar"),
            lambda k: {"Açıklama": k["isim"], "Miktar": k["miktar"], "Tarih": k["tarih"]})
        self.bolumler.append(sabit)

        isler = self.bolumler[0]
        isler.karma = Karma(isler)
        isler.karma.acik = False
        for olay in ("<<ComboboxSelected>>", "<KeyRelease>"):
            isler.f["İş türü"].bind(olay, isler.karma.tur_degisti)
        oto = ["", ""]  # son otomatik yazılan; elle yazılan fiyatın üzerine yazılmaz

        self.exo_isler = isler

        def fiyatla(_):
            tur = tur_kodu(isler.f["İş türü"].get())
            isler.karma.tur_degisti()
            if tur == "Karışık iş":
                return
            for n, (ad, fiyat) in enumerate(zip(("Diş başı geliş", "Diş başı satış"), fiyat_listesi(tur))):
                if isler.f[ad].get() in ("", oto[n]):
                    yaz(isler.f[ad], fiyat)
                    oto[n] = fiyat

        isler.f["İş türü"].bind("<<ComboboxSelected>>", fiyatla)

        s = self.sayfa("Aylık / yıllık rapor")
        yil_metni = T("Yıl") + ":"
        ust = ttk.Frame(s)
        ust.pack(fill="x")
        ttk.Label(ust, text=yil_metni).pack(side="left", padx=4)
        self.yil = ttk.Entry(ust, width=8, font="TkTextFont")
        self.yil.insert(0, date.today().year)
        self.yil.pack(side="left")
        ttk.Button(ust, text=T("Göster"), command=self.rapor).pack(side="left", padx=4)
        ttk.Button(ust, text=T("PDF kaydet"), command=self.rapor_pdf).pack(side="left", padx=4)
        self.toplam = ttk.Label(s, font=("", 16, "bold"), foreground=BASLIK)
        self.toplam.pack(side="bottom", anchor="w", padx=4, pady=6)
        self.t_rapor = self.tablo(s, [T(x) for x in (
            "Ay", "Satış", "İş maliyeti", "Diğer gider", "Net kâr")])
        self.grafik_sekmesi()
        self.dokum_sekmesi()
        self.stok_sekmesi()
        self.exo_sekmesi()
        self.fiyat_sekmesi()
        self.doktor_sekmesi()
        self.profil_sekmesi()
        self.aciklamalari_koy()
        self.menu_kur(yan)
        renklendir(pencere)
        self.yenile()

    def stok_sekmesi(self):
        self.stoklar = yukle("stok.json")
        malzemeler = ("Zircon blok", "Metal")

        def oku(d):
            ad = next((m for m in malzemeler if T(m) == d["Malzeme"]), d["Malzeme"])
            if not ad:
                raise ValueError
            return {"tarih": tarih(d["Tarih"]), "malzeme": ad,
                    "aciklama": d["Açıklama"], "miktar": sayi(d["Tutar"])}

        def doldur(k):
            return {"Tarih": k["tarih"], "Malzeme": T(k["malzeme"]),
                    "Açıklama": k.get("aciklama", ""), "Tutar": f"{k['miktar']:.2f}"}

        self.bolumler.append(Bolum(
            self, "Stok", "stok.json", self.stoklar,
            [("Tarih", None), ("Malzeme", [T(m) for m in malzemeler]), ("Açıklama", None), ("Tutar", None)],
            [T(x) for x in ("Tarih", "Malzeme", "Açıklama", "Tutar")],
            lambda k: (k["tarih"], T(k["malzeme"]), k.get("aciklama", ""), f"{k['miktar']:.2f}"),
            oku, doldur))

    def stok_aktar(self):
        """Stok alımları Diğer giderlerde de görünür; ekleme, silme, geri alma birlikte yürür."""
        yeni = []
        for k in self.stoklar:
            asil = k.get("_asil") or {**k, "para": PROFIL.get("para", "EUR")}
            gider = {"tarih": k["tarih"], "para": asil["para"], "stok": True, "miktar": asil["miktar"],
                     "isim": f"{T(k['malzeme'])} {k.get('aciklama', '')}".strip()}
            yeni.append(dict(gider, miktar=k["miktar"], _asil=gider))
        if yeni != [k for k in self.giderler if k.get("stok")]:
            self.giderler[:] = [k for k in self.giderler if not k.get("stok")] + yeni
            kaydet("harcamalar.json", self.giderler)
            next(b for b in self.bolumler if b.dosya == "harcamalar.json").temizle()

    def exo_sekmesi(self):
        s = self.exo_sayfa = self.sayfa("Onay bekleyenler")
        dugme = ttk.Frame(s)
        dugme.pack(fill="x")
        for ad, islev in (("Klasör seç", self.exo_sec), ("Otomatik ara", self.exo_ara),
                          ("Bağlantıyı kaldır", lambda: self.exo_bagla("")),
                          ("Forma aktar", self.exo_aktar), ("Listeden çıkar", self.exo_cikar)):
            ttk.Button(dugme, text=T(ad), command=islev).pack(side="left", padx=4)
        tk.Frame(dugme, width=1, bg=CIZGI).pack(side="left", fill="y", padx=(8, 0))
        ttk.Label(dugme, text=T(ACIKLAMA["Onay bekleyenler"][0]), wraplength=620).pack(side="left", padx=12)
        self.exo_yol = ttk.Label(s, text=PROFIL.get("exo_klasor", ""))
        self.exo_yol.pack(anchor="w", padx=4)
        self.t_exo = self.tablo(s, [T(x) for x in ("Tarih", "Doktor", "İş türü", "Diş sayısı")])
        self.t_exo.bind("<Double-1>", lambda e: self.exo_aktar())
        self.bekleyenler = {}
        self.pencere.after(500, self.exo_dongu)
        self.sekmeler.bind("<<NotebookTabChanged>>", lambda e: self.exo_yenile(), add="+")

    def exo_dongu(self):
        if self.t_exo.winfo_exists():  # arayüz yeniden kurulunca eski döngü biter
            self.exo_yenile()
            self.pencere.after(60_000, self.exo_dongu)

    def exo_turler(self, proje):
        adet = {}
        for m in proje["disler"]:
            k = m.casefold()
            tur = next((t for t in TURLER if t.casefold() == k), None) or (
                "Zircon" if "zirc" in k else
                "Laser metal" if any(x in k for x in ("cocr", "metal", "nem", "laser")) else m)
            adet[tur] = adet.get(tur, 0) + 1
        return adet

    def exo_yenile(self):
        klasor, gorulen = PROFIL.get("exo_klasor"), set(PROFIL.get("exo_islenen", []))
        hepsi = list(exocad.projeler(klasor, PROFIL.get("exo_baslangic", ""))) if klasor else []
        yeni = {p["id"]: p for p in hepsi if p["disler"] and p["id"] not in gorulen}
        if klasor:  # liste boşsa nedeni görünsün
            self.exo_yol.config(text=f"{klasor}   ({T('okunan proje')}: {len(hepsi)}, "
                                f"{T('daha önce eklenen veya atlanan')}: {sum(p['id'] in gorulen for p in hepsi)})")
        self.sekmeler.tab(self.exo_sayfa, text=T("Onay bekleyenler") + (f" ({len(yeni)})" if yeni else ""))
        if yeni == self.bekleyenler:
            return  # seçim kaybolmasın
        self.bekleyenler = yeni
        self.t_exo.delete(*self.t_exo.get_children())
        for i, p in yeni.items():
            adet = self.exo_turler(p)
            self.t_exo.insert("", "end", iid=i, values=(
                p["tarih"], p["doktor"], " + ".join(T(t) for t in adet), sum(adet.values())))
        serit(self.t_exo)

    def exo_bagla(self, klasor):
        if klasor:
            metin = simpledialog.askstring(
                "DentLedger", T("Hangi tarihten sonraki projeler gelsin? (GG-AA-YYYY)"),
                initialvalue=f"01-01-{date.today().year}", parent=self.pencere)
            if metin is None:
                return
            try:
                bas = datetime.strptime(metin.strip(), BICIM).date().isoformat()
            except ValueError:
                messagebox.showwarning("DentLedger", T("Hatalı bilgi"))
                return
            PROFIL["exo_baslangic"] = bas
        PROFIL["exo_klasor"] = klasor
        self.exo_yol.config(text=klasor)
        self.exo_gorildi([])

    def exo_gorildi(self, kimlikler):
        PROFIL["exo_islenen"] = sorted({*PROFIL.get("exo_islenen", []), *kimlikler})
        kaydet("profil.json", dict(PROFIL))
        self.exo_yenile()

    def exo_sec(self):
        if klasor := filedialog.askdirectory():
            self.exo_bagla(klasor)

    def exo_ara(self):
        self.pencere.config(cursor="watch")
        self.pencere.update()
        klasor = exocad.ara()
        self.pencere.config(cursor="")
        if not klasor:
            messagebox.showinfo("DentLedger", T("CAD-Data bulunamadı. Klasörü kendiniz seçin."))
            self.exo_sec()
        elif messagebox.askyesno("DentLedger", f"{klasor} ?"):
            self.exo_bagla(klasor)
        else:
            self.exo_sec()

    def exo_cikar(self):
        secim = self.t_exo.selection()
        if secim and messagebox.askyesno(T("Sil"), f"{T('Listeden çıkar')}? ({len(secim)})"):
            self.exo_gorildi(secim)

    def exo_aktar(self):
        secim = self.t_exo.selection()
        if not secim:
            return
        p, isler = self.bekleyenler[secim[0]], self.exo_isler
        sade = lambda x: x.casefold().replace(" ", "").replace(".", "")
        doktor = next((k["doktor"] for k in self.isler if sade(k["doktor"]) == sade(p["doktor"])), p["doktor"])

        def fiyatlar(tur):  # fiyat listesi, yoksa son kullanılan
            son = next((x for k in reversed(self.isler) for x in kalemler(k) if x["tur"] == tur), {})
            adet = son.get("adet") or 1
            return [v or (f"{son[a] / adet:.2f}" if a in son else "")
                    for v, a in zip(fiyat_listesi(tur), ("alis", "satis"))]

        isler.temizle()
        adetler = self.exo_turler(p)
        if len(adetler) > 1:
            isler.karma.doldur([dict(zip(("İş türü", *isler.karma.ALANLAR), (t, n, *fiyatlar(t))))
                                for t, n in adetler.items()])
            alanlar = {"İş türü": T("Karışık iş")}
        else:
            (tur, n), = adetler.items()
            alanlar = dict(zip(("İş türü", "Diş sayısı", "Diş başı geliş", "Diş başı satış"),
                               (T(tur), n, *fiyatlar(tur))))
        for ad, deger in {"Tarih": p["tarih"], "Doktor": doktor, **alanlar}.items():
            yaz(isler.f[ad], deger)
        isler.bekleyen = p["id"]
        self.sekmeler.select(isler.sayfa)

    def fiyat_sekmesi(self):
        s = self.fiyat_sayfa = self.sayfa("Fiyat listesi")
        for n, ad in enumerate(("Kategori", "Diş başı geliş", "Diş başı satış")):
            ttk.Label(s, text=T(ad)).grid(row=0, column=n, sticky="w", padx=8)
        kutular = {}
        for r, g in enumerate((g for g in GRUPLAR if g != "Diğer"), 1):
            ttk.Label(s, text=T(g)).grid(row=r, column=0, sticky="w", padx=8, pady=4)
            kutular[g] = [ttk.Entry(s, width=14, font="TkTextFont") for _ in range(2)]
            for n, (w, fiyat) in enumerate(zip(kutular[g], fiyat_listesi(GRUPLAR[g][0])), 1):
                w.insert(0, fiyat)
                w.grid(row=r, column=n, padx=8, pady=4)

        def sakla(sessiz=False):
            try:
                fiyatlar = {g: {"para": PROFIL.get("para", "EUR"),
                                **{a: sayi(w.get()) if w.get().strip() else None
                                   for a, w in zip(("alis", "satis"), ws)}}
                            for g, ws in kutular.items()}
            except ValueError:
                messagebox.showwarning("DentLedger", T("Hatalı bilgi"))
                return False
            PROFIL["fiyatlar"] = fiyatlar
            kaydet("profil.json", dict(PROFIL))
            if not sessiz:
                messagebox.showinfo("DentLedger", T("Dosya kaydedildi."))
            return True

        def yeniden_kur():
            for w in self.pencere.winfo_children():
                w.destroy()
            yeni = Program(self.pencere)
            yeni.sekmeler.select(yeni.fiyat_sayfa)

        def degistir(liste):
            PROFIL["kategoriler"] = liste
            kaydet("profil.json", dict(PROFIL))
            self.pencere.after(10, yeniden_kur)

        def ekle():
            ad = yeni_ad.get().strip()
            dolu = {x.casefold() for a in (*TURLER, *GRUPLAR, "Karışık iş") for x in (a, T(a))}
            if not ad:
                return
            if ad.casefold() in dolu:
                messagebox.showwarning("DentLedger", T("Bu ad zaten var."))
            elif sakla(True):
                degistir([*PROFIL.get("kategoriler", []), ad])

        def sil(ad):
            if (any(x["tur"] == ad for k in self.isler for x in kalemler(k))
                    or any(k.get("kategori") == ad for k in self.odemeler)):
                messagebox.showwarning("DentLedger", T("Bu kategori kayıtlarda kullanılıyor, silinemez."))
            elif messagebox.askyesno(T("Sil"), f"{ad}?") and sakla(True):
                PROFIL["fiyatlar"].pop(ad, None)
                degistir([x for x in PROFIL["kategoriler"] if x != ad])

        son = len(GRUPLAR) + 1
        for r, g in enumerate(kutular, 1):
            if g in PROFIL.get("kategoriler", []):
                ttk.Button(s, text=T("Sil"), command=lambda a=g: sil(a)).grid(row=r, column=3)
        ttk.Button(s, text=T("Kaydet"), command=sakla).grid(row=son, column=1, pady=8)
        ttk.Label(s, text=T("Yeni kategori")).grid(row=son + 1, column=0, sticky="w", padx=8)
        yeni_ad = ttk.Entry(s, width=18, font="TkTextFont")
        yeni_ad.grid(row=son + 1, column=1, padx=8)
        yeni_ad.bind("<Return>", lambda e: ekle())
        ttk.Button(s, text=T("Ekle"), command=ekle).grid(row=son + 1, column=2, sticky="w")

    def doktor_sekmesi(self):
        s = self.sayfa("Doktor raporu")
        self.t_doktor = self.tablo(s, [T("Doktor"), T("İş sayısı"), f"{T('Satış')} ({para()})",
                                       f"{T('Kâr')} ({para()})", T("Ort. ödeme (gün)")])

    def doktor_yenile(self):
        self.t_doktor.delete(*self.t_doktor.get_children())
        satirlar = []
        for d in {k["doktor"] for k in self.isler}:
            isler = [k for k in self.isler if k["doktor"] == d]
            gun = odeme_suresi(isler, [k for k in self.tahsilatlar if k["doktor"] == d])
            satis = sum(k["satis"] for k in isler)
            satirlar.append((satis - sum(k["alis"] for k in isler), d, len(isler), satis, gun))
        for kar, d, adet, satis, gun in sorted(satirlar, reverse=True):  # en kârlı üstte
            self.t_doktor.insert("", "end", values=(
                d, adet, f"{satis:.2f}", f"{kar:.2f}", "-" if gun is None else gun))
        serit(self.t_doktor)

    def aciklamalari_koy(self):
        for isim in self.sekmeler.tabs():
            s = self.pencere.nametowidget(isim)
            if s.ad == "Onay bekleyenler":  # orada düğmelerin yanında durur
                continue
            etiket = ttk.Label(s, text=T(ACIKLAMA[s.ad][0]), wraplength=900)
            cizgi = tk.Frame(s, height=1, bg=CIZGI)
            if s.grid_slaves():  # her şey iki satır aşağı kayar
                for w in s.grid_slaves():
                    w.grid_configure(row=int(w.grid_info()["row"]) + 2)
                etiket.grid(row=0, column=0, columnspan=6, sticky="w", padx=4, pady=(0, 6))
                cizgi.grid(row=1, column=0, columnspan=6, sticky="ew", pady=(0, 8))
            else:
                ilk = s.pack_slaves()[0]
                etiket.pack(anchor="w", padx=4, pady=(0, 6), before=ilk)
                cizgi.pack(fill="x", pady=(0, 8), before=ilk)

    def sayfa(self, ad):
        s = ttk.Frame(self.sekmeler, padding=8)
        s.ad = ad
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
        toplamlar = [0] * 4
        self.netler = []
        for ay, ad in enumerate(AYLAR, 1):
            donem = f"-{ay:02d}-{yil}"

            def topla(liste, alan):
                return sum(k[alan] for k in liste if k["tarih"].endswith(donem))

            satis, alis = topla(self.isler, "satis"), topla(self.isler, "alis")
            gider = topla(self.giderler, "miktar")
            degerler = [satis, alis, gider, satis - alis - gider]
            toplamlar = [a + b for a, b in zip(toplamlar, degerler)]
            self.netler.append(degerler[3])
            self.t_rapor.insert("", "end", values=[T(ad)] + [f"{d:.2f}" for d in degerler])
        serit(self.t_rapor)
        self.ciz_grafik()
        satis, alis, gider, net = toplamlar
        self.toplam.config(text=f"{yil}    {T('Toplam gelir')}: {satis:.2f} {para()}    "
                                f"{T('Toplam gider')}: {alis + gider:.2f} {para()}    "
                                f"{T('Net kâr')}: {net:.2f} {para()}")

    # 2) süzme
    def suzgec_kur(self, b):
        kutular = []
        for n, ad in enumerate(("Doktor", "İş türü", "Başlangıç", "Bitiş")):
            ttk.Label(b.ust, text=T(ad)).grid(row=0, column=n, sticky="w", padx=4)
            w = (ttk.Combobox(b.ust, values=[""] + [tur_metni(tur) for tur in TURLER], width=14, font="TkTextFont")
                 if ad == "İş türü" else ttk.Entry(b.ust, width=14, font="TkTextFont"))
            w.grid(row=1, column=n, padx=4, pady=4)
            kutular.append(w)
        b.ara_kutusu = kutular[0]
        for w in kutular:
            w.bind("<Return>", lambda e: uygula())

        def uygula():
            doktor, tur, bas, bit = (w.get().strip() for w in kutular)
            tur = tur_kodu(tur)
            try:
                bas = datetime.strptime(bas, BICIM) if bas else datetime.min
                bit = datetime.strptime(bit, BICIM) if bit else datetime.max
            except ValueError:
                messagebox.showwarning(T("Hatalı bilgi"), "DD-MM-YYYY")
                return
            b.suzgec = lambda k: (
                doktor.lower() in k["doktor"].lower() and tur in ("", *[x["tur"] for x in kalemler(k)])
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
        for ad, komut in (("Göster", self.dokum), ("PDF kaydet", self.fis_pdf),
                          ("TXT kaydet", self.fis_kaydet),
                          ("Tüm doktorların PDF'leri", self.toplu_pdf)):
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
        satirlar = [PROFIL[a] for a in ("lab", "ad", "adres") if PROFIL.get(a)]
        donem = yil if ay == T("Tümü") else f"{int(ay):02d}-{yil}"
        satirlar += ["", f"{T('Doktor')}: {doktor}", f"{T('Dönem')}: {donem}", "-" * 56]
        for k in isler:
            for x in kalemler(k):
                satirlar.append(f"{k['tarih']}  {x['tur']:<18}{x.get('adet', 1) or '-':>4}"
                                f"{x['satis']:>14.2f}")
            if doktor == T("Tümü"):
                satirlar.append(f"            {k['doktor']}")
        satirlar += ["-" * 56, f"{T('İş sayısı')}: {len(isler)}",
                     f"{T('Toplam')}: {sum(k['satis'] for k in isler):.2f} {para()}"]
        if doktor != T("Tümü"):
            is_, odenen = self.borclar().get(doktor, (0, 0))
            satirlar.append(f"{T('Alınacaklar')}: {is_ - odenen:.2f} {para()}")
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
            messagebox.showerror("DentLedger", T("Dosya kaydedilemedi."))
            return
        messagebox.showinfo("DentLedger", T("Dosya kaydedildi."))

    def fis_kaydet(self):
        self.dokum()
        self.dosyaya_yaz(".txt", lambda f: f.write(self.fis.get("1.0", "end").replace("\n", "\r\n")))


    def eski_fiyatlar(self, alan):
        # Daha önce girilen diş başı fiyatlar; en son girilen en üstte, tekrarsız.
        return list(dict.fromkeys(
            f"{round(k[alan] / k['adet'] if 'adet' in k else k[alan], 4):g}"
            for is_ in reversed(self.isler) for k in kalemler(is_)
            if k.get("adet", 1) and k[alan]))

    def borclar(self):
        d = {}
        for k in self.isler:
            d.setdefault(k["doktor"], [0, 0])[0] += k["satis"]
        for k in self.tahsilatlar:
            d.setdefault(k["doktor"], [0, 0])[1] += k["miktar"]
        return d

    def gecikme_metni(self):
        adlar = gecikenler(self.isler, self.tahsilatlar, date.today())
        return f"{T('5 aydan uzun süredir ödemeyen:')} {', '.join(adlar)}" if adlar else ""

    def kapat(self):
        yer = PROFIL.get("yedek")
        if yer:
            try:
                # Klasör yoksa (USB takılı değil) yenisi oluşturulmaz, uyarılır.
                if not os.path.isdir(yer):
                    raise OSError
                kopyala(kasa.DIZIN, os.path.join(yer, "dentledger-yedek-" + damga()[:8]))
                PROFIL["son_yedek"] = date.today().isoformat()
                kaydet("profil.json", dict(PROFIL))
            except OSError:
                messagebox.showwarning("DentLedger", f"{T('Otomatik yedek alınamadı.')}\n{yer}")
        self.pencere.destroy()

    def odeme_yenile(self):
        # Gideri yazılan her iş borçtur; ödemeler toplamdan düşülür.
        isler = sorted((k for k in self.isler if k["alis"] > 0), reverse=True,
                       key=lambda k: datetime.strptime(k["tarih"], BICIM))
        self.t_gider.delete(*self.t_gider.get_children())
        borclar = dict.fromkeys(GRUPLAR, 0)
        for k in isler:
            for x in kalemler(k):
                if x["alis"] > 0:
                    borclar[grup(x["tur"])] += x["alis"]
                    self.t_gider.insert("", "end", values=(
                        k["tarih"], k["doktor"], x["tur"], f"{x['alis']:.2f}"))
        serit(self.t_gider)
        self.t_grup.delete(*self.t_grup.get_children())
        for g, tutar in borclar.items():
            odemeler = [k for k in self.odemeler if k.get("kategori") == g]
            odendi = sum(k["miktar"] for k in odemeler)
            if tutar or odendi:
                self.t_grup.insert("", "end", values=(
                    T(g), f"{tutar:.2f}", f"{odendi:.2f}", f"{tutar - odendi:.2f}",
                    ", ".join(sorted({k["nereye"] for k in odemeler}))))
        serit(self.t_grup)
        borc = sum(k["alis"] for k in isler)
        odenen = sum(k["miktar"] for k in self.odemeler)
        self.odeme_ozeti.config(text="    ".join(
            f"{T(ad)}: {x:.2f} {para()}" for ad, x in
            (("Toplam borç", borc), ("Ödenen", odenen), ("Kalan", borc - odenen))))

    def kisayol(self, olay):
        # Kiril klavyede de çalışsın diye tuş koduna da bakılır (Windows).
        tus = olay.keysym.lower()
        kod = chr(olay.keycode).lower() if 65 <= olay.keycode <= 90 else ""
        bolum = next((b for b in self.bolumler if b.sayfa.winfo_ismapped()), None)
        sekmeler = self.sekmeler.tabs()
        if "s" in (tus, kod):
            if bolum:
                bolum.ekle()
            elif self.profil_sayfa.winfo_ismapped():
                self.profili_kaydet()
        elif "z" in (tus, kod) and bolum:
            bolum.geri_al()
        elif "f" in (tus, kod):
            self.sekmeler.select(sekmeler[0])
            self.bolumler[0].ara_kutusu.focus_set()
        elif "n" in (tus, kod):
            bolum = bolum or self.bolumler[0]
            self.sekmeler.select(bolum.sayfa)
            bolum.temizle(True)
            next(iter(bolum.f.values())).focus_set()
        elif tus.isdigit() and 0 < int(tus) <= len(sekmeler):
            self.sekmeler.select(sekmeler[int(tus) - 1])

    def vazgec(self, olay):
        for b in self.bolumler:
            if b.sayfa.winfo_ismapped():
                b.temizle(True)

    def kart_kur(self, ana):
        kutu = ttk.Frame(ana)
        kutu.pack(fill="x", padx=8, pady=(10, 0))
        self.kartlar, self.farklar = [], []
        for n, ad in enumerate(("Bu ay gelir", "Bu ay gider", "Bu ay net kâr",
                                "Bu ay iş sayısı", "Bu ay diş sayısı", "Alınacaklar")):
            k = tk.Frame(kutu, bg=ACIK, padx=12, pady=8)
            k.grid(row=0, column=n, sticky="nsew", padx=4)
            kutu.columnconfigure(n, weight=1, uniform="kart")
            tk.Label(k, text=T(ad), bg=ACIK, fg=YAZI, font=("", 10)).pack(anchor="w")
            deger = tk.Label(k, bg=ACIK, fg=BASLIK, font=("", 18, "bold"))
            deger.pack(anchor="w")
            self.kartlar.append(deger)
            if ad != "Alınacaklar":
                fark = tk.Label(k, bg=ACIK, fg=YAZI, font=("", 10))
                fark.pack(anchor="w")
                self.farklar.append(fark)

    def borc_yenile(self):
        borclar = self.borclar()
        self.t_borc.delete(*self.t_borc.get_children())
        for ad, (toplam, odenen) in sorted(borclar.items(), key=lambda x: x[1][1] - x[1][0]):
            self.t_borc.insert("", "end", values=(
                ad, f"{toplam:.2f}", f"{odenen:.2f}", f"{toplam - odenen:.2f}"))
        serit(self.t_borc)
        geciken = gecikenler(self.isler, self.tahsilatlar, date.today())
        self.t_borc.tag_configure("gec", foreground=KIRMIZI)
        for oge in self.t_borc.get_children():
            if str(self.t_borc.item(oge, "values")[0]) in geciken:
                self.t_borc.item(oge, tags=(*self.t_borc.item(oge, "tags"), "gec"))
        self.gecikme.config(text=self.gecikme_metni())
        ay = date.today().strftime("-%m-%Y")

        def topla(liste, alan):
            return sum(k[alan] for k in liste if k["tarih"].endswith(ay))

        gelir = topla(self.isler, "satis")
        gider = topla(self.isler, "alis") + topla(self.giderler, "miktar")
        dis = sum(k.get("adet", 1) for k in self.isler if k["tarih"].endswith(ay))
        is_sayisi = sum(k["tarih"].endswith(ay) for k in self.isler)
        kalan = sum(max(t - o, 0) for t, o in borclar.values())
        for etiket, metin in zip(self.kartlar, (
                f"{gelir:.2f} {para()}", f"{gider:.2f} {para()}", f"{gelir - gider:.2f} {para()}",
                is_sayisi, dis, f"{kalan:.2f} {para()}")):
            etiket.config(text=metin)

        def donem(bas, bit):
            def sec(liste):
                return [k for k in liste if bas <= datetime.strptime(k["tarih"], BICIM).date() <= bit]
            isler = sec(self.isler)
            satis = sum(k["satis"] for k in isler)
            masraf = sum(k["alis"] for k in isler) + sum(k["miktar"] for k in sec(self.giderler))
            return (satis, masraf, satis - masraf, len(isler),
                    sum(k.get("adet", 1) for k in isler))

        bugun = date.today()
        # Sıra: gelir, gider, kâr, iş, diş. Giderde artış kötüdür.
        for n, (etiket, bu, once) in enumerate(zip(
                self.farklar, donem(bugun.replace(day=1), bugun), donem(*gecen_donem(bugun)))):
            metin, yon = degisim(bu, once)
            iyi = -yon if n == 1 else yon
            etiket.config(text=f"{metin} {T('geçen aya göre')}",
                          fg=YESIL if iyi > 0 else KIRMIZI if iyi < 0 else YAZI)

    def grafik_sekmesi(self):
        s = self.sayfa("Grafik / Analiz")
        ust = ttk.Frame(s)
        ust.pack(fill="x", pady=(0, 6))
        self.secim, self.g_dugmeler = "Net kâr", {}
        for n, ad in enumerate(("Net kâr", "Gelir", "Gider", "Gelir / Gider", "İş sayısı",
                                "İş türüne göre kâr", "Doktorlara göre ciro",
                                "Alınacaklar", "Doktorlara göre kâr", "İş türüne göre sayı",
                                "Alınan / Ödenen", "Yıllara göre net kâr")):
            b = ttk.Button(ust, text=T(ad), command=lambda a=ad: self.grafik_sec(a))
            b.grid(row=n // 4, column=n % 4, sticky="ew", padx=3, pady=3)
            ust.columnconfigure(n % 4, weight=1, uniform="g")
            self.g_dugmeler[ad] = b
        self.karsilastir = tk.BooleanVar(master=self.pencere)
        self.kutu_karsilastir = ttk.Checkbutton(
            ust, text=T("Karşılaştır"), variable=self.karsilastir, command=self.ciz_grafik)
        self.kutu_karsilastir.grid(row=3, column=2, sticky="e")
        yil_kutu = ttk.Frame(ust)
        yil_kutu.grid(row=3, column=3, sticky="e")
        ttk.Label(yil_kutu, text=T("Yıl") + ":").pack(side="left", padx=4)
        self.g_yil = ttk.Combobox(yil_kutu, width=8, font="TkTextFont")
        self.g_yil.configure(postcommand=lambda: self.g_yil.configure(values=sorted(
            {k["tarih"][-4:] for k in self.isler + self.giderler}
            | {str(date.today().year)}, reverse=True)))
        self.g_yil.set(date.today().year)
        for olay in ("<<ComboboxSelected>>", "<Return>"):
            self.g_yil.bind(olay, lambda e: self.ciz_grafik())
        self.g_yil.pack(side="left")
        ttk.Button(yil_kutu, text=T("PDF kaydet"), command=self.grafik_pdf).pack(
            side="left", padx=6)
        self.cizim = tk.Canvas(s, bg=BEYAZ, highlightthickness=0)
        self.cizim.pack(fill="both", expand=True)
        self.cizim.bind("<Configure>", lambda e: self.ciz_grafik())

    def grafik_sec(self, ad):
        self.secim = ad
        self.ciz_grafik()

    def grafik_serileri(self, zemin):
        """Karşılaştır açıksa aylık grafiklere önceki yılı soluk olarak ekler."""
        etiketler, seriler, parali = self.grafik_verisi()
        yil = self.g_yil.get().strip()
        aylik = etiketler == [T(a)[:3] for a in AYLAR]
        gruplu = " göre " in self.secim and self.secim not in TUM_ZAMAN
        if not (self.karsilastir.get() and yil.isdigit() and (aylik or gruplu)):
            return etiketler, seriler, parali, False
        bu = self.son_top if gruplu else None
        onceki = self.grafik_verisi(str(int(yil) - 1))[1]
        if gruplu:  # iki yılın adları birleştirilip aynı sıraya dizilir
            eski = self.son_top
            adlar = sorted({*bu, *eski}, key=lambda a: (-bu.get(a, 0), -eski.get(a, 0), a))[:10]
            etiketler = [a[:16] for a in adlar]
            seriler = [(self.secim, MAVI, [bu.get(a, 0) for a in adlar])]
            onceki = [(None, None, [eski.get(a, 0) for a in adlar])]
        ikili = []
        for (ad, renk, degerler), (_, _, eski) in zip(seriler, onceki):
            ikili += [(f"{T(ad)} {int(yil) - 1}", soluk(renk, zemin), eski), (ad, renk, degerler)]
        return etiketler, ikili, parali, True

    def grafik_verisi(self, yil=None):
        """(etiketler, [(ad, renk, değerler)], para mı) döndürür."""
        ad, yil = self.secim, yil or self.g_yil.get().strip()
        yillik = [k for k in self.isler if k["tarih"].endswith(yil)]
        if ad == "Alınacaklar":  # tüm zamanlar
            top = {d: t - o for d, (t, o) in self.borclar().items() if t - o > 0.005}
        elif ad == "Yıllara göre net kâr":
            top = {}
            for liste, alan, isaret in ((self.isler, "satis", 1), (self.isler, "alis", -1),
                                        (self.giderler, "miktar", -1)):
                for k in liste:
                    y = k["tarih"][-4:]
                    top[y] = top.get(y, 0) + isaret * k[alan]
            yillar = sorted(top)[-10:]
            return yillar, [(ad, MAVI, [top[y] for y in yillar])], True
        elif " göre " in ad:
            alan = "tur" if ad.startswith("İş") else "doktor"
            top = {}
            # İş türü grafiklerinde karışık işin her satırı kendi türüne yazılır.
            for k in yillik:
                for x in kalemler(k) if alan == "tur" else [k]:
                    if ad.endswith("sayı"):
                        deger = 1
                    else:
                        deger = x["satis"] - (x["alis"] if ad.endswith("kâr") else 0)
                    top[x[alan]] = top.get(x[alan], 0) + deger
        else:
            top = None
        if top is not None:
            self.son_top = top
            sirali = sorted(top.items(), key=lambda x: -x[1])[:10]
            return ([a[:16] for a, _ in sirali], [(ad, MAVI, [v for _, v in sirali])],
                    not ad.endswith("sayı"))
        aylar = [T(a)[:3] for a in AYLAR]
        if ad == "Alınan / Ödenen":  # gerçekten el değiştiren para
            alinan, odenen = [0] * 12, [0] * 12
            for liste, hedef in ((self.tahsilatlar, alinan), (self.odemeler, odenen)):
                for k in liste:
                    if k["tarih"].endswith(yil):
                        hedef[int(k["tarih"][3:5]) - 1] += k["miktar"]
            return aylar, [("Alınan", "#2e7d32", alinan), ("Ödenen", KIRMIZI, odenen)], True
        gelir, gider, adet = ([0] * 12 for _ in range(3))
        for liste, alan, hedef in ((self.isler, "satis", gelir), (self.isler, "alis", gider),
                                   (self.giderler, "miktar", gider)):
            for k in liste:
                if k["tarih"].endswith(yil):
                    hedef[int(k["tarih"][3:5]) - 1] += k[alan]
        for k in yillik:
            ay = int(k["tarih"][3:5]) - 1
            adet[ay] += 1
        seriler = {
            "Net kâr": [("Net kâr", MAVI, [a - b for a, b in zip(gelir, gider)])],
            "Gelir": [("Gelir", "#2e7d32", gelir)],
            "Gider": [("Gider", KIRMIZI, gider)],
            "Gelir / Gider": [("Gelir", "#2e7d32", gelir), ("Gider", KIRMIZI, gider)],
            "İş sayısı": [("İş sayısı", MAVI, adet)]}[ad]
        return aylar, seriler, ad != "İş sayısı"

    def toplam_etiketi(self, ad, cok_seri):
        # Alınacaklar tüm zamanları kapsar, o yüzden "yıllık" denmez.
        metin = T("Toplam" if self.secim in TUM_ZAMAN else "Yıllık toplam")
        return f"{T(ad)} - {metin}" if cok_seri else metin

    def ciz_grafik(self):
        for ad, b in self.g_dugmeler.items():
            b.configure(style="TButton" if ad == self.secim else "Pasif.TButton")
        # Tüm zamanları kapsayan grafiklerde karşılaştıracak yıl yoktur.
        self.kutu_karsilastir.state(["disabled" if self.secim in TUM_ZAMAN else "!disabled"])
        c = self.cizim
        c.delete("all")
        g, y = c.winfo_width(), c.winfo_height()
        if g < 100 or y < 150:
            return
        etiketler, seriler, parali, ikili = self.grafik_serileri(BEYAZ)

        def yazi(v):
            return f"{v:.0f} {para()}" if parali else f"{v:.0f}"

        baslik = T(self.secim)
        if self.secim not in TUM_ZAMAN:
            baslik += f" {self.g_yil.get()}"
        c.create_text(12, 16, anchor="w", fill=BASLIK, font=("", 15, "bold"), text=baslik)
        x = g - 12
        for ad, renk, degerler in reversed(seriler):
            oge = c.create_text(x, 42 if ikili else 16, anchor="e", fill=renk, font=("", 13, "bold"),
                          text=f"{self.toplam_etiketi(ad, len(seriler) > 1)}: "
                               f"{yazi(sum(degerler))}")
            x = c.bbox(oge)[0] - 20
        tum = [v for _, _, degerler in seriler for v in degerler]
        if not tum:
            c.create_text(g / 2, y / 2, text=T("Kayıt yok"), fill=YAZI)
            return
        ust, alt = max(0, *tum, 0), min(0, *tum, 0)
        olcek = (y - 120) / ((ust - alt) or 1)
        sifir, adim = 70 + ust * olcek, g / len(etiketler)
        genislik = min(adim * .7, 140) / len(seriler)
        for n, (_, renk, degerler) in enumerate(seriler):
            for i, v in enumerate(degerler):
                sol = i * adim + (adim - genislik * len(seriler)) / 2 + n * genislik
                tepe = sifir - v * olcek
                c.create_rectangle(sol, min(tepe, sifir), sol + genislik, max(tepe, sifir),
                                   width=0, fill=renk if v >= 0 else (
                                       soluk(KIRMIZI, BEYAZ) if ikili and n % 2 == 0 else KIRMIZI))
                if (n % 2 and v) if ikili else (v or len(seriler) == 1):
                    c.create_text(sol + genislik / 2, min(tepe, sifir) - 12, text=yazi(v),
                                  fill=YAZI, font=("", 10))
        for i, etiket in enumerate(etiketler):
            c.create_text(i * adim + adim / 2, y - 18, text=etiket, fill=YAZI)
        c.create_line(0, sifir, g, sifir, fill=BASLIK)

    def pdf_kaydet(self, ad, uret):
        yol = filedialog.asksaveasfilename(defaultextension=".pdf", initialfile=ad + ".pdf",
                                           filetypes=[("PDF", "*.pdf")])
        if not yol:
            return
        try:
            uret(yol)
        except OSError:
            messagebox.showerror("DentLedger", T("Dosya kaydedilemedi."))
            return
        messagebox.showinfo("DentLedger", T("Dosya kaydedildi."))

    def rapor_pdf(self):
        self.rapor()
        yil = self.yil.get().strip()
        t = self.t_rapor
        sutunlar = [t.heading(c, "text") for c in t["columns"]]
        satirlar = [t.item(n, "values") for n in t.get_children()]
        baslik = f"{T('Aylık / yıllık rapor')} {yil} ({para()})"
        ust = [PROFIL["lab"]] if PROFIL.get("lab") else []
        self.pdf_kaydet(f"rapor-{yil}", lambda yol: cikti.tablo(
            yol, baslik, ust, sutunlar, satirlar, [self.toplam.cget("text")]))

    def grafik_pdf(self):
        etiketler, seriler, parali, _ = self.grafik_serileri("#ffffff")
        baslik = T(self.secim)
        if self.secim not in TUM_ZAMAN:
            baslik += " " + self.g_yil.get()
        seriler = [(self.toplam_etiketi(a, len(seriler) > 1), renk, degerler)
                   for a, renk, degerler in seriler]
        self.pdf_kaydet("grafik", lambda yol: cikti.grafik(
            yol, baslik, etiketler, seriler,
            lambda v: f"{v:.0f} {para()}" if parali else f"{v:.0f}"))

    def fis_verisi(self, yil, ay, doktor, isler):
        # Doktora verilir: maliyet ve kâr yazılmaz.
        ust = [PROFIL[a] for a in ("lab", "ad", "adres") if PROFIL.get(a)]
        donem = yil if ay == T("Tümü") else f"{int(ay):02d}-{yil}"
        ust += [f"{T('Doktor')}: {doktor}", f"{T('Dönem')}: {donem}"]
        hepsi = doktor == T("Tümü")
        sutunlar = [T("Tarih")] + ([T("Doktor")] if hepsi else []) + [
            T("İş türü"), T("Diş sayısı"), f"{T('Toplam')} ({para()})"]
        satirlar = [[k["tarih"]] + ([k["doktor"]] if hepsi else []) + [
            x["tur"], x.get("adet", 1) or "-", f"{x['satis']:.2f}"]
            for k in isler for x in kalemler(k)]
        alt = [f"{T('İş sayısı')}: {len(isler)}",
               f"{T('Toplam')}: {sum(k['satis'] for k in isler):.2f} {para()}"]
        if not hepsi:
            toplam, odenen = self.borclar().get(doktor, (0, 0))
            alt.append(f"{T('Alınacaklar')}: {toplam - odenen:.2f} {para()}")
        return donem, lambda yol: cikti.tablo(yol, T("Döküm"), ust, sutunlar, satirlar, alt)

    def fis_pdf(self):
        donem, uret = self.fis_verisi(*self.secili_isler())
        self.pdf_kaydet(f"dokum-{donem}", uret)

    def toplu_pdf(self):
        yil, ay, _, _ = self.secili_isler()
        isler = sorted((k for k in self.isler if donemde(k, yil, ay)),
                       key=lambda k: datetime.strptime(k["tarih"], BICIM))
        yer = isler and filedialog.askdirectory()
        if not yer:
            return
        try:
            for n, d in enumerate(sorted({k["doktor"] for k in isler}), 1):
                donem, uret = self.fis_verisi(yil, ay, d, [k for k in isler if k["doktor"] == d])
                ad = re.sub(r'[\\/:*?"<>|]', "_", d)
                uret(os.path.join(yer, f"dokum-{donem}-{n:02d}-{ad}.pdf"))
        except OSError:
            messagebox.showerror("DentLedger", T("Dosya kaydedilemedi."))
            return
        messagebox.showinfo("DentLedger", T("Dosya kaydedildi."))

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
        self.yedek_etiketi = ttk.Label(yan, style="Menu.TButton", wraplength=170)
        self.yedek_etiketi.pack(side="bottom", fill="x")
        self.yedek_yaz()

    def yedek_yaz(self):
        son = PROFIL.get("son_yedek")
        metin = date.fromisoformat(son).strftime(BICIM) if son else "-"
        self.yedek_etiketi.config(text=f"{T('Son yedek:')} {metin}")

    def yedekle(self):
        if not messagebox.askokcancel(T("Yedekle"), T("YEDEK_BILGI")):
            return
        yer = filedialog.askdirectory()
        if not yer:
            return
        hedef = os.path.join(yer, "dentledger-yedek-" + damga())
        try:
            kopyala(kasa.DIZIN, hedef)
        except OSError:
            messagebox.showerror("DentLedger", T("İşlem yapılamadı."))
            return
        PROFIL["son_yedek"] = date.today().isoformat()
        kaydet("profil.json", dict(PROFIL))
        self.yedek_yaz()
        messagebox.showinfo("DentLedger", f"{T('Yedek alındı:')}\n{hedef}")

    def geri_yukle(self):
        if not messagebox.askokcancel(T("Geri yükle"), T("GERI_BILGI")):
            return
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
                ("ad", "Ad soyad"), ("lab", "Laboratuvar adı"), ("adres", "Adres"), ("para", "Para birimi"), ("dil", "Dil"))):
            ttk.Label(s, text=T(ad)).grid(row=n, column=0, sticky="w", padx=8, pady=6)
            if anahtar in ("para", "dil"):
                w = ttk.Combobox(s, width=32, state="readonly", font="TkTextFont",
                                 values=DILLER if anahtar == "dil" else ["EUR", "MKD", "ALL", "TRY"])
                w.set(PROFIL.get(anahtar, DILLER[0] if anahtar == "dil" else "EUR"))
            else:
                w = ttk.Entry(s, width=34, font="TkTextFont")
                w.insert(0, PROFIL.get(anahtar, ""))
            w.grid(row=n, column=1, sticky="ew", pady=6)
            kutular[anahtar] = w

        temalar = list(TEMALAR)
        ttk.Label(s, text=T("Tema")).grid(row=8, column=0, sticky="w", padx=8, pady=6)
        tema = ttk.Combobox(s, width=32, state="readonly", font="TkTextFont",
                            values=[T(a) for a in temalar])
        tema.current(temalar.index(PROFIL.get("tema", "Açık")))
        tema.grid(row=8, column=1, sticky="ew", pady=6)
        ttk.Label(s, text=T("KISAYOL"), font=("", 10), justify="left").grid(
            row=0, column=2, rowspan=9, sticky="nw", padx=30, pady=6)

        def yeniden_kur():
            for w in self.pencere.winfo_children():
                w.destroy()
            yeni = Program(self.pencere)
            yeni.sekmeler.select(yeni.sekmeler.tabs()[-1])

        for n, kod in enumerate(("MKD", "ALL", "TRY"), 5):
            ttk.Label(s, text=f"1 EUR = ? {kod}").grid(
                row=n, column=0, sticky="w", padx=8, pady=6)
            w = ttk.Entry(s, width=34, font="TkTextFont")
            w.insert(0, f"{kur(kod):g}")
            w.grid(row=n, column=1, sticky="ew", pady=6)
            kutular["kur_" + kod] = w

        def profili_kaydet():
            # Para birimi değişmeden önce her kayda kendi para birimi yazılır.
            for dosya, liste in (("isler.json", self.isler), ("harcamalar.json", self.giderler),
                                 ("tahsilat.json", self.tahsilatlar),
                                 ("odemeler.json", self.odemeler),
                                 ("sabit.json", self.sabitler)):
                kaydet(dosya, liste)
            kaydet("profil.json", {**PROFIL, **{a: w.get().strip() for a, w in kutular.items()},
                                   "tema": temalar[tema.current()]})
            self.pencere.after(10, yeniden_kur)

        ttk.Button(s, text=T("Kaydet"), command=profili_kaydet).grid(
            row=9, column=1, sticky="w", pady=8)

        self.profil_sayfa, self.profili_kaydet = s, profili_kaydet

        def soru():
            if kasa.soru_degistir(self.pencere, T):
                messagebox.showinfo("DentLedger", T("Güvenlik sorusu değiştirildi."))

        ttk.Button(s, text=T("Güvenlik sorusunu değiştir"), command=soru).grid(
            row=10, column=1, sticky="w")

        ttk.Label(s, text=T("Otomatik yedek klasörü")).grid(row=11, column=0, sticky="w", padx=8, pady=8)
        yol = ttk.Label(s, text=PROFIL.get("yedek") or T("Kapalı"), wraplength=500)
        yol.grid(row=11, column=1, sticky="w")

        def yedek_yeri(yer):
            PROFIL["yedek"] = yer
            kaydet("profil.json", dict(PROFIL))
            yol.config(text=yer or T("Kapalı"))

        def sec():
            if yer := filedialog.askdirectory():
                yedek_yeri(yer)

        dugmeler = ttk.Frame(s)
        dugmeler.grid(row=12, column=1, sticky="w")
        ttk.Button(dugmeler, text=T("Klasör seç"), command=sec).pack(side="left")
        ttk.Button(dugmeler, text=T("Otomatik yedeği kapat"),
                   command=lambda: yedek_yeri("")).pack(side="left", padx=6)

    def yenile(self):
        if sabit_uret(self.sabitler, self.giderler, date.today()):
            kaydet("harcamalar.json", self.giderler)
            kaydet("sabit.json", self.sabitler)
        self.stok_aktar()
        for bolum in self.bolumler:
            bolum.yenile()
        self.rapor()
        self.dokum()
        self.borc_yenile()
        self.odeme_yenile()
        self.doktor_yenile()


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
            PROFIL.clear()
            PROFIL.update(kasa.oku("profil.json") or {})
            goster(pencere)
            program = Program(pencere)
            if metin := program.gecikme_metni():
                messagebox.showwarning("DentLedger", metin)
            eski = lambda ad: not PROFIL.get(ad) or (
                date.today() - date.fromisoformat(PROFIL[ad])).days >= 14
            if program.isler and not PROFIL.get("yedek") and eski("son_yedek") and eski("yedek_uyari"):
                PROFIL["yedek_uyari"] = date.today().isoformat()
                kaydet("profil.json", dict(PROFIL))
                messagebox.showwarning("DentLedger", T("Uzun süredir yedek alınmadı. Yedekle düğmesini kullanın."))
            otomatik_kilit(pencere)
    except (OSError, ValueError):
        messagebox.showerror("DentLedger", T("İşlem yapılamadı."))
        acildi = False
    if not acildi:
        pencere.destroy()
    else:
        pencere.mainloop()
