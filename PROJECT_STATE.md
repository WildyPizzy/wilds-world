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
Örnek sayısı düşük olduğundan zeminde ve ceket dokusunda gürültü görünür.

Kalite tekrarı `-Samples 64` ile (`windows-20261219-140235873`): 70,71 sn,
607 MiB Blender RAM tepe, 1560 MiB kart VRAM tepe, 72 kare, çıkış kodu 0.
216.326.041 bayt PNG dizisi. 8 örneğe göre duvar süresi %23,5 arttı; 38. kare
yakınlaştırmasında zemindeki ve gölgelerdeki rastgele gürültü azaldı, özgün
prosedürel doku korundu. Aynı sesli 1080p MP4 3,00 sn, 72 kare, H.264/AAC
olarak doğrulandı. `renders/comparison/blender-1080p-64samples.mp4` ve
`blender-samples.png` karşılaştırması mevcut. El teması ve eklem hareketi hâlâ
sanatsal/animasyon iyileştirmesi gerektiriyor.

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

### Görsel kalite iyileştirmeleri ve 2D karşılaştırması

Godot'ta gölge boyutu, SSAO ve 4096 piksel gölge atlası ile daha iyi ışık
yayılımı hedeflendi. Ortak prosedürel normal haritası, malzeme bazlı güç
değerleriyle uygulandı; enamel pürüzlülüğü ve sinyal ışık enerjisi düzenlendi.
İlk kalite denemesindeki keskin doku ve fazla aydınlık panel iki tekrar ile
dengelendi. Son sürümde sıcak ceket/ten renkleri ve sinyal dalga şekli korunuyor,
ancak gölgeler hâlâ Blender'a göre sert.

Three.js'te PCF gölgeler, azaltılmış noktasal sinyal ışığı, dengeli sıcak/soğuk
aydınlatma ve altı malzeme için nesne uzayında prosedürel doku eklendi. İlk kalite
denemesindeki iri doku ve parlak ekran yeniden ayarlandı. Son sürümde gölgeler
yumuşadı, karakter yüzü ve panel ayrıntısı daha okunaklı. Sinyal ışığı hâlâ parlak.

Canvas 2D ile aynı öykü için özgün, katmanlı gece durağı illüstrasyonu hazırlandı.
960×540 çizim 480×270 çıktıya küçültüldü. Yağmur, zemin yansıması, sıcak çatı
ışığı, karakter jesti ve kamera yaklaşımı programatik. İlk denemede uzun kalan
kol erişimi, karakteri vericiye yaklaştırarak kısaltıldı. Kare 1, 38, 72'de
hazırlık, temas ve geri çekilme görüldü. 2D'de tutarlı çizgi ve yumuşak renk
geçişleri güçlü; omuz/el hareketinin ve ifade çeşitliliğinin geliştirilmesi açık.

| Son kalite testi (24 fps, 72 kare) | Çözünürlük | Süre | RAM tepe | Kart VRAM tepe |
| --- | --- | ---: | ---: | ---: |
| Blender EEVEE 64 örnek | 1920×1080 | 70,71 sn | 607 MiB | 1560 MiB |
| Godot Forward+ kalite (`godot-quality-final`) | 480×270 | 3,88 sn | 454 MiB | 658 MiB |
| Three.js kalite (`three-quality`) | 480×270 | 9,33 sn | 606 MiB | 513 MiB |
| Canvas 2D (`2d-sinyal`) | 480×270 | 7,79 sn | 578 MiB | 523 MiB |

Three.js kare döngüsü 1,474 sn, Canvas 2D 1,608 sn. Tarayıcı süreç ağacı RAM
örneklenir; VRAM kart toplamıdır. Godot/Three.js/Canvas süreleri çözünürlük,
render yöntemi, başlangıç maliyeti ve önbellek farklılıkları içerir.
İlk 2D render 10,51 sn, 587 MiB RAM ve 569 MiB VRAM ile 72 kare üretti;
bu çıktı `renders/2d-sinyal-first/` altında korunuyor.

Dört son sesli MP4 3,00 sn, 72 kare, 24 fps H.264 ve 48 kHz stereo AAC olarak
dekode edildi. Ortak sentez sesin MP4 tepe düzeyi −14,4 dBFS. Son görüntüler
`renders/comparison/quality-2d-comparison.png`; 3D klipler aynı dizinde
`blender-1080p-64samples.mp4`, `godot-quality.mp4`, `three-quality.mp4` ve
2D klip `renders/2d-sinyal/sinyal.mp4`. Ham benchmark'lar ilgili çıktı klasörlerinde.
Canvas 2D tarayıcının yerleşik çizim API'sidir; Node.js ve mevcut Chrome kullanıldı.
2D geometri/illüstrasyon, animasyon ve ses özgün koddan, harici varlık yok.

