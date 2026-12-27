"""Kutu Hesaplayici - olculeri gir, toleranslari hesapla, OpenSCAD kodu al."""
import json
import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

AYAR_DOSYASI = os.path.join(os.path.expanduser("~"), ".kutu_hesaplayici.json")
KART_BOSLUK = 0.5   # kart - duvar arasi, her kenar
KART_KALINLIK = 1.6
UST_BOSLUK = 1.0    # komponent - dudak alti
DUDAK_H, DUDAK_T, KAPAK_T = 3.0, 1.6, 2.0
KOSE_R, IC_R, PAH = 3.0, 1.5, 0.4
# M3 sabitleme: yan duvardan civata, dudaktaki sekmede somun yuvasi
M3_DELIK, SOMUN_AF, SOMUN_H = 3.4, 5.7, 2.6   # AF: anahtar agzi + pay
SEKME_EN, SEKME_T, SEKME_H, VIDA_Z = 10.0, 4.2, 9.0, 4.5
VIDA_PILOT = 2.6                  # M3 vida plastige dogrudan
DELIK_PAYI = 0.2    # delik olcusune eklenen toplam pay (her kenar 0.10)
YUZLER = ["On", "Arka", "Sol", "Sag", "Taban", "Kapak"]
TIPLER = ["Daire", "Dikdortgen", "USB-C"]


def hesapla(mod, x, y, z, duvar, taban, bosluk, vida=None, kart=None):
    """vida: (yon, kenar, tip, insert_cap, insert_boy)  kart: (x_ara, y_ara, h, delik, kule_d, x_kay, y_kay)"""
    """mod 'kutu': x,y,z dis olcu. mod 'kart': x,y kart, z en yuksek komponent."""
    if min(x, y, z, duvar, taban) <= 0 or bosluk < 0:
        raise ValueError("Olculer sifirdan buyuk, bosluk negatif olmamali.")
    if mod == "kart":
        en = x + 2 * (KART_BOSLUK + duvar)
        boy = y + 2 * (KART_BOSLUK + duvar)
        yuk = taban + KART_KALINLIK + z + UST_BOSLUK + (SEKME_H if vida else DUDAK_H) + (kart[2] if kart else 0)
    else:
        en, boy, yuk = x, y, z
    ic_en, ic_boy = en - 2 * duvar, boy - 2 * duvar
    if min(ic_en, ic_boy) < 2 * (DUDAK_T + bosluk) + 2:
        raise ValueError("Kutu bu duvar ve dudak icin cok dar.")
    if yuk < taban + DUDAK_H + 1:
        raise ValueError("Kutu yuksekligi cok az.")
    if vida:
        yon, kenar, tip, cap, boy_i = vida[:5]
        bas_tip, bas_d, bas_h = vida[5:]
        if bas_tip == "Silindirik" and not (3.4 < bas_d <= 8 and 0 < bas_h <= duvar - 0.8 + 1e-9):
            raise ValueError(f"Bas yuvasi: cap 3.4-8, derinlik en cok {duvar - 0.8:.1f} "
                             "(daha derin icin duvari kalinlastir).")
        if bas_tip == "Havsa" and duvar < 1.8:
            raise ValueError("Havsa icin duvar en az 1.8 mm olmali.")
        if tip == "Insert" and not (3.4 < cap <= 6 and 2 <= boy_i <= 8):
            raise ValueError("Insert deligi 3.4-6, insert boyu 2-8 mm olmali.")
        sekme_t = boy_i + 1.6 if tip == "Insert" else SEKME_T
        if 2 * (sekme_t + bosluk) >= (ic_en if yon == "Sol-Sag" else ic_boy):
            raise ValueError("Karsilikli sekmeler sigmiyor.")
        uzun = boy if yon == "Sol-Sag" else en
        alt = duvar + bosluk + IC_R + SEKME_EN / 2
        ust = uzun / 2 - SEKME_EN / 2
        if not alt <= kenar <= ust:
            raise ValueError(f"M3 kenar mesafesi {alt:.1f} - {ust:.1f} olmali." if alt <= ust
                             else "Bu kenar 4 vida icin cok kisa, diger yonu sec.")
        if yuk < taban + SEKME_H + 1:
            raise ValueError(f"M3 sabitleme icin yukseklik en az {taban + SEKME_H + 1:.1f} olmali.")
    if kart:
        ax, ay, h, delik, kule_d, kx, ky = kart
        if min(ax, ay, h, delik) <= 0 or kule_d < delik + 2:
            raise ValueError("Kule olculeri hatali (kule capi >= delik + 2).")
        if (abs(kx) + ax / 2 + kule_d / 2 > ic_en / 2 + duvar / 2 or
                abs(ky) + ay / 2 + kule_d / 2 > ic_boy / 2 + duvar / 2):
            raise ValueError("Kart vida kuleleri kutu icine sigmiyor.")
        if taban + h + KART_KALINLIK > yuk - DUDAK_H:
            raise ValueError("Kule cok yuksek, kart dudaga carpiyor.")
        if delik >= 3.5 and h + taban - 0.8 < 4.5:
            raise ValueError("Insert icin kule yuksekligini artir.")
    return dict(kart=kart, sekme_t=(vida[4] + 1.6 if vida and vida[2] == "Insert" else SEKME_T),
                vida=vida, en=en, boy=boy, yuk=yuk, ic_en=ic_en, ic_boy=ic_boy,
                duvar=duvar, taban=taban, bosluk=bosluk,
                dudak_en=ic_en - 2 * bosluk, dudak_boy=ic_boy - 2 * bosluk,
                kart_en=ic_en - 2 * KART_BOSLUK,
                kart_boy=ic_boy - 2 * KART_BOSLUK)


