# Sinyal — Canvas 2D pilot

Özgün 2D Sinyal çizimi 8 saniyelik, 192 karelik 1920×1080 Canvas 2D animasyonuna genişletildi. 24 fps. Yüksek çözünürlüklü çizim, programatik yağmur/yansımalar ve katmanlı kamera yaklaşımı korunur. Analitik dirsek çözümü, ağırlık kaydırma, göz kırpma, kaş/bakış ve ağız duruşları 3. saniyede gerçekleşen temasın öncesine ve sonrasına bağlanır.

Windows'ta Node.js 22.16.0 ve mevcut Chrome ile depo kökünden, yeni çıktı dizininde:

```powershell
& .\experiments\03-sinyal-pilot\2d\benchmark.ps1 -OutputDirectory .\renders\pilot-2d
```

PNG dizisi ve `benchmark.json` üretilir. İki bağımsız 96 karelik tarayıcı oturumu tek sonuç dizisine birleşir. İlk tek oturumlu denemeler PNG yüklemesinde 148. kareden sonra kesildi; iki grup ile 192/192 kare başarıyla tamamlandı. RAM tarayıcı süreç ağacının örneklenen çalışma kümesini, VRAM kart toplamını gösterir. Toplam 42,60 sn, kare döngüsü 22,942 sn, 935 MiB RAM tepe, 704 MiB kart VRAM tepe. Ortak WAV ve MP4 için üst dizindeki README komutunu kullan.