### 8 saniyelik 1080p 2D ve 3D pilot

Aynı özgün Sinyal öyküsü 8 sn, 192 kare, 24 fps ve 1920×1080 çözünürlüğe
genişletildi. 0–1,5 sn tereddüt, 1,5–3 sn uzanma, 3. sn temas/sinyal,
3–5 sn geri çekilme/şaşırma ve 5–8 sn rahatlama. Ortak deterministik ses
tasarımı 3. sn düğme sesi ve iki tonlu sinyale göre genişletildi. Eski 3 sn
WAV'ın SHA-256 değeri değiştirilmemiş sürümle birebir aynı.

| Pilot | Süre | RAM tepe | Kart VRAM tepe | Kare |
| --- | ---: | ---: | ---: | ---: |
| Blender EEVEE 64 örnek | 165,63 sn | 560 MiB | 1437 MiB | 192 |
| Canvas 2D, iki 96 kare oturumu | 42,60 sn | 935 MiB | 704 MiB | 192 |

Blender analitik iki bağlantılı IK ile sabit kol/bacak uzunlukları, parmak
hedefleme, düğmenin fiziksel hareketi, nefes/ağırlık aktarımı, göz kırpma,
kaş, bakış ve gülüş ekledi. Temas hedefiyle ölçülen en büyük parmak ucu
uzaklığı 0,0124 m. Kamera yaklaşımı karakterin yüz ve elini okunur kılıyor;
low-poly eklem biçimleri hâlâ mekanik görünebiliyor. 2D pilot analitik dirsek,
parmak teması, ağırlık aktarımı, kaş/göz/ağız ifadeleri ve 1080p çizim ekledi.
İlk iki tek oturumlu renderın 148 kare civarında PNG aktarımı kesildi;
iki bağımsız 96 karelik oturum ile tam 192/192 kare başarıyla doğrulandı.
Çift oturumun kare döngüsü toplamı 22,942 sn. RAM tarayıcı süreç ağacı,
VRAM toplam kart örneklemesidir.

1, 73, 93 ve 150. karelerde temas, şaşırma, geri çekilme ve rahatlama görüldü.
3D'nin hacim ve dokusu güçlü; 2D'nin kontrollü çizgisi ve yağmurlu atmosferi
akıcı okunuyor. İfadeler her ikisinde daha belirgin, ancak daha çeşitli yüz
ifadeleri ve uzun diyalog/oyunculuk henüz denenmedi. Her iki MP4 tamamen
dekode edildi: 8,00 sn, 1920×1080, 192 kare, 24 fps, H.264 ve AAC 48 kHz stereo.
WAV SHA-256 değerleri eşleşti, MP4 ses tepe düzeyi −14,6 dBFS.

Çıktılar `renders/pilot-3d/sinyal-pilot.mp4`, `renders/pilot-2d/sinyal-pilot.mp4`
ve `renders/pilot-2d-3d-comparison.png`. Benchmark ve kaynak komutları
[pilot dizininde](experiments/03-sinyal-pilot/README.md).

### Yerel yapay zekâ model deneyi

Özgün 2D Sinyal'in 480×270, 72 karelik PNG dizisi kullanıldı. RTX 3070
Vulkan üzerinde Real-ESRGAN AnimeVideo-v3 ve RIFE v4.6 çalıştı.

| Model | Çıktı | Süre | RAM tepe | Kart VRAM tepe |
| --- | --- | ---: | ---: | ---: |
| Real-ESRGAN AnimeVideo-v3 x4 | 72 kare, 1920×1080 | 17,59 sn | 406 MiB | 710 MiB |
| RIFE v4.6, RGB24 | 144 kare, 480×270, 48 fps | 2,84 sn | 399 MiB | 623 MiB |
| Stable Diffusion 1.5 Q4_0 | 0 kare, başlatma engeli | 0,13 sn | ölçülmedi | ölçülmedi |