def rapor(o):
    return "\n".join([
        f"Kutu dis        : {o['en']:.2f} x {o['boy']:.2f} x {o['yuk']:.2f}",
        f"Kutu ic         : {o['ic_en']:.2f} x {o['ic_boy']:.2f} x {o['yuk'] - o['taban']:.2f}",
        f"Kapak plakasi   : {o['en']:.2f} x {o['boy']:.2f} x {KAPAK_T:.2f}",
        f"Kapak dudagi    : {o['dudak_en']:.2f} x {o['dudak_boy']:.2f} x {DUDAK_H:.2f}",
        f"Toplam (kapali) : {o['yuk'] + KAPAK_T:.2f}",
    ] + vida_rapor(o) + pcb_rapor(o))


def vida_rapor(o):
    if not o["vida"]:
        return []
    tip, boy_i = o["vida"][2], o["vida"][4]
    gerek = o["duvar"] + o["bosluk"] + boy_i - 0.5 if tip == "Insert" else o["duvar"] + 3.9
    if o["vida"][5] == "Silindirik":
        gerek -= o["vida"][7]
    civata = next((n for n in (6, 8, 10, 12, 16) if n >= gerek), 20)
    return [f"M3 vida merkezi : tabandan {o['yuk'] - VIDA_Z:.2f}",
            f"Sekme alti       : tabandan {o['yuk'] - SEKME_H:.2f}",
            f"Civata           : 4 x M3x{civata}" + ("" if tip == "Vida" else f" + 4 {tip.lower()}")]


def pcb_rapor(o):
    en, boy = o["kart_en"], o["kart_boy"]
    alt = o["taban"] + (o["kart"][2] if o["kart"] else 0)
    ust = alt + KART_KALINLIK
    satir = ["", "--- ONERILEN PCB ---",
             f"PCB olcusu       : {en:.1f} x {boy:.1f} x {KART_KALINLIK}",
             f"Kenar boslugu    : {KART_BOSLUK} (her kenar)",
             "Kose yaricapi    : 1.0",
             f"Kart alt yuzu    : tabandan {alt:.1f}",
             f"Maks. komponent  : {max(o['yuk'] - DUDAK_H - UST_BOSLUK - ust, 0):.1f}"]
    if o["vida"]:
        yon = o["vida"][0]
        giris = max(o["sekme_t"] + o["bosluk"] - KART_BOSLUK, 0)
        sinir = o["yuk"] - SEKME_H - UST_BOSLUK - ust
        satir.append(f"Sekme bolgesi    : {yon}, kenardan {giris:.1f} iceri")
        satir.append(f"  orada komponent: {sinir:.1f}" if sinir >= 0 else
                     "  orada kartta centik ac veya kutuyu yukselt")
    if o["kart"]:
        ax, ay, _, delik, _, kx, ky = o["kart"]
        x1, y1 = en/2 + kx - ax/2, boy/2 + ky - ay/2
        pcb_delik = {1.7: 2.2, 2.1: 2.7}.get(delik, 3.2)
        satir += ["", f"PCB delikleri (cap {pcb_delik}), merkez:",
                  "(kartin sol ve alt kenarindan)"]
        for ad, x, y in (("1)", x1, y1), ("2)", x1 + ax, y1),
                         ("3)", x1, y1 + ay), ("4)", x1 + ax, y1 + ay)):
            satir.append(f"  {ad} soldan {x:5.1f}  alttan {y:5.1f}")
        satir.append(f"Delik araligi    : {ax:g} x {ay:g}")
    else:
        satir += ["", "PCB delikleri icin kart vida", "kulelerini isaretle."]
    return satir


