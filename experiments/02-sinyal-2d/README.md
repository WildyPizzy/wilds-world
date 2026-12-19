# Sinyal / 2D Canvas

Özgün 2D illüstrasyon ve kare tabanlı animasyon. Yağmurlu gece durağı, katmanlı şehir, ıslak zemin yansımaları, sıcak çatı ışığı ve soğuk çevre ışığı, üç saniyelik aynı sinyal öyküsünü görselleştirir. Işın karakteri uzanır, vericiye dokunur ve geri çekilir. 1,50 saniyedeki düğme ve sinyal sesleri önceki sahneyle aynıdır. 72 kare, 24 fps, 480×270; çizim önce 960×540 tuvalinde üretilip küçültülür.

Node.js 22.16.0 ve Chrome Canvas 2D kullanılır; ek model, varlık veya bağımlılık yoktur. Windows'ta depo kökünden:

```powershell
& .\cache\three\node-v22.16.0-win-x64\node.exe .\experiments\02-sinyal-2d\benchmark.mjs .\renders\2d-sinyal
```

Çıktı dizini yeni olmalıdır. Benchmark, Chrome başlatma ve kare yazımı dahil duvar zamanını, tarayıcı süreç ağacı RAM ve ekran kartının toplam VRAM örneklerini kaydeder. PNG dizisini aynı ses tasarımıyla videoya dönüştürmek için FFmpeg PATH'te olmalıdır:

```powershell
& .\blender-4.3.2-windows-x64\4.3\python\bin\python.exe .\experiments\01-sinyal\encode.py .\renders\2d-sinyal .\renders\2d-sinyal\sinyal.mp4
```
