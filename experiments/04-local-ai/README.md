# Yerel yapay zekâ deneyleri

RTX 3070 8 GB ve 15,91 GiB sistem RAM'i üzerinde ağ erişimi gerektirmeyen yerel çıkarım denenir. Kaynak 2D Sinyal 480×270 ve 72 karelik özgün PNG dizisidir. Amaç bir görüntü büyütme modeli, bir ara kare modeli ve mümkünse bir konsept görsel üretim modelini gerçek çıktı kalitesi ile ölçmektir.

## Araç, ağırlık ve kaynak envanteri

| Model ve kullanım | Rötuş/çıkarım kodu | Ağırlık kaynağı ve koşulları | Yerel paket |
| --- | --- | --- | --- |
| Real-ESRGAN AnimeVideo-v3 x4; 1920×1080 büyütme | [Real-ESRGAN ncnn Vulkan, MIT](https://github.com/xinntao/Real-ESRGAN-ncnn-vulkan/blob/master/LICENSE) | [Resmî model açıklaması](https://github.com/xinntao/Real-ESRGAN/blob/master/docs/anime_video_model.md), [ana proje BSD-3-Clause](https://github.com/xinntao/Real-ESRGAN/blob/master/LICENSE); ayrı indirilebilir ağırlık lisans bildirimi tespit edilmedi. | [v0.2.5.0 Windows](https://github.com/xinntao/Real-ESRGAN/releases/tag/v0.2.5.0), 45.474.481 bayt ZIP |
| RIFE v4.6; 24→48 fps | [rife-ncnn-vulkan, MIT](https://github.com/nihui/rife-ncnn-vulkan/blob/master/LICENSE) | [Practical-RIFE, MIT](https://github.com/hzwer/Practical-RIFE/blob/main/LICENSE); resmî RIFE ncnn dağıtımındaki v4.6 ağırlıklarının ayrı lisans bildirimi tespit edilmedi. | [20221029 Windows](https://github.com/nihui/rife-ncnn-vulkan/releases/tag/20221029), 431.540.241 bayt ZIP |
| Stable Diffusion 1.5 Q4_0; özgün konsept görsel | [stable-diffusion.cpp, MIT](https://github.com/leejet/stable-diffusion.cpp/blob/master/LICENSE) | [GPUStack GGUF model kartı](https://huggingface.co/gpustack/stable-diffusion-v1-5-GGUF), CreativeML OpenRAIL-M, kullanım kısıtlamalarına tabi | [master-1265-7138cbe Vulkan Windows](https://github.com/leejet/stable-diffusion.cpp/releases/tag/master-1265-7138cbe), 32.737.141 bayt ZIP; 1.747.190.784 bayt GGUF |

Bu kayıt model lisansı ve araç lisansını birbirinden ayırır. Üçüncü taraf ağırlıklardan oluşan bir dağıtım veya ticari paket hazırlanacaksa model ve ilgili veri seti koşulları ayrıca doğrulanmalıdır. Kaynak sahne ve ses projenin özgün kodudur. Modeller ve ikili dosyalar Git'e eklenmez.

İndirme SHA-256 değerleri:

- Real-ESRGAN ZIP: `abc02804e17982a3be33675e4d471e91ea374e65b70167abc09e31acb412802d`
- RIFE ZIP: `d8e4d772d26cd8006ef0ad0bc82eb191b53c68677d1ae2f42506d74cbbbea606`
- Stable-diffusion.cpp ZIP: `d9201c468ebd4516540d4ba144aa06dd44c037b2cea5d19efd43a94e64596d9f` (GitHub yayın özetiyle eşleşti)
- SD 1.5 GGUF: `c2f6e92f9d08d69cc673a1003528ac8199274b3c0eaec88d5fbefe5af67bd42b` ([model dosyası SHA-256](https://huggingface.co/gpustack/stable-diffusion-v1-5-GGUF/blob/main/stable-diffusion-v1-5-Q4_0.gguf) ile eşleşti)

## Tekrar üretme

Arşivler `cache/local-ai/realesrgan`, `cache/local-ai/rife`, `cache/local-ai/sd` altına açılır; GGUF `models/local-ai/stable-diffusion-v1-5-Q4_0.gguf` altında bulunur. Her test için yeni çıktı dizini kullanılır.

```powershell
& .\experiments\04-local-ai\benchmark.ps1 -Test upscale -Output renders/local-ai
& .\experiments\04-local-ai\benchmark.ps1 -Test interpolate -Output renders/local-ai
& .\experiments\04-local-ai\benchmark.ps1 -Test generate -Output renders/local-ai
```

Windows Uygulama Denetimi `sd-cli.exe --version` çalıştırılmasını engelledi. İndirme özeti doğru; çıkarım başlatılamadı. Sistem güvenlik ayarları değiştirilmedi. Diğer iki test bağımsız yürütülebilir.

## 19 Aralık 2026 — sonuçlar

| Model | Çıktı | Süre | Süreç RAM tepe | Kart VRAM tepe | Durum |
| --- | --- | ---: | ---: | ---: | --- |
| Real-ESRGAN AnimeVideo-v3 x4 | 1920×1080, 72 kare | 17,59 sn | 406 MiB | 710 MiB | 0 |
| RIFE v4.6, ilk RGBA girdi | 480×270, 144 kare | 4,40 sn | 447 MiB | 648 MiB | 0, görsel bozulma |
| RIFE v4.6, RGB24 girdi | 480×270, 144 kare | 2,84 sn | 399 MiB | 623 MiB | 0, görüntü doğrulandı |
| RIFE v4.6 RGB24 tek ara kare | 480×270, 1 kare | 1,57 sn | 399 MiB | 544 MiB | 0 |
| Stable Diffusion 1.5 Q4_0 | 0/1 | 0,13 sn | ölçülmedi | ölçülmedi | Uygulama Denetimi engeli |

RIFE RGB24 ön işleme süresi model ölçümüne dahil değildir. Real-ESRGAN ve RIFE günlüklerinde RTX 3070 Vulkan çalışması doğrulandı. Real-ESRGAN'ın 38. karesi bicubic büyütmeye göre daha okunaklı hatlar üretir, ancak özgün film greni ve bazı ince yağmur çizgilerini azaltır.

RIFE ilk RGBA ara karelerinde renkli şeritler üretti. Aynı girişleri FFmpeg ile RGB24'e dönüştürünce bu bozulma ortadan kalktı. İlk hatalı görüntüler `interpolate-rgba-invalid`, `interpolate-holdout-rgba-invalid` altında korunuyor. RGB24 dizisi, model çıkarımı ve gerçek orta karenin nicel karşılaştırması bağımsız yapılabilir.

Gerçek kare atlanarak iki komşusundan tahmin edilen RIFE ara karesi, komşuların basit ortalamasıyla karşılaştırıldı. FFmpeg RGB PSNR (dB) ve SSIM değerleri:

| Hedef kare | RIFE PSNR | Basit ortalama PSNR | RIFE SSIM | Basit ortalama SSIM |
| --- | ---: | ---: | ---: | ---: |
| 24 | 43,226 | 40,386 | 0,984634 | 0,981551 |
| 38 | 42,885 | 42,903 | 0,984366 | 0,984121 |
| 47 | 36,377 | 40,069 | 0,982848 | 0,983825 |

RIFE'ın faydası sahne hareketine göre değişti; bu üç karede her zaman basit ortalamadan üstün çıkmadı. İnce kenarlar, hızlı uzanma ve yağmur hareketi için ayrı görsel değerlendirme gerekir.

`renders/local-ai/realesrgan-1080p.mp4` 1920×1080, 24 fps, 72 kare; `rife-48fps.mp4` 480×270, 48 fps, 144 kare. İkisi de 3,00 sn H.264 ve AAC 48 kHz stereo olarak başarıyla dekode edildi. Aynı özgün ses kullanıldı. `upscale-comparison.png` bicubic ile Real-ESRGAN karşılaştırmasıdır. `concept/benchmark.json` Stable Diffusion başlatma hatasını kaydeder.

FFmpeg PATH'te iken video kodlama:

```powershell
& .\blender-4.3.2-windows-x64\4.3\python\bin\python.exe .\experiments\01-sinyal\encode.py .\renders\local-ai\upscale .\renders\local-ai\realesrgan-1080p.mp4
ffmpeg -n -framerate 48 -start_number 1 -i .\renders\local-ai\interpolate\%04d.png -i .\renders\2d-sinyal\ambience.wav -vf eq=contrast=1.04:saturation=1.08 -frames:v 144 -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart .\renders\local-ai\rife-48fps.mp4
```