def delik_kontrol(o, d):
    yuz, tip, u, v, w, h = d
    if tip == "Daire":
        h = w
    if w <= 0 or h <= 0:
        raise ValueError("Delik olcusu sifirdan buyuk olmali.")
    if tip == "USB-C" and w < h:
        raise ValueError("USB-C genisligi yukseklikten kucuk olamaz.")
    g, y = w + DELIK_PAYI, h + DELIK_PAYI
    if yuz in ("Taban", "Kapak"):
        pay = o["duvar"] + (o["bosluk"] + DUDAK_T if yuz == "Kapak" else 0)
        u0, u1, v0, v1 = pay, o["en"] - pay, pay, o["boy"] - pay
    else:
        uzun = o["en"] if yuz in ("On", "Arka") else o["boy"]
        u0, u1 = o["duvar"], uzun - o["duvar"]
        v0, v1 = o["taban"], o["yuk"] - DUDAK_H
    if u - g/2 < u0 or u + g/2 > u1 or v - y/2 < v0 or v + y/2 > v1:
        raise ValueError(f"{yuz} deligi sigmiyor. Merkez araligi:\n"
                         f"Soldan {u0 + g/2:.1f} - {u1 - g/2:.1f}, Alttan {v0 + y/2:.1f} - {v1 - y/2:.1f}")


def vida_scad(o):
    """(moduller, kutu kesimleri, kapak ekleri, kapak kesimleri)"""
    if not o["vida"]:
        return "", "", "", ""
    yon, k = o["vida"][:2]
    if yon == "Sol-Sag":
        yerler = [f"translate([{x}, {y}, 0]){ayna}" for x, ayna in
                  (("0", ""), ("en", " mirror([1, 0, 0])")) for y in (f"{k}", f"boy - {k}")]
    else:
        yerler = [f"translate([{x}, {y}, 0]) rotate([0, 0, {a}])" for y, a in
                  (("0", 90), ("boy", -90)) for x in (f"{k}", f"en - {k}")]
    tip, cap, boy_i = o["vida"][2:5]
    bas_tip, bas_d, bas_h = o["vida"][5:]
    t = o["sekme_t"]
    if tip == "Insert":   # insert dudagin dis yuzunden gomulur
        yuva = f"""    translate([duvar + bosluk - 0.01, 0, kapak_t + {VIDA_Z}]) rotate([0, 90, 0])
        cylinder(d = {cap}, h = {boy_i + 0.5});"""
    elif tip == "Vida":   # civata dogrudan sekmeye dis acar
        yuva = ""
    else:                 # somun sekmenin ic yuzunden takilir
        yuva = f"""    translate([duvar + bosluk + {t - SOMUN_H:.2f}, 0, kapak_t + {VIDA_Z}])
        rotate([90, 0, 90]) linear_extrude({SOMUN_H} + 1)
            rotate(90) circle(d = {SOMUN_AF} / cos(30), $fn = 6);"""
    bas = ""
    if bas_tip == "Silindirik":
        bas = f"""
    translate([-0.01, 0, yuk - {VIDA_Z}]) rotate([0, 90, 0])
        cylinder(d = {bas_d}, h = {bas_h + 0.01:.2f});"""
    elif bas_tip == "Havsa":   # DIN 7991 M3, 90 derece
        bas = f"""
    translate([-0.01, 0, yuk - {VIDA_Z}]) rotate([0, 90, 0])
        cylinder(d1 = 6.32, d2 = {M3_DELIK}, h = 1.46);"""
    mod = f"""
module duvar_deligi() {{
    translate([-1, 0, yuk - {VIDA_Z}]) rotate([0, 90, 0])
        cylinder(d = {M3_DELIK}, h = duvar + 2);{bas}
}}
module sekme() {{
    translate([duvar + bosluk, -{SEKME_EN / 2}, kapak_t - 0.01])
        cube([{t}, {SEKME_EN}, {SEKME_H}]);
}}
module sekme_kesim() {{
    translate([duvar + bosluk - 1, 0, kapak_t + {VIDA_Z}]) rotate([0, 90, 0])
        cylinder(d = {VIDA_PILOT if tip == "Vida" else M3_DELIK}, h = {t} + 2);
{yuva}
}}
"""
    koy = lambda m: "".join(f"    {t} {m}();\n" for t in yerler)
    return mod, koy("duvar_deligi"), koy("sekme"), koy("sekme_kesim")


