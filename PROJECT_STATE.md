# Proje durumu

Faz 0–3 başladı. Cloud donanımı ve GitHub erişimi incelendi, araç araştırması
kaydedildi ve ilk özgün 3D hareket deneyi üretildi. Görsel tarz ve içerik
nişi açık. ElevenLabs nihai seslendirme için birincil sağlayıcı.

| Deney | Sonuç |
| --- | --- |
| Sinyal, Blender 4.3.2 EEVEE | Cloud'da 241,3 saniyede 72 kare, 480×270, 24 fps. Blender sürecinin çalışma sırasında okunan bellek tepe değeri yaklaşık 1,92 GiB. PNG dizisi, sahne ve WAV toplam yaklaşık 19 MiB. |
| Sinyal, Cycles CPU | 38. kare 12 örnekle 2,74 saniye. Bulut Blender derlemesinde OpenImageDenoise olmadığı için ilk deneme hata verdi. Denoise kapalı karede belirgin örnekleme gürültüsü var. |
| Sinyal, dikey kadraj | 38. kare için 270×480 bağımsız kamera testi oluşturuldu. |
| Blender → Godot | 300 KiB GLB. Godot 4.7.2 headless aktarımında 109 düğüm, 101 mesh, bir kamera ve 15 animasyon kaydı bulundu. |
| HyperFrames 0.10.50 | Resmî WARM GRAIN başlangıç örneğinin ilk 2 saniyesi 48 kare olarak 10,5 saniyede çıktı. Hazır örnek eksik görsel medya uyarısı verdi. |
| Instagram referansları | Hesap metadatası doğrulandı. Kliplerin hareket ve ses çözümlemesi oynatılabilir örnek bekliyor. |

## Windows ölçümleri (19 Aralık 2026)

Windows 11 Pro (26300), Ryzen 5 5600X, RTX 3070 (8192 MiB, sürücü
617.42), 15,91 GiB fiziksel RAM doğrulandı. C: 240,7 GiB ve D: 168,1 GiB
boş alan vardı. Yerel Blender 4.3.2 taşınabilir paketi resmi SHA-256 ile doğrulandı.

| Sinyal, EEVEE 480×270, 8 örnek, 24 fps | Süre | Blender RAM tepe | Kart VRAM tepe | Kare | Çıkış |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| İlk çalıştırma (`windows-20261219-131700718`) | 42,47 sn | 656 MiB | 1737 MiB | 72 | null |
| Tekrar (`windows-20261219-131939861`) | 8,32 sn | 414 MiB | 1769 MiB | 72 | 0 |

Her iki çıktıda 1–72 numaralı PNG'ler mevcut, hata günlüğü boş. İlk denemede
PowerShell çıkış kodunu okuyamadı; süreç tanıtıcısını tutan düzeltmeyle tekrar
başarılı oldu. İlk ve tekrar süreleri farklı ısınma/önbellek koşulları içerebilir.
VRAM kart toplamının 500 ms aralıkla örneklenen tepesidir. RAM, Blender sürecinin
tepe çalışma kümesidir. Ham kayıtlar `renders/windows-*/benchmark.json` altında.

### 1080p deneyi

`-Render -Width 1920 -Height 1080` ile aynı sahne ve 8 EEVEE örneği kullanıldı.
Sürücü 621.47, ölçülen fiziksel diskler 256 GB NVMe SSD ve 1 TB SATA HDD.
`windows-20261219-135526507` kaydında 57,24 sn, 675 MiB Blender RAM tepe,
1497 MiB kart VRAM tepe, 72/72 kare ve çıkış kodu 0. PNG dizisi 243.254.140
bayt (232 MiB). 1080p çözünürlüğün bu sahneyle uygulanabilirliği doğrulandı.
Örnek sayısı düşük olduğundan zeminde ve ceket dokusunda gürültü görünür;
yayın kalitesi için örnek sayısı ve gölge ayarları ayrıca değerlendirilecek.

Three.js ve Godot video karşılaştırması, 2D karşılaştırma, lisanslı ağır model
pilotu ve pazar örneklemi açık.
