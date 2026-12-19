# İlk araştırma

## Hedef donanım ve ölçüm

Kullanıcı beyanı Windows, Ryzen 5 5600X, MSI RTX 3070 SUPRIM X 8 GB, 8 GB
sistem RAM, HDD ve yaklaşık 200 GB boş depolama. Windows'un sürümü, fiziksel
disk türü, boş alanı, kurulu Blender ve NVIDIA sürücü durumu yerelde
ölçülecek. Cloud'da AMD EPYC işlemci, iki mantıksal CPU eşdeğeri cgroup
kotası, 8 GiB cgroup RAM sınırı ve yaklaşık 7,5 GiB çalışma diski gözlendi.
GPU aygıtı bulunmadığından Windows RTX performansı bu çalışmadan çıkarılamaz.
Önizlemeyi tek render süreciyle, 480×270 veya 960×540 ve 24 fps ile üret.
1080p'de üç temsilî kareyi ölç, sonra sahne bazında PNG serisine geç. Windows'ta
Blender RAM tepesini ve NVIDIA toplam kart VRAM'ini ayrı kaydet. HDD için
sahne başına disk kullanımı ve takas sırasında yavaşlama önemlidir.

## 3D ve kurgu araçları

| Aday | Güçlü yan | Hedef sistemde ilk kullanım |
| --- | --- | --- |
| Blender EEVEE / Cycles | GPL, Windows. Model, rig, anatomi düzenleme, animasyon, kamera, materyal, ışık ve render aynı kaynak dosyada. | EEVEE birincil render deneyi. Cycles ile kahraman karelerinde ışık karşılaştırması. OptiX ancak sürücü ve bellek ölçümü sonrası. Basit sahnede dokuları ağırlıklı olarak 512–1024 px aralığında tutmak başlangıç önerisidir. |
| Godot 4 | MIT, Windows. AnimationPlayer, shader dili, sahne yeniden kullanımı ve Movie Maker. | glTF aktarımı çalıştı. Hafif bir ilk render için Compatibility, gelişmiş ışık gerekiyorsa ayrı Forward+ ölçümü. Blender'ın prosedürel bump görünümü ve AgX renk ayarı taşınmadığından görüntüyü yeniden kur. |
| Three.js | MIT. glTF, kamera animasyonu, WebGL, EffectComposer ile palet ve düşük çözünürlük. | Web tabanlı prototip ve kenar efektleri için uygun. Chrome + render yakalama zinciri ayrı bellek maliyeti getirir. Nihai video için kare zamanlaması, örnekleme ve PNG/FFmpeg gerektirir. |
| Babylon.js | Apache-2.0. Web için sahne denetimi, PBR, glTF ve görüntü sonrası işleme. | Three.js'e alternatif web deneyi. Rig, kurgu ve deterministik kayıt için ek iş gerekir. |
| Blender Grease Pencil / Krita / Tahoma2D / OpenToonz | Elle çizim, katman, cut-out, fırça dokusu ve 2D/3D hibrit yönleri. | 3D deneyle aynı hikâye vuruşunu kısa 2D plan olarak karşılaştır. Proje ve bileşen lisanslarını seçilen sürümden doğrula. |
| FFmpeg / Kdenlive / Audacity | Kodlama, kurgu ve dalga biçimi denetimi. | FFmpeg komutları ve ses üretimi çalıştı. Kdenlive/Audacity elle inceleme adayı. FFmpeg derleme lisansı seçilen paket ve codec'lere bağlıdır. |