def kule_scad(o):
    if not o["kart"]:
        return ""
    ax, ay, h, delik, kule_d, kx, ky = o["kart"]
    derin = h + o["taban"] - 0.8
    return f"""// kart vida kuleleri
for (sx = [-1, 1], sy = [-1, 1])
    translate([en/2 + {kx} + sx*{ax / 2}, boy/2 + {ky} + sy*{ay / 2}, taban - 0.01])
        difference() {{
            cylinder(d = {kule_d}, h = {h});
            translate([0, 0, {h - derin:.2f}]) cylinder(d = {delik}, h = {derin + 0.1:.2f});
        }}
"""


def delik_scad(d):
    yuz, tip, u, v, w, h = d
    w, h = w + DELIK_PAYI, h + DELIK_PAYI
    sekil = {"Daire": f"circle(d = {w:.2f});",
             "Dikdortgen": f"square([{w:.2f}, {h:.2f}], center = true);",
             "USB-C": f"hull() for (s = [-1, 1]) translate([s*{(w-h)/2:.3f}, 0]) circle(d = {h:.2f});"}[tip]
    yer = {"On":    f"translate([{u}, duvar + 1, {v}]) rotate([90, 0, 0]) linear_extrude(duvar + 2)",
           "Arka":  f"translate([{u}, boy + 1, {v}]) rotate([90, 0, 0]) linear_extrude(duvar + 2)",
           "Sol":   f"translate([-1, {u}, {v}]) rotate([90, 0, 90]) linear_extrude(duvar + 2)",
           "Sag":   f"translate([en - duvar - 1, {u}, {v}]) rotate([90, 0, 90]) linear_extrude(duvar + 2)",
           "Taban": f"translate([{u}, {v}, -1]) linear_extrude(taban + 2)",
           "Kapak": f"translate([{u}, boy - {v}, -1]) linear_extrude(kapak_t + 2)"}[yuz]
    return f"    {yer} {sekil}\n"


def scad(o, delikler=()):
    for d in delikler:
        delik_kontrol(o, d)
    kutu_d = "".join(delik_scad(d) for d in delikler if d[0] != "Kapak")
    kapak_d = "".join(delik_scad(d) for d in delikler if d[0] == "Kapak")
    bas = "".join(f"{k} = {o[k]:.3f};\n" for k in
                  ("en", "boy", "yuk", "duvar", "taban", "bosluk",
                   "dudak_en", "dudak_boy"))
    sabit = (f"dudak_h = {DUDAK_H};\ndudak_t = {DUDAK_T};\nkapak_t = {KAPAK_T};\n"
             f"kose_r = {KOSE_R};\nic_r = {IC_R};\npah = {PAH};\n$fn = 64;\n")
    vm, vkutu, vek, vkes = vida_scad(o)
    return "// Kutu - PLA, 0.4 mm nozul\n" + bas + sabit + """
module kare2d(x, y, r) {
    translate([r, r]) offset(r = r) square([x - 2*r, y - 2*r]);
}
module govde(h) {
    hull() {
        translate([pah, pah, 0]) linear_extrude(0.01)
            kare2d(en - 2*pah, boy - 2*pah, kose_r - pah);
        translate([0, 0, pah]) linear_extrude(h - pah) kare2d(en, boy, kose_r);
    }
}
""" + vm + """
// kutu
difference() {
    govde(yuk);
    translate([duvar, duvar, taban]) linear_extrude(yuk)
        kare2d(en - 2*duvar, boy - 2*duvar, ic_r);
""" + kutu_d + vkutu + """}
""" + kule_scad(o) + """
// kapak
translate([en + 8, 0, 0]) difference() {
  union() {
    govde(kapak_t);
    translate([duvar + bosluk, duvar + bosluk, kapak_t - 0.01])
        linear_extrude(dudak_h) difference() {
            kare2d(dudak_en, dudak_boy, ic_r - bosluk);
            translate([dudak_t, dudak_t])
                kare2d(dudak_en - 2*dudak_t, dudak_boy - 2*dudak_t, 0.5);
        }
""" + vek + """  }
""" + vkes + kapak_d + """}
"""


