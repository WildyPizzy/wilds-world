# Oturum devri

Çalışma dalı main. Git kaynak kodu ve belgeleri taşır. Cloud videoları
`renders/review/` altında saklanır. Model ve kişisel dosya yüklemeye gerek yok.

## Windows

Depoyu klonla ya da yerel açık klasörde `git pull --ff-only` çalıştır.
PowerShell'de depo kökünden `& .\scripts\windows-audit.ps1` donanım,
boş disk, NVIDIA sürücüsü ve temel uygulama keşfi yapar.
`& .\scripts\windows-audit.ps1 -Render` sabit test sahnesini render alıp
`renders\windows-*\benchmark.json` ve Blender loglarını oluşturur.
Blender bulunamazsa `-BlenderPath 'C:\…\blender.exe'` kullan.
Windows denetimi ve 480×270 EEVEE testi yerel RTX 3070 üzerinde tamamlandı.
15,91 GiB fiziksel RAM doğrulandı. İlk render 42,47 sn, tekrar 8,32 sn sürdü;
her ikisi de 72 kare üretti. PowerShell süreç tanıtıcısı düzeltmesi sonrası
çıkış kodu 0 doğrulandı. NVIDIA ölçümü kartın toplam örneklenen kullanımını,
süreç RAM tepesiyse yalnız Blender'ı gösterir. Ayrıntılar PROJECT_STATE.md'de.

Yerel 1080p testi için `-Width 1920 -Height 1080` seçenekleri mevcut;
`-Samples` varsayılan olarak 8. 1080p testi 57,24 sn'de 72 kare ile tamamlandı.
`-Samples 64` kalite tekrarı 70,71 sn'de 72 kare, çıkış kodu 0; gürültü azaldı.

Windows çalışma klasöründe Git geçmişi `main` dalına bağlandı. Taşınabilir
Git `cache/mingit/cmd/git.exe`, Blender `blender-4.3.2-windows-x64/blender.exe`,
Godot `cache/godot/`, Node ve Three.js `cache/three/` altında. FFmpeg 7.1
`cache/imageio-ffmpeg/imageio_ffmpeg/binaries/ffmpeg.exe` olarak mevcut.
Yerel araç ve medya çıktıları Git'e eklenmez.

Godot/Three.js 480×270 karşılaştırmaları tamamlandı. Yeniden üretim komutları
[`godot/README.md`](experiments/01-sinyal/godot/README.md) ve
[`three/README.md`](experiments/01-sinyal/three/README.md) dosyalarında.
Ortak GLB ve kamera/sinyal JSON'u `renders/comparison/` altında. Aynı sesle
oluşturulan dört MP4 ve üç motorun kare karşılaştırması da bu dizinde.

Godot ve Three.js kalite geçişleri, Canvas 2D varyantı tamamlandı. Son video
ve kare karşılaştırmaları `renders/comparison/quality-2d-comparison.png`,
`renders/comparison/*quality.mp4`, `renders/comparison/blender-1080p-64samples.mp4`
ve `renders/2d-sinyal/sinyal.mp4` altında. 2D tekrar üretimi için
[`experiments/02-sinyal-2d/README.md`](experiments/02-sinyal-2d/README.md).

8 saniyelik 1080p 2D ve 3D pilotlar tamamlandı. `renders/pilot-3d/` ve
`renders/pilot-2d/` altında `sinyal-pilot.mp4`, 192 kare ve benchmark kayıtları
bulunur. Ortak sesin temas zamanı 3. saniyedir. Yeniden üretim
[`experiments/03-sinyal-pilot/README.md`](experiments/03-sinyal-pilot/README.md).

Yerel Real-ESRGAN x4 ve RIFE v4.6 testleri tamamlandı; 1080p ve 48 fps MP4'ler
`renders/local-ai/` altında. RIFE'a RGB24 PNG verilmeli. Stable Diffusion
çalıştırıcısı Windows Uygulama Denetimi tarafından engellendi, model dosyası
hash doğrulaması geçti. Araçlar `cache/local-ai/`, GGUF `models/local-ai/` altında.
[`experiments/04-local-ai/README.md`](experiments/04-local-ai/README.md).

## Üretim

1. Harici klip erişildiğinde birincil 3ddamien.off ve ikincil akubi.exe
   örneklerini zaman kodlarıyla çözümle. Görüntü ve ses incelemesini kaydet.
2. Sinyal'in 20 saniyelik beş planlı pilotlarında ifade, temas ve kurgu doğrulandı. Daha uzun özgün hikâyede eklem biçimi, göz bakışı ve ifade çeşitliliğini geliştir.
3. Yerel Diffusers/CUDA ile görsel üretim ve AnimateDiff video→video çalıştı. Metinden videoya kalite ve 8 GiB RAM hedefi için daha hafif üretici modelleri değerlendir. RIFE/Real-ESRGAN'ı görsel fayda sağlayan sahnelerde kullan.
4. ElevenLabs hesabının ticari koşullarını doğrulayıp nihai seslendirme
   gerektiğinde kullan.

[İlk deney komutları](experiments/01-sinyal/README.md)

## 20 saniyelik pilot

480 karelik 1080p 2D ve 3D çok planlı Sinyal tamamlandı. Son sesli
videolar `renders/pilot20-3d/sinyal-pilot.mp4` ve
`renders/pilot20-2d-final/sinyal-pilot.mp4`, beş planın karşılaştırması
`renders/pilot20-comparison.png`. Ham ölçümler, kare dizileri ve ses aynı
dizinlerde. Sinyal teması 9. saniyede. İlk 2D tarayıcı oturumu
`renders/pilot20-2d/` altında kayıtlı, tam tekrar `pilot20-2d-final`.
Tekrar üretim için [pilot README](experiments/03-sinyal-pilot/README.md)
içindeki `-Extended` seçeneğini ve yeni çıktı klasörünü kullan.

## Yerel üretici modeller

`cache/local-ai/python-runtime/python.exe` ile Diffusers/CUDA yerel
çıkarımı doğrulandı. Python paketleri `cache/local-ai/python/`, ağırlıklar
`models/local-ai/` altında. Ağırlıklara ait dosya ve SHA-256 listeleri
deney dizininde. İki SD 1.5 konsept görseli, üç metinden videoya kalite
başarısızlığı ve kaynakla yönlendirilen başarılı AnimateDiff video→video
örneği kaydedildi. Son örnek 512×288, 16 kare, 2 sn ve 8 fps.
`renders/generative-video-guided/motion.mp4` ile
`source-comparison.png` incelenebilir. Model kaynak kurulum ve ölçümleri
[05-generative-models](experiments/05-generative-models/README.md).

RTX 3070 video modeli çalıştırdı. Süreç RAM tepesi 8 GiB hedefini
aştı. Metinden videoya yeni model seçimi ve kaynak kontrollü yöntemlerin
sinematik kalite/maliyet optimizasyonu sonraki iş. Pilot üretiminde
Blender/Canvas kontrolü sürüyor. Pazar ve gerçek referans kliplerinin
çözümlemesi de açık.
