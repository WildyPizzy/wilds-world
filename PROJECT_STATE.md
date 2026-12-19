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

### Godot ve Three.js karşılaştırması

Blender sahnesi GLB olarak dışa aktarıldı; 12 dönüşüm animasyonu, kamera ve
sinyal parlaklığı, 72 karelik ortak zaman çizelgesiyle taşındı. Kamera lensi ve
sinyal enerjisi JSON ile ayrıca örneklendi. Alan ışıkları diğer motorlarda
spotlarla yeniden kuruldu. Blender prosedürel bump dokuları GLB'ye taşınmadı.

| Motor (480×270, 24 fps) | Süre | RAM tepesi | Kart VRAM tepesi | Kare |
| --- | ---: | ---: | ---: | ---: |
| Godot 4.7.2 Vulkan Forward+ (4× MSAA), ilk | 7,73 sn | 759 MiB | 636 MiB | 72 |
| Godot, benchmark betiğiyle tekrar | 3,24 sn | 438 MiB | 600 MiB | 72 |
| Three.js r179, Chrome ANGLE D3D11 (RTX 3070) | 14,74 sn | 615 MiB | 588 MiB | 72 |

Three.js kare döngüsü 4,437 sn; toplam süre tarayıcı açılışını içeriyor.
Godot RAM'i motor sürecinin, Three.js RAM'i tarayıcı süreç ağacının örneklenen
çalışma kümesi tepesidir. VRAM kart toplamıdır. Farklı sürücü, önbellek,
arka plan süreçleri ve örnekleme aralıkları nedeniyle süreler ve bellek
değerleri doğrudan eşdeğer değildir. Godot ve Three.js gerçek RTX 3070 kullandı.

1, 38 ve 72. kare karşılaştırması kamera yaklaşımını, uzanmayı ve sinyalin
etkinleşmesini gösteriyor. Blender'da yüzey dokusu, sıcak/soğuk ışık dengesi
ve sinyal ekranının ayrıntıları daha iyi korunuyor. Godot daha doygun ve
soğuk ışıkla sert gölgeler üretiyor. Three.js daha koyu, etkin sinyal ekranı
fazla parlak. İki alternatifte de malzemeler daha düz. El temasının ve mekanik
kol hareketinin iyileştirilmesi her motor için ortak ihtiyaç.

Dört MP4'ün tamamı 3,00 sn, 72 kare, H.264, 24 fps, AAC 48 kHz stereo olarak
başarıyla dekode edildi. Dört WAV dosyasının SHA-256 değeri aynı; MP4 ses
tepesi −14,4 dBFS, ortalama −27,5 dBFS. Özgün sentez yağmur, anahtar ve sinyal
sesi kullanıldı. Yerel önizlemeler `renders/comparison/` altında
`blender-1080p.mp4`, `blender-480x270.mp4`, `godot.mp4`, `three.mp4` ve
`comparison.png`; ham benchmark dosyaları ilgili çıktı dizinlerinde.

Godot 4.7.2 ve Three.js 0.179.1 MIT, Blender GPL ve FFmpeg 7.1 yerel video
kodlama aracıdır. Node 22.16.0 ve Chrome tarayıcısı Three.js çalıştırıcısıdır.
Ücretsiz yerel araçlar kullanıldı. Karakter, geometri, hareket ve ses projenin
özgün sahne kodundan geldi; üçüncü taraf model ağırlığı veya medya alınmadı.

2D karşılaştırma, lisanslı ağır model pilotu, pazar örneklemi ve 1080p örnekleme
kalitesi karşılaştırması açık.