Real-ESRGAN konturları bicubic büyütmeye göre keskinleştirirken özgün greni ve
ince yağmur detayını azalttı. RIFE ilk RGBA çalıştırmasında renkli şeritler
üretti. FFmpeg RGB24 dönüşümüyle ara kareler doğru üretildi. Ön işleme süresi
RIFE model ölçümüne dahil değil. 24, 38 ve 47. gerçek kare holdout karşılaştırmasında
RIFE PSNR/SSIM sonuçları basit ortalamayı her zaman aşmadı; ayrıntılar deney
README dosyasında. Stable Diffusion 1.5 GGUF ve stable-diffusion.cpp paketlerinin
resmî SHA-256 değerleri eşleşti; Windows Uygulama Denetimi çalıştırıcıyı engelledi.
Görüntü üretim çıkarımı gerçekleşmedi. Güvenlik ilkeleri değişmedi.

Model videoları `renders/local-ai/realesrgan-1080p.mp4`,
`renders/local-ai/rife-48fps.mp4`, görsel karşılaştırma
`renders/local-ai/upscale-comparison.png`. Her iki model videosu 3 sn, ortak sesle
H.264/AAC olarak dekode edildi. Lisans/kurulum envanteri ve yeniden üretim
[`experiments/04-local-ai/README.md`](experiments/04-local-ai/README.md).

Güvenilir bir yerel üretici model çalıştırıcısı, daha uzun pilot ve pazar
örneklemi sonraki araştırma konuları.

### 20 saniyelik 1080p ?ok planl? pilot

Her iki Sinyal s?r?m? 20,00 sn, 480 kare, 1920?1080 ve 24 fps olarak
?retildi. Geni?, orta, el/d??me, tepki ve kapan?? planlar? 4, 8, 11 ve
15. saniyelerde kesiliyor. 3D'de ger?ek kamera konumu ve lensi de?i?iyor.
2D'de kadraj ve e?im, ayr?ca omuz ?st? d??me plan? i?in ayr? perspektif
?izimi kullan?ld?. Sekiz saniyelik ?zg?n aksiyon 20 saniyelik kurguya
yeniden zamanland?; ortak sinyal temas? 9. saniyede.

| Pilot | Duvar s?resi | RAM tepe | Kart VRAM tepe | Kare |
| --- | ---: | ---: | ---: | ---: |
| Blender EEVEE 64 ?rnek | 608,62 sn | 586 MiB | 1499 MiB | 480 |
| Canvas 2D (5 ? 96 kare) | 156,93 sn | 970 MiB | 642 MiB | 480 |

3D PNG dizisi 1.516.644.065 bayt, 2D PNG dizisi 1.680.102.209 bayt.
2D kare d?ng?s? 87,246 sn. Model indirme/kurulumlar? ayn? d?nemde diski
ve i?lemciyi kulland???ndan s?reler ?nceki pilotlarla do?rudan k?yaslanamaz.
2D ilk taray?c? oturumu kare ?retmeden tak?ld?; ba??ms?z tek kare
?nizlemesi ve be? yeni oturumdan olu?an tam tekrar ba?ar?l? oldu.
3D temas hedefi en b?y?k parmak ucu hatas? 0,0124 m.

Kare 49, 145, 217, 313 ve 433 kar??la?t?rmas?nda t?m planlar,
karakterin d??meye uzanmas? ve geri ?ekilmesi, sinyal ve y?z tepkisi
okunuyor. 3D ???k, hacim ve ger?ek perspektif de?i?imi g??l?; yak?n
planlarda eklem bi?imleri ve yo?un y?zey dokusu daha belirgin.
2D ?izgi ve palet tutarl?, omuz ?st? plan eylemi belirginle?tiriyor;
hareketin yava?l??? ve s?n?rl? y?z animasyonu sonraki geli?tirme konusu.

Her iki MP4 tam H.264/AAC dekode edildi: 480 kare, 20,00 sn,
24 fps, 48 kHz stereo. FFmpeg sahne de?i?imi ?l??m? 4, 8, 11 ve
15. saniyeleri do?rulad? (3D e?ik 10, 2D e?ik 3). Ortak WAV SHA-256
`52e4525bc53e6495dd249ce44971b4cadd758305cbe4967c253dd6d810fed663`.
MP4 ses tepe d?zeyi ?14,9 dBFS, ortalama ?27,7 dBFS.
3D MP4 15.506.872 bayt, 2D MP4 12.653.173 bayt.

Yerel ??kt?lar `renders/pilot20-3d/sinyal-pilot.mp4`,
`renders/pilot20-2d-final/sinyal-pilot.mp4` ve
`renders/pilot20-comparison.png`. Ham ?l??m ve dekode g?nl?kleri
ilgili dizinlerdeki `benchmark.json` ve `verification.log` dosyalar?nda.
Yeniden ?retim [pilot README](experiments/03-sinyal-pilot/README.md).
