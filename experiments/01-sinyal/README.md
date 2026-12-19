# Sinyal

Işın, gece nöbetinde yağmur altındaki bir durakta susmuş sinyal vericisini
yeniden çalıştırıyor. İlk deney tek planda hazırlık, uzanma, sinyal ve tepkiyi
ölçer. Karakter, dekor, geometri ve prosedürel materyaller sahne kodunda
oluşturulur. Yağmur, anahtar sesi ve iki tonlu sinyal özgün sentezdir.

## Yeniden üretim

Blender 4.3.2 ile doğrulandı. Python 3 ve FFmpeg MP4 çıktısı için gereklidir.
Blender ile 480×270 önizleme ve 24 fps PNG serisi al:

```sh
blender -b --python-exit-code 1 --python experiments/01-sinyal/scene.py -- --output renders/sinyal-eevee --samples 8
python experiments/01-sinyal/encode.py renders/sinyal-eevee renders/sinyal.mp4
python experiments/01-sinyal/encode.py renders/sinyal-eevee renders/sinyal-retro.mp4 --retro
```

Tek kare testi için Blender komutunun sonuna `--test-frame 38` ekle.
Dikey kamera testi için `--orientation portrait --width 270 --height 480`
ekle. Final çözünürlük ayarları 1920×1080 ve 1080×1920 olarak verilebilir.
Cycles seçimi için `--engine cycles`, destekleyen Blender derlemesinde
`--denoise` kullan.

## Kalite kaydı

0,75–1,25 saniyede hazırlık ve uzanma, 1,50 saniye civarında temas ve ışık,
1,75–2,50 aralığında kolun geri çekilmesi. Kamera yumuşakça yaklaşır.
Sıcak saçak ışığı ve soğuk arka plan karakteri ayırıyor. Turuncu ceket ve
camgöbeği verici görsel odağı koruyor. EEVEE düşük örnek sayısıyla ıslak
zeminde gürültü bırakıyor. El düğmenin altına yaklaşıyor ve temas geniş
planda belirsiz kalıyor. Dirsek/bilek hareketi mekanik, gövde ağırlık
aktarımı sınırlı. İkinci planda rig, tutarlı kol uzunluğu, el teması,
göz bakışı ve düğme detayı öncelikli.

Ana görüntü ve retro varyantı aynı animasyon ve stereo sesle karşılaştır.
Retro varyant yarım iç çözünürlüğü en yakın komşu ile büyütür, renk
doygunluğunu düşürür. Ana MP4 480×270 H.264, 72 kare, 3 saniye ve stereo
AAC. Dekode edilmiş ses tepe değeri −14,4 dBFS. Ses zamanlaması sentez
komutundan, hareket değerlendirmesi 12 örnek kareden doğrulandı. Final
işitsel miks ve çok planlı kurgu henüz değerlendirilmedi.
