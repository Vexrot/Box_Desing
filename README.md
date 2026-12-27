# Kutu Hesaplayıcı

Elektronik projeler için 3D baskı kutu tasarlayan küçük bir masaüstü aracı. Ölçüleri girersin, toleransları hesaplar ve kutu ile kapağın OpenSCAD kodunu üretir.

![Ekran görüntüsü](ekran.png)

## Özellikler

- Geçme dudaklı kutu ve kapak
- Yan yüzlere, tabana ve kapağa daire, dikdörtgen veya USB-C deliği
- 4 noktadan M3 kapak sabitleme: insert, somun veya doğrudan vida
- Vida başı yuvası: silindirik veya havşa
- PCB vida kuleleri (M2, M2.5, M3, M3 insert)
- Önerilen PCB ölçüsü ve numaralı delik konumları
- Son girilen değerleri hatırlama

## Gereksinimler

- Python 3 (tkinter ile). Ek paket gerekmez.
- [OpenSCAD](https://openscad.org) (üretilen dosyayı STL'ye çevirmek için)

Linux'ta tkinter eksikse: `sudo apt install python3-tk`

## Çalıştırma

- **Windows:** `kutu_hesaplayici.pyw` dosyasına çift tıkla.
- **Linux / macOS:** `python3 kutu_hesaplayici.pyw`

## Kullanım

1. **Kutu ölçüleri:** X, Y ve Z kutunun dış ölçüleridir (mm). Z kapak plakasını içermez. Duvar, taban ve kapak boşluğunu gerekirse değiştir.
2. **Delikler:** Yüzü ve tipi seç, merkezin soldan ve alttan mesafesini ve boyutu gir, **DELIK EKLE**'ye bas. Araç boyuta toplam 0.2 mm pay ekler, bu yüzden konnektörün kendi ölçüsünü gir. Daire için yalnızca çap kullanılır.
3. **Kapak sabitleme:** Kutucuğu işaretle, vida yüzlerini, kenar mesafesini, bağlantı tipini ve vida başı yuvasını seç.
4. **Kart vida kuleleri:** Kutucuğu işaretle, PCB delik aralıklarını ve kule yüksekliğini gir.
5. **SCAD KAYDET** ile dosyayı kaydet.
6. OpenSCAD'de aç, **F6** ile render al, **F7** ile STL olarak dışa aktar.

Taban ve kapak deliklerinde "alttan" mesafe, üstten görünüşte ön kenardan ölçülür.

## Baskı ayarları

Toleranslar Bambu Lab P1S, 0.4 mm nozul ve PLA düşünülerek seçildi.

| Ayar | Değer |
|---|---|
| Katman | 0.20 mm |
| Duvar sayısı | 3 |
| Dolgu | %15–25 |
| Destek | Kapalı olarak başla, dilimleyici önizlemesini kontrol et |
| Kapak boşluğu | 0.10 mm (sıkı gelirse 0.15) |

Yazıcı ve filament farkları sonucu değiştirir. Büyük bir baskıdan önce küçük bir deneme yap.

## Notlar

- Insert, dudağın dış yüzünden gömülür. Somun, iç yüzdeki yuvaya takılır.
- Kapak sekmeleri kartın üstüne doğru iner. Önerilen PCB bölümündeki "Sekme bölgesi" sınırına uy.
- Araç, deliklerin birbiriyle, sekmelerle veya kulelerle çakışmasını kontrol etmez. Render'da gözle kontrol et.
- Ayarlar kullanıcı klasöründeki `.kutu_hesaplayici.json` dosyasında saklanır. Sıfırlamak için programı kapatıp bu dosyayı sil.