def main():
    BG, PANEL, FG, AMBER, CYAN = "#0d1117", "#161b22", "#c9d1d9", "#ffb000", "#00d8ff"
    root = tk.Tk()
    root.title("Kutu Hesaplayici")
    root.configure(bg=BG, padx=16, pady=16)
    root.resizable(False, False)
    st = ttk.Style(root)
    st.theme_use("clam")
    st.configure("TRadiobutton", background=BG, foreground=FG)
    st.map("TRadiobutton", background=[("active", PANEL)])

    tk.Label(root, text="KUTU HESAPLAYICI", bg=BG, fg=AMBER,
             font=("Consolas", 14, "bold")).grid(row=0, column=0, columnspan=2, pady=(0, 10))
    mod = tk.StringVar(value="kutu")
    alanlar = [("X (mm)", "40"), ("Y (mm)", "60"), ("Z: kutu yuksekligi", "20"),
               ("Duvar (mm)", "2"), ("Taban (mm)", "1.6"), ("Kapak boslugu / kenar", "0.10")]
    girisler = []
    for i, (ad, deger) in enumerate(alanlar, start=2):
        tk.Label(root, text=ad, bg=BG, fg=FG).grid(row=i, column=0, sticky="w", pady=2)
        e = tk.Entry(root, bg=PANEL, fg=CYAN, insertbackground=CYAN, relief="flat",
                     font=("Consolas", 11), width=10)
        e.insert(0, deger)
        e.grid(row=i, column=1, sticky="ew", pady=2)
        girisler.append(e)

    cikti = tk.Label(root, bg=PANEL, fg=CYAN, font=("Consolas", 10),
                     justify="left", anchor="w", padx=10, pady=10, width=46)
    cikti.grid(row=8, column=0, columnspan=2, pady=10)

    def sayi(e):
        return float(e.get().strip().replace(",", "."))

    def oku():
        degerler = [float(e.get().strip().replace(",", ".")) for e in girisler]
        vida = None
        if vida_var.get():
            vida = (vida_yon.get(), sayi(vida_kenar), vida_tip.get(), sayi(ins_cap), sayi(ins_boy),
                    bas_tip.get(), sayi(bas_cap), sayi(bas_der))
        kart = tuple(sayi(e) for e in k_giris) if kart_var.get() else None
        return hesapla(mod.get(), *degerler, vida=vida, kart=kart)

    delikler = []
    pnl = tk.Frame(root, bg=BG, padx=16)
    pnl.grid(row=1, column=2, rowspan=9, sticky="n")
    tk.Label(pnl, text="DELIKLER", bg=BG, fg=AMBER,
             font=("Consolas", 12, "bold")).grid(row=0, column=0, columnspan=2)
    yuz, tip = tk.StringVar(value="On"), tk.StringVar(value="Daire")
    for i, (ad, var, sec) in enumerate([("Yuz", yuz, YUZLER), ("Tip", tip, TIPLER)], 1):
        tk.Label(pnl, text=ad, bg=BG, fg=FG).grid(row=i, column=0, sticky="w")
        ttk.Combobox(pnl, textvariable=var, values=sec, state="readonly",
                     width=12).grid(row=i, column=1, pady=2)
    d_giris = []
    for i, (ad, deger) in enumerate([("Soldan (merkez)", "20"), ("Alttan (merkez)", "8"),
                                     ("Genislik / cap", "6"), ("Yukseklik", "6")], 3):
        tk.Label(pnl, text=ad, bg=BG, fg=FG).grid(row=i, column=0, sticky="w")
        e = tk.Entry(pnl, bg=PANEL, fg=CYAN, insertbackground=CYAN, relief="flat", width=14)
        e.insert(0, deger)
        e.grid(row=i, column=1, pady=2)
        d_giris.append(e)

    vida_var = tk.BooleanVar(value=False)
    vida_yon = tk.StringVar(value="Sol-Sag")
    tk.Checkbutton(pnl, text="4 x M3 kapak sabitleme", variable=vida_var,
                   command=lambda: guncelle(), bg=BG, fg=AMBER, selectcolor=PANEL,
                   activebackground=BG).grid(row=10, column=0, columnspan=2, sticky="w", pady=(10, 2))
    tk.Label(pnl, text="Vida yuzleri", bg=BG, fg=FG).grid(row=11, column=0, sticky="w")
    ttk.Combobox(pnl, textvariable=vida_yon, values=["Sol-Sag", "On-Arka"],
                 state="readonly", width=12).grid(row=11, column=1)
    tk.Label(pnl, text="Kenardan mesafe", bg=BG, fg=FG).grid(row=12, column=0, sticky="w")
    vida_kenar = tk.Entry(pnl, bg=PANEL, fg=CYAN, insertbackground=CYAN, relief="flat", width=14)
    vida_kenar.insert(0, "12")
    vida_kenar.grid(row=12, column=1, pady=2)
    vida_kenar.bind("<KeyRelease>", lambda _: guncelle())
    vida_yon.trace_add("write", lambda *_: guncelle())

    def alan(ebeveyn, satir, ad, deger):
        tk.Label(ebeveyn, text=ad, bg=BG, fg=FG).grid(row=satir, column=0, sticky="w")
        e = tk.Entry(ebeveyn, bg=PANEL, fg=CYAN, insertbackground=CYAN, relief="flat", width=14)
        e.insert(0, deger)
        e.grid(row=satir, column=1, pady=2)
        e.bind("<KeyRelease>", lambda _: guncelle())
        return e

    vida_tip = tk.StringVar(value="Insert")
    tk.Label(pnl, text="Baglanti tipi", bg=BG, fg=FG).grid(row=13, column=0, sticky="w")
    ttk.Combobox(pnl, textvariable=vida_tip, values=["Insert", "Somun", "Vida"],
                 state="readonly", width=12).grid(row=13, column=1)
    ins_cap = alan(pnl, 14, "Insert delik capi", "4.0")
    ins_boy = alan(pnl, 15, "Insert boyu", "4")
    vida_tip.trace_add("write", lambda *_: guncelle())
    bas_tip = tk.StringVar(value="Silindirik")
    tk.Label(pnl, text="Vida basi yuvasi", bg=BG, fg=FG).grid(row=16, column=0, sticky="w")
    ttk.Combobox(pnl, textvariable=bas_tip, values=["Yok", "Silindirik", "Havsa"],
                 state="readonly", width=12).grid(row=16, column=1)
    bas_cap = alan(pnl, 17, "Bas yuvasi capi", "6.2")
    bas_der = alan(pnl, 18, "Bas yuvasi derinligi", "1.2")
    bas_tip.trace_add("write", lambda *_: guncelle())

    kpnl = tk.Frame(root, bg=BG)
    kpnl.grid(row=1, column=3, rowspan=9, sticky="n")
    kart_var = tk.BooleanVar(value=False)
    tk.Checkbutton(kpnl, text="KART VIDA KULELERI", variable=kart_var,
                   command=lambda: guncelle(), bg=BG, fg=AMBER, selectcolor=PANEL,
                   activebackground=BG).grid(row=0, column=0, columnspan=2)
    kule_tip = tk.StringVar(value="M3")
    tk.Label(kpnl, text="Vida", bg=BG, fg=FG).grid(row=1, column=0, sticky="w")
    hazir = {"M2": ("1.7", "5"), "M2.5": ("2.1", "6"), "M3": ("2.6", "7"), "M3 insert": ("4.0", "8")}
    ttk.Combobox(kpnl, textvariable=kule_tip, values=list(hazir), state="readonly",
                 width=12).grid(row=1, column=1)
    k_giris = [alan(kpnl, i, ad, deger) for i, (ad, deger) in enumerate(
        [("Delik X araligi", "28"), ("Delik Y araligi", "44"), ("Kule yuksekligi", "5"),
         ("Delik capi", "2.6"), ("Kule capi", "7"), ("X kaydirma", "0"), ("Y kaydirma", "0")], 2)]

    tuval = tk.Canvas(kpnl, width=250, height=300, bg=PANEL, highlightthickness=0)
    tuval.grid(row=9, column=0, columnspan=2, pady=8)

    def ciz():
        tuval.delete("all")
        try:
            x, y, duvar = (sayi(girisler[i]) for i in (0, 1, 3))
            ax, ay, _, delik, kule_d, kx, ky = (sayi(e) for e in k_giris)
            ek = 2 * (KART_BOSLUK + duvar) if mod.get() == "kart" else 0
            en, boy = x + ek, y + ek
            olcek = min(150 / en, 200 / boy)
        except (ValueError, ZeroDivisionError):
            return
        if olcek <= 0:
            return
        mx, my = 115, 145

        def nokta(u, v):   # kutu merkezine gore mm -> ekran
            return mx + u * olcek, my - v * olcek

        def kutu(w, h, renk):
            tuval.create_rectangle(*nokta(-w/2, -h/2), *nokta(w/2, h/2), outline=renk)

        def ok(a, b, renk, metin, yer):
            tuval.create_line(*a, *b, fill=renk, arrow="both")
            tuval.create_text(*yer, text=metin, fill=renk, font=("Consolas", 9))

        kutu(en, boy, FG)
        kutu(en - 2*duvar, boy - 2*duvar, "#555f6b")
        for sx in (-1, 1):
            for sy in (-1, 1):
                u, v = kx + sx*ax/2, ky + sy*ay/2
                for d, renk in ((kule_d, AMBER), (delik, CYAN)):
                    tuval.create_oval(*nokta(u - d/2, v - d/2), *nokta(u + d/2, v + d/2),
                                      outline=renk)
                no = 1 + (sx > 0) + 2 * (sy > 0)   # 1 sol alt, 2 sag alt, 3 sol ust, 4 sag ust
                px, py = nokta(u, v)
                tuval.create_text(px - sx * 17, py + sy * 6, text=str(no), fill="#ffffff",
                                  font=("Consolas", 11, "bold"))
        ust = nokta(0, ky + ay/2)[1]
        ok((nokta(kx - ax/2, 0)[0], ust), (nokta(kx + ax/2, 0)[0], ust), CYAN,
           f"X aralik {ax:g}", (nokta(kx, 0)[0], ust - 19))
        sag = nokta(kx + ax/2, 0)[0]
        ok((sag, nokta(0, ky - ay/2)[1]), (sag, nokta(0, ky + ay/2)[1]), AMBER,
           f"Y aralik {ay:g}", (sag - 36, nokta(0, ky)[1] + 28))
        # merkez ve kaydirma yonleri
        cx, cy = nokta(kx, ky)
        tuval.create_line(cx, cy, cx + 28, cy, fill=FG, arrow="last")
        tuval.create_line(cx, cy, cx, cy - 28, fill=FG, arrow="last")
        tuval.create_text(cx + 36, cy, text="+X", fill=FG)
        tuval.create_text(cx, cy - 36, text="+Y", fill=FG)
        tuval.create_text(mx, 15, text="USTTEN GORUNUS - ARKA", fill=FG, font=("Consolas", 9))
        tuval.create_text(mx, 270, text="ON", fill=FG, font=("Consolas", 9))
        tuval.create_text(mx, 288, text=f"kaydirma X {kx:g}  Y {ky:g}", fill=FG,
                          font=("Consolas", 9))

    def kule_secildi(*_):
        for e, deger in zip(k_giris[3:5], hazir[kule_tip.get()]):
            e.delete(0, "end")
            e.insert(0, deger)
        guncelle()
    kule_tip.trace_add("write", kule_secildi)

    def tip_secildi(*_):
        if tip.get() == "USB-C":
            for e, deger in zip(d_giris[2:], ("9.4", "3.6")):
                e.delete(0, "end")
                e.insert(0, deger)
    tip.trace_add("write", tip_secildi)

    def ekle():
        try:
            o = oku()
        except ValueError:
            guncelle()
            return
        try:
            d = (yuz.get(), tip.get(),
                 *[float(e.get().strip().replace(",", ".")) for e in d_giris])
        except ValueError:
            messagebox.showerror("Hata", "Delik icin gecerli sayi girin.")
            return
        try:
            delik_kontrol(o, d)
        except ValueError as hata:
            messagebox.showerror("Hata", str(hata))
            return
        listele(d)

    def listele(d):
        delikler.append(d)
        olcu = f"{d[4]}" if d[1] == "Daire" else f"{d[4]}x{d[5]}"
        liste.insert("end", f"{d[0]} {d[1]} {olcu} @ ({d[2]}, {d[3]})")

    def sil():
        for i in reversed(liste.curselection()):
            liste.delete(i)
            del delikler[i]

    def dugme(metin, komut, satir):
        tk.Button(pnl, text=metin, command=komut, bg=PANEL, fg=AMBER,
                  relief="flat").grid(row=satir, column=0, columnspan=2, sticky="ew", pady=2)

    dugme("DELIK EKLE", ekle, 7)
    liste = tk.Listbox(pnl, bg=PANEL, fg=CYAN, width=34, height=7, relief="flat")
    liste.grid(row=8, column=0, columnspan=2, pady=4)
    dugme("SECILENI SIL", sil, 9)

    def guncelle(*_):
        ciz()
        try:
            cikti.config(text=rapor(oku()), fg=CYAN)
        except ValueError as hata:
            msg = "Gecerli sayi girin." if "float" in str(hata) else str(hata)
            cikti.config(text=msg, fg="#ff5555")

    def kaydet():
        try:
            kod = scad(oku(), delikler)
        except ValueError as hata:
            messagebox.showerror("Hata", str(hata))
            return
        yol = filedialog.asksaveasfilename(defaultextension=".scad", initialfile="kutu.scad",
                                           filetypes=[("OpenSCAD", "*.scad")])
        if yol:
            try:
                with open(yol, "w", encoding="utf-8") as f:
                    f.write(kod)
            except OSError as hata:
                messagebox.showerror("Hata", str(hata))

    tk.Button(root, text="SCAD KAYDET", command=kaydet, bg=AMBER, fg=BG, relief="flat",
              font=("Consolas", 11, "bold")).grid(row=9, column=0, columnspan=2, sticky="ew")
    for e in girisler:
        e.bind("<KeyRelease>", guncelle)
    mod.trace_add("write", guncelle)
    guncelle()
    # son degerleri sakla / geri yukle
    secimler = [yuz, tip, vida_yon, vida_tip, bas_tip, kule_tip, vida_var, kart_var]
    kutular = girisler + d_giris + [vida_kenar, ins_cap, ins_boy, bas_cap, bas_der] + k_giris

    def yukle():
        try:
            with open(AYAR_DOSYASI, encoding="utf-8") as f:
                a = json.load(f)
            # once secimler: hazir olculeri doldururlar, sonra kayitli degerler yazilir
            for var, deger in zip(secimler, a["secimler"]):
                var.set(deger)
            for e, deger in zip(kutular, a["kutular"]):
                e.delete(0, "end")
                e.insert(0, deger)
            for d in a["delikler"]:
                listele(tuple(d))
        except (OSError, ValueError, KeyError, TypeError, IndexError, tk.TclError):
            pass   # ilk acilis veya bozuk dosya: varsayilanlar kalir
        guncelle()

    def kapat():
        try:
            with open(AYAR_DOSYASI, "w", encoding="utf-8") as f:
                json.dump({"secimler": [v.get() for v in secimler],
                           "kutular": [e.get() for e in kutular],
                           "delikler": delikler}, f)
        except OSError:
            pass
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", kapat)
    yukle()
    root.mainloop()


if __name__ == "__main__":
    main()