[Blender EEVEE](https://docs.blender.org/manual/en/latest/render/eevee/introduction.html) · [Cycles GPU](https://docs.blender.org/manual/en/latest/render/cycles/gpu_rendering.html) · [Godot gereksinimleri](https://docs.godotengine.org/en/stable/about/system_requirements.html) · [Godot Movie Maker](https://docs.godotengine.org/en/stable/tutorials/animation/creating_movies.html) · [Three.js örnekleri](https://threejs.org/examples/) · [Babylon.js](https://github.com/BabylonJS/Babylon.js) · [FFmpeg lisansı](https://ffmpeg.org/legal.html)

## Hazır üretim sistemleri ve entegrasyon

| Araç | Durum ve seçim gerekçesi |
| --- | --- |
| [HyperFrames](https://github.com/heygen-com/hyperframes) | Apache-2.0 CLI. HTML kompozisyonunu yerelde render alır, Node 22.19+ ve FFmpeg ister. Sürüm 0.10.50 ile resmî WARM GRAIN örneğinin 2 saniyesi 48 kare ve 10,5 saniye işlem süresiyle render edildi. Kaynağı eksik GSAP hedefi ve 404 uyarısı verdi. Cloud Chromium, sandbox desteği olmayan bu hostta aracın kendi geri dönüşüne geçti. Altyazı, intro ve ekran grafiği için aday. Bir worker ve düşük bellek modu Windows'ta ilk ölçüm ayarı. Resmî çekirdek agent skills ayrı, uzak MCP/ChatGPT erişimi platform planına bağlı. |
| [OpenMontage](https://github.com/OpenMontageInc/OpenMontage) | AGPL-3.0. Aşama yönetimi, yönetmen becerileri ve örnekler. README sıfır anahtarla HyperFrames/Remotion, yerel TTS ve stok/açık medya hatları tarif ediyor. En küçük sıfır anahtarlı hatla ayrı deneme. OpenVideo adı tekil bir doğrulanmış depoya bağlanmadı. |
| [Remotion](https://www.remotion.dev/docs/license) | React tabanlı yerel video kompozisyonu. Özel lisans ve ticari ekip koşulları var. Kullanmadan önce ekip boyutu ve kullanım biçimini koşullarla eşleştir. |
| [Motion Canvas](https://github.com/motion-canvas/motion-canvas) | MIT, TypeScript sahneleri. Grafik ve veri anlatımında HyperFrames için karşılaştırma. Windows'ta tarayıcı ve FFmpeg yükünü ölç. |
| [Blender MCP](https://github.com/ahujasid/mcp-for-blender) | Topluluk eklentisi, GPL-3.0. Denetimli düzenleme ve sahne sorguları için aday. Tekrarlanabilir render için yerleşik bpy ve CLI kullanıldı. Eklenti, sunucu ve varlık sağlayıcıları ayrı incelenmeli. |
| [WanGP](https://github.com/DeepBeepMeep/WanGP) / [ComfyUI](https://github.com/Comfy-Org/ComfyUI) | WanGP bazı modellerde 4 GB VRAM iddia ediyor ve Windows üzerinde disk akışı sunuyor. 8 GB sistem RAM ve HDD için gerçek darboğaz ayrı ölçülür. WanGP'nin güncel proje lisansı ve seçilen model ağırlıkları bağımsız incelenmeli. ComfyUI GPL-3.0, CUDA ve grafik iş akışları var. İlk deneme tek bir hafif görsel workflow ile sınırlandırılır. |
| [FramePack](https://github.com/lllyasviel/FramePack) / [LTX-Video](https://github.com/Lightricks/LTX-Video) | Kontrollü image-to-video adayları. FramePack kodu Apache-2.0, proje en az 6 GB GPU belleği belirtiyor. Üretici örneği tam PC doğrulaması yerine geçmez. Ağırlık lisansı, sistem RAM, disk ve süre ölçülene kadar indirme yok. |
| [LivePortrait](https://github.com/KlingAIResearch/LivePortrait) / [MuseTalk](https://github.com/TMElyralab/MuseTalk) | Yüz canlandırma ve dudak eşleme adayları. MuseTalk kodu MIT. Ağırlık, yüz tespiti bağımlılığı ve kaynak performans ayrı lisans/izin kontrolü gerektirir. İlk animasyonda diyalog bulunmadığı için kurulum ertelendi. |
| [MoneyPrinterTurbo](https://github.com/harry0703/MoneyPrinterTurbo) / [ShortGPT](https://github.com/RayVentura/ShortGPT) | MIT, kısa video orkestrasyonu. Metin, medya ve altyazı iş akışları için örnek. Stok görüntü yaklaşımı ve olası API/müzik bağımlılıkları özgün karakter animasyonu için zayıf uyum. AutoVio için güvenilir bir ana repo doğrulanamadı. |
| [Piper](https://github.com/OHF-Voice/piper1-gpl) / [faster-whisper](https://github.com/SYSTRAN/faster-whisper) | Yerel TTS ve altyazı adayları. TTS ses modelinin lisansı ayrıca kontrol edilir. ElevenLabs öncelikli nihai seslendirme. Ücretsiz planda ticari kullanım izni varsayılmaz. |

Her proje için aktiflik ve lisans beyanı GitHub ve resmi README üzerinden
incelendi. Kurulan araç sürümleri Blender 4.3.2, Godot 4.7.2, FFmpeg 7.1.5,
Node 24.22.3 ve HyperFrames 0.10.50. Ağır model ağırlıkları indirilmedi.
Dış varlık kullanan her deneyde kaynak, sürüm, lisans, ticari kullanım ve
atıf koşulu ayrı kaydedilir. [ElevenLabs koşulları](https://elevenlabs.io/terms-of-use)

## Referans incelemesi

[3ddamien.off](https://www.instagram.com/3ddamien.off/) birincil kalite hedefi.
[akubi.exe](https://www.instagram.com/akubi.exe/) ikincil. Profil metadatası
erişilebildi. HTTP yanıtında oynatılabilir Reel adresi bulunamadı ve Cloud
tarayıcısı Instagram sayfasını yükleyemedi. Aşağıdaki satırlar referans
kliplerinde ölçülecek kriterlerdir. Profil verisiyle yaratıcıların araçları,
kliplerin görsel içeriği veya sesleri hakkında çıkarım yapılmadı.

| Kriter | Klip incelemesi ve özgün deney uygulaması |
| --- | --- |
| Karakter modelleme ve tasarımı | Silüet, yüz düzlemleri, oran ve kostüm kimliğini üç açıdan değerlendir. Kendi karakterinde yüz, saç ve giysi tekrar kullanılabilir olmalı. |
| Animasyon doğallığı | Ağırlık aktarımı, yaklaşma/temas/çekilme ve durduktan sonra küçük devam hareketlerinin sürelerini kare bazında kaydet. Sabit kemik boyları ve IK el hedefi ile dene. |
| Kamera | Hareket başlangıç ve bitişini, görüş hattını, odak uzaklığını ve özne üzerindeki etkisini işaretle. Aynı olayı geniş ve yüz/el yakın planında dene. |
| Işık ve gölgelendirme | Ana ışık, dolgu, kenar ışığı ve temas gölgelerinin karakteri okunur kıldığı anları belirle. |
| Materyal ve dokular | Yüz, kumaş ve metalin ışığa tepkisini ve dokunun uzak planda okunurluğunu karşılaştır. |
| Retro görüntü | Düşük iç çözünürlük, piksel ölçekleme ve sınırlı paleti ayrı varyantlarda karşılaştır. Renk ve konturların hareket sırasında bozulmasını kontrol et. |
| Renk düzenleme | Ten ve kostüm değerlerini gölgelerde, pratik ışıkları parlak alanlarda kontrol et. |
| Kompozisyon | Anlatı odağı, silüet, negatif alan ve ön/orta/arka derinliği yatay ve dikey kadrajda ölç. |
| Atmosfer | Hava, derinlik, ışık kaynağı ve sesin aynı mekân hissini birlikte kurup kurmadığını kaydet. |
| Kurgu ve ses | Kesimlerin zamanını, hareketle ilişkisini ve ortam/nesne seslerinin girişini işaretle. Miks ve sessiz versiyonu karşılaştır. |

[Neuron Visuals](https://neuronvisuals.com/) sayfası erişilebilir. Minimalist
görsel anlatı için aday. Proje talimatındaki Figure Studio ve Motion Director
bilgisi ilk açık sayfadan doğrulanmadı. [madeozerov](https://www.instagram.com/madeozerov/)
profil metadatası erişilebilir, oynatılabilir örnek doğrulanmadı. Genişletme
adayları Blender Studio'nun [Coffee Run](https://studio.blender.org/films/coffee-run/)
ve [Sprite Fright](https://studio.blender.org/films/sprite-fright/) yapım
sayfaları. İkisini karakter oyunculuğu, kamera ve yapım ölçeği üzerinden
inceleme kuyruğuna al. Referans için izleme ve dış varlığı ticari kullanma
hakları ayrı işlemlerdir.

## Niş ve yayın

| Başlangıç hipotezi | Fırsat | İlk ayırt edici deney |
| --- | --- | --- |
| Diyalogsuz kentsel gizem | Çevirisiz Shorts, tekrar kullanılabilir mekân, uzun formatta çözüm | Tek nesne ve net sonuçla 10–15 saniyelik iki plan |
| Duygusal karakter mikroöyküsü | Tekrar eden karakter, seri ve uluslararası altyazı | Jestlerin ve sesin açıklamasız anlaşılabilirliği |
| Görsel metafor ve açıklayıcı anlatı | Daha hafif prodüksiyon, tekrar kullanılabilir 2D/3D varlıklar | Aynı öykü vuruşu için Motion Canvas veya Grease Pencil |
| Retro bilimkurgu antolojisi | Ortak dünya, ayrı kısa bölümler, derinleştirilebilir uzun kurgu | Bir mekân ve iki karakterle seri maliyeti deneyi |

Bunlar pazar ölçümü öncesindeki hipotezlerdir. Her aday için örnek kanal,
son yayınlar, tekrar eden format, kısa uzun format ilişkisi ve sahne başı
iş yükü kaydedilecek. Yayınlanabilir uzun bölümün dramatik geçişlerini
yataydan planla, dikey parçaları ayrı kamera kadrajıyla üret. Gelir
hesaplamadan önce ülke uygunluğu ve kanal durumunu kontrol et.

YouTube'un reklam aşaması için resmi YPP eşikleri 1.000 abone ve son 12
ayda 4.000 geçerli herkese açık izlenme saati veya son 90 günde 10 milyon
geçerli herkese açık Shorts görüntülemesidir. Shorts akışındaki süre
4.000 saat eşiğine sayılmaz. Gerçekçi veya anlamlı biçimde değiştirilmiş
sentetik içerik için Studio beyan koşullarını uygula. Bölümlerde özgün
senaryo, performans ve kurgu ile seri içi farklılık oluştur. Telif hakları
ve para kazanmadaki özgünlük değerlendirmesi ayrı yükümlülüklerdir.
[YPP](https://support.google.com/youtube/answer/72851) · [Para kazanma ilkeleri](https://support.google.com/youtube/answer/1311392) · [Sentetik içerik](https://support.google.com/youtube/answer/14328491) · [Telif](https://support.google.com/youtube/answer/2797466) · [Spam kuralları](https://support.google.com/youtube/answer/2801973)
