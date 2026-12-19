# Yerel üretici model deneyi

Önceki stable-diffusion.cpp çalıştırıcısının Windows Uygulama Denetimi engelinden sonra bağımsız Python Diffusers + CUDA yolu değerlendirilir. SD 1.5 taban modeliyle görsel, AnimateDiff hareket adaptörüyle zamansal üretim denenir. RIFE ve Real-ESRGAN önceki deneyde görüntü işleme modelleri olarak ölçülmüştür.

## Araç ve ağırlık envanteri

| Bileşen | Kaynak ve koşullar |
| --- | --- |
| PyTorch 2.6.0 CUDA 12.4 | [PyTorch BSD-3-Clause](https://github.com/pytorch/pytorch/blob/v2.6.0/LICENSE), [resmî CUDA tekerlek dizini](https://download.pytorch.org/whl/cu124/) |
| Diffusers 0.33.1 | [Apache-2.0](https://github.com/huggingface/diffusers/blob/v0.33.1/LICENSE) |
| Transformers 4.51.3 ve Accelerate 1.6.0 | [Transformers Apache-2.0](https://github.com/huggingface/transformers), [Accelerate Apache-2.0](https://github.com/huggingface/accelerate) |
| Stable Diffusion 1.5 FP16 safetensors | [Model kartı](https://huggingface.co/stable-diffusion-v1-5/stable-diffusion-v1-5), CreativeML OpenRAIL-M, 451f4fe16113bff5a5d2269ed5ad43b0592e9a14 |
| AnimateDiff v1.5.2 hareket adaptörü FP16 safetensors | [Model kartı](https://huggingface.co/guoyww/animatediff-motion-adapter-v1-5-2), 6167b88ffe39b4441fdf2113e77b99a6f56b7906. Model kartında ayrı bir ağırlık lisansı bildirilmemiş. Ticari kullanımı ayrıca doğrulanmalı. |
| Realistic Vision V5.1 noVAE FP16 | [Model kartı](https://huggingface.co/SG161222/Realistic_Vision_V5.1_noVAE), CreativeML OpenRAIL-M, 1e9f017a7b1eaefb63a1900ea6c5953d2739fd21 |

Girdi özgün Sinyal konseptinden türetilmiş sabit metin istemleridir. Dış kaynaklı görüntü kullanılmadı. Çıkarım yerel CUDA üzerinde, sabit tohumla yapılır. Çıktı ve model dosyaları Git dışında tutulur.

## Yerel kurulum

Depo kökünde Blender'ın mevcut Python 3.11'i paket kurulumu için kullanılır. Kütüphaneler ayrı önbellek dizinine kurulur. Çıkarım Python.org'un taşınabilir 3.11.9 64-bit sürümünde çalışır.

```powershell
$py = '.\blender-4.3.2-windows-x64\4.3\python\bin\python.exe'
& $py -m pip install --target cache/local-ai/python --index-url https://download.pytorch.org/whl/cu124 torch==2.6.0
& $py -m pip install --target cache/local-ai/python diffusers==0.33.1 transformers==4.51.3 safetensors==0.5.3 pillow==11.2.1 numpy==1.26.4 psutil==7.0.0
& $py -m pip install --target cache/local-ai/python --no-deps accelerate==1.6.0
```

Resmî [Python 3.11.9 Windows 64-bit taşınabilir paketi](https://www.python.org/downloads/release/python-3119/) indirildi. Yayın MD5 değeri `6d9aa08531d48fcc261ba667e2df17c4` ile eşleşti. Arşiv SHA-256 `009d6bf7e3b2ddca3d784fa09f90fe54336d5b60f0e0f305c37f400bf83cfd3b`. `python.exe` Authenticode imzası geçerli. Python lisansı [PSF](https://docs.python.org/3.11/license.html).

```powershell
curl.exe -fL -o cache/local-ai/python-3.11.9-embed-amd64.zip https://www.python.org/ftp/python/3.11.9/python-3.11.9-embed-amd64.zip
Expand-Archive -LiteralPath cache/local-ai/python-3.11.9-embed-amd64.zip -DestinationPath cache/local-ai/python-runtime
$runtime = '.\cache\local-ai\python-runtime\python.exe'
& $runtime experiments/05-generative-models/download_models.py
```

Model dosyaları ve özetleri `sd15-manifest.json`, `animatediff-manifest.json` ve `realistic-vision-manifest.json` içinde sabitlenmiştir. İndirme betiği mevcut dosyaların boyutunu ve SHA-256 özetini kontrol eder.

Model kartlarındaki belirtilen revizyonlardan yapılandırmalar, tokenizer dosyaları ve FP16 safetensors ağırlıkları `models/local-ai/stable-diffusion-v1-5` ve `models/local-ai/animatediff-motion-adapter-v1-5-2` altına indirilir. Hugging Face LFS SHA-256 değerleriyle ağırlık özetleri doğrulanır. Kullanım sırasında ağ gerektirmeyen `local_files_only=True` etkin.

```powershell
& $runtime experiments/05-generative-models/generate.py image renders/generative-image
& $runtime experiments/05-generative-models/generate.py video renders/generative-video
```

512×512 görsel 20 adım, 384×256 video 16 kare, 8 fps ve 12 adım ile üretilir. Video deneyi 2 saniyelik kısa harekettir. İki deney sırasıyla yürütülür ve model CPU offload/VAE slicing ile 8 GiB kartta bellek kullanımını sınırlandırır.

## İlk yerel sonuçlar

RTX 3070, CUDA 12.4 ve PyTorch 2.6.0+cu124 doğrulandı. Blender Python 3.11 ile ilk görsel denemesinde `_psutil_windows.pyd` yüklenemedi, Windows taşınabilir Python 3.11.9 ile psutil, safetensors ve tokenizers modülleri başarıyla yüklendi. Sistem güvenlik ilkeleri veya kullanıcı ortamı değiştirilmedi.

| Deney | Çıktı | Süre (süreç) | RAM tepe | Kart VRAM tepe | Kalite |
| --- | --- | ---: | ---: | ---: | --- |
| SD 1.5, tohum 131 | 512×512, 20 adım | 2883,06 sn | 3886 MiB | 3108 MiB | Durağın renk ve atmosferi okunuyor, yolcu yok |
| SD 1.5, tohum 132 | 512×512, 20 adım | 60,38 sn | 4026 MiB | 3137 MiB | Yolcu ve stil okunuyor, verici belirsiz |
| AnimateDiff SD 1.5, 12 adım | 384×256, 16 kare | 234,90 sn | 8369 MiB | 4133 MiB | Gürültülü, sahne okunmuyor |
| AnimateDiff SD 1.5, 25 adım | 512×512, 16 kare | 173,68 sn | 8369 MiB | 5787 MiB | Gürültülü, sahne okunmuyor |
| AnimateDiff Realistic Vision V5.1 | 512×512, 16 kare | 164,01 sn | 9001 MiB | 5921 MiB | Karanlık gradyan ve gürültü, sahne okunmuyor |
| AnimateDiff video→video, kaynak pilot | 512×288, 16 kare | 134,26 sn | 8375 MiB | 4881 MiB | Düğme hareketi ve ışık korunuyor, yüzeyler yumuşuyor |

İlk görselin toplam bekleme süresi anormal derecede uzundu. Model bileşen yükleme günlüğü yaklaşık 5 saniye, iç zaman sayacı yükleme ve hazırlığı 2771,67 saniye olarak kaydetti. CUDA 20 adımlık döngü 72 saniye sürdü. Aradaki zaman farkının kaynağı kesinleşmedi. İkinci işlemde yükleme ve hazırlık 25,57 saniye, çıkarım betiğinin ölçülen toplamı 34,04 saniye ve 20 adımlık döngü yaklaşık 5 saniyeydi. Süreç duvar saati Python içe aktarma süresini de içerir.

İki AnimateDiff videosu da H.264 olarak 16 kare, 8 fps ve 2,00 saniye dekode edildi. Kare 1, 6, 11 ve 16 incelemesinde iki klip de sahne veya karakter tanımlamayan renkli gürültü içeriyor. 25 adım ve 512×512 çözünürlük tekrarı görsel sorunu çözmedi. AnimateDiff v1.5.2 adaptörünün bazı eski yapılandırma alanları Diffusers 0.33.1 tarafından yok sayıldı. Süreç RAM tepesi hedef 8 GiB sistem RAM sınırını aştı. Bu denemeler üretim kalitesinde kullanıma uygun bulunmadı.

Yerel görüntüler `renders/generative-image/concept.png` ve `renders/generative-image-character/concept.png`. İki video `renders/generative-video/motion.mp4` ve `renders/generative-video-25steps/motion.mp4`. Video dizinlerinde dört karelik karşılaştırma ve FFmpeg doğrulama kaydı bulunur. Matematiksel ölçümler betiğin `benchmark.json` kayıtlarında. Kart toplamı ve süreç duvar saati ilgili `renders/*-process.json` kayıtlarındadır.

25 adımlık video tekrarında kullanılan boyut ve rehberlik ayarları:

```powershell
& $runtime experiments/05-generative-models/generate.py video renders/generative-video-25steps --width 512 --height 512 --steps 25 --guidance 7.5
```

### İnce ayarlı taban modeli karşılaştırması

[Diffusers 0.33.1 AnimateDiff örneğinde](https://huggingface.co/docs/diffusers/v0.33.1/en/api/pipelines/animatediff) önerilen Realistic Vision V5.1 taban modeli ayrı bir FP16 safetensors checkpoint olarak denendi. 2.132.625.894 bayt dosyanın SHA-256 değeri `99a75a901f4fec732056930a89fa34cf360f6f72d75ce5bf333ddf82adf8dd2a` kaynak LFS özetiyle aynı. SD 1.5 yerel yapılandırmasıyla yüklenen checkpoint bileşenleri AnimateDiff'e aktarıldı. Girdide gece çekimi ve hareket için daha kısa, fotoğraf odaklı istem kullanıldı.

```powershell
$checkpoint = 'models/local-ai/Realistic_Vision_V5.1_noVAE/Realistic_Vision_V5.1_fp16-no-ema.safetensors'
& $runtime experiments/05-generative-models/generate.py video renders/generative-video-realistic --checkpoint $checkpoint --width 512 --height 512 --steps 25 --guidance 7.5 --prompt "Cinematic nighttime street photograph, rain falling on a deserted urban tram shelter, a lone traveler wearing a rust orange raincoat, warm amber roof lights, blue twilight reflecting on wet pavement, gentle camera movement"
```

25 çıkarım adımı yaklaşık 42 saniyede tamamlandı. 2,00 saniyelik H.264 video 16/16 kareyle dekode edildi, ancak karanlık gradyan ve gürültü sahne içeriğini tanımlamaya yetmedi. İnce ayarlı checkpoint bu kurulumda metinden videoya kalite sorununu çözmedi. Çıktı `renders/generative-video-realistic/motion.mp4`, kare karşılaştırması ve teknik ölçümler aynı dizinde.

### Kaynak karelerden video üretimi

Metinden videoya üç denemenin ardından aynı SD 1.5 ve MotionAdapter, AnimateDiffVideoToVideoPipeline ile mevcut özgün 3D Sinyal pilotunun düğme planına uygulandı. Girdi kareleri 193, 196, …, 238 olarak 24 fps kaynaktan 8 fps örneklendi. 25 adım ve 0,25 strength ile altı denoising adımı yaklaşık 8 saniyede tamamlandı. Çıktı 512×288, 16 kare, 8 fps ve 2,00 sn H.264 olarak tamamen dekode edildi.

```powershell
& $runtime experiments/05-generative-models/generate.py video renders/generative-video-guided --source renders/pilot20-3d --source-start 193 --width 512 --height 288 --steps 25 --guidance 5 --strength 0.25 --prompt "Cinematic graphic novel close-up of a hand pressing a glowing jade radio beacon, orange raincoat, rain at a dark tram stop, hand-painted film texture"
```

Düğme ve kol hareketi, ekranın etkinleşmesi, renk ve genel kompozisyon okunaklı şekilde korunuyor. Elin eklem ve konturları değişiyor, yağmur çizgileri ve kumaş dokusu azalıyor. Dört eşleşen karede kaynak üst sırada, model çıktısı alt sırada incelendi. 16 eşleşen karede 512×288 ortak renk formatında PSNR 28,354 dB ve SSIM 0,76979 ölçüldü. Bu değerler kaynakla benzerliği ölçer. Sanatsal kalite ayrıca görsel incelemeyle değerlendirildi.

Yerel video `renders/generative-video-guided/motion.mp4`, karşılaştırma `renders/generative-video-guided/source-comparison.png`. Kaynak kontrollü yöntem çalıştı, fakat süreç RAM tepesi 8375 MiB olduğundan 8 GiB sistem RAM hedefinde optimizasyon gerekir. Ana 20 saniyelik pilotlar kontrol edilebilir Blender/Canvas üretiminde tutuldu.

İkinci SD 1.5 görsel denemesi:

```powershell
& $runtime experiments/05-generative-models/generate.py image renders/generative-image-character --seed 132 --prompt "A single young adult traveler in a rust-orange raincoat standing beside a glowing jade radio beacon at a deserted tram stop at night, medium shot, hand-painted graphic novel illustration, blue rain, warm roof light, cinematic composition"
```

`results.json` her başarılı çıkarım sürecinin ham benchmark değerlerini, medya SHA-256 özetini ve yerel çıkış yolunu içerir. Üç metinden videoya sonuç kalite kontrolünde başarısız olarak işaretlendi.
