# Sinyal — 8 saniyelik pilot

Özgün Işın karakteri aynı gece durağında çalışmayan vericiyi yeniden etkinleştirir. 2D ve 3D sürümler aynı 8 saniyelik anlatım ve ses ile karşılaştırılır. Her ikisinin hedefi 1920×1080, 24 fps ve 192 karedir.

| Zaman | Eylem |
| --- | --- |
| 0,00–1,50 sn | Işın çevreyi ve vericiyi gözler, tereddüt eder. |
| 1,50–3,00 sn | Ağırlığını aktarır, uzanır ve verici düğmesine dokunur. |
| 3,00–5,00 sn | Sinyal açılır; Işın tepki verir, elini çeker ve ekrana bakar. |
| 5,00–8,00 sn | Karakter gevşer, rahatlama ifadesiyle çevreyi gözler. |

Her sürüm için aynı deterministik stereo yağmur, rüzgâr, kumaş hışırtısı, düğme ve iki tonlu sinyal sesi kullanılır. Ses temas zamanı 3. saniyeye yerleştirilmiştir; dış medya kullanılmaz.

Kare dizisi tamamlandığında FFmpeg PATH'te iken depo kökünden aşağıdaki komutlar iki videoyu aynı kodlama ayarlarıyla üretir:

```powershell
$python = '.\blender-4.3.2-windows-x64\4.3\python\bin\python.exe'
& $python .\experiments\01-sinyal\encode.py .\renders\pilot-3d .\renders\pilot-3d\sinyal-pilot.mp4 --frames 192 --signal-at 3
& $python .\experiments\01-sinyal\encode.py .\renders\pilot-2d .\renders\pilot-2d\sinyal-pilot.mp4 --frames 192 --signal-at 3
```

Sahneye, motora ve ölçüme özel tekrar üretim komutları ilgili alt dizinlerin README dosyalarındadır. Büyük PNG/WAV/MP4 çıktıları ve Blender sahneleri yerel `renders/` altında tutulur.

## 20 saniyelik çok planlı sürüm

`-Extended` seçeneği daha uzun kurgu için 480 kare (24 fps, 1920×1080) üretir. Özgün sekiz saniyelik karakter hareketi aşağıdaki zaman noktaları arasında yeniden zamanlanır. Yağmur ve ekranın hareketi gerçek kare zamanında devam eder. Temas her iki sürümde kare 217, 9,00 saniyedir.

| Zaman | Kare | Plan |
| --- | --- | --- |
| 0–4 sn | 1–96 | Durağı ve karakteri tanıtan geniş plan |
| 4–8 sn | 97–192 | Uzanma öncesi orta plan; 3D'de sol çapraz kamera |
| 8–11 sn | 193–264 | El ve düğme yakın planı; 2D'de ayrıca çizilmiş omuz üstü perspektif |
| 11–15 sn | 265–360 | Yüz ve tepki yakın planı |
| 15–20 sn | 361–480 | Geri çekilen geniş kapanış planı |

3D planlarda gerçek kamera konumu, hedefi ve odak uzaklığı değişir. 2D orta ve yüz planları aynı katmanlı çizimin kadrajı ve kamera eğimidir; omuz üstü plan ayrı perspektifte çizilmiştir.

```powershell
& .\experiments\03-sinyal-pilot\3d\benchmark.ps1 -Extended -OutputDirectory renders/pilot20-3d
& .\experiments\03-sinyal-pilot\2d\benchmark.ps1 -Extended -OutputDirectory renders/pilot20-2d-final
$python = '.\blender-4.3.2-windows-x64\4.3\python\bin\python.exe'
$env:Path = "$(Resolve-Path cache/imageio-ffmpeg/imageio_ffmpeg/binaries);$env:Path"
& $python .\experiments\01-sinyal\encode.py renders/pilot20-3d renders/pilot20-3d/sinyal-pilot.mp4 --frames 480 --signal-at 9
& $python .\experiments\01-sinyal\encode.py renders/pilot20-2d-final renders/pilot20-2d-final/sinyal-pilot.mp4 --frames 480 --signal-at 9
```

Sekiz saniyelik varsayılan sürüm aynı komutların `-Extended` verilmediği biçimiyle üretilebilir.

19 Aralık 2026 testinde 3D ve 2D sırasıyla 608,62 ve 156,93 saniyede tamamlandı. MP4 ve tam kare doğrulama ayrıntıları [proje durumunda](../../PROJECT_STATE.md). Mevcut çıktıyı yeniden üretirken yeni bir çıktı dizini seç.

İki MP4 ve WAV SHA-256 özetleri, sahne kesme zamanları ve ham kaynak ölçümleri `results-20s.json` içinde kayıtlıdır. WAV 9,0 saniyede 100 ms RMS −25,3 dBFS ve 8,8 saniyede −28,2 dBFS olarak ölçüldü.
