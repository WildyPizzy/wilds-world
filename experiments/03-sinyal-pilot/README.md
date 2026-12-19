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
