# Sinyal — Godot

Godot 4.7.2 Forward+ (Vulkan), 480×270, 24 fps, 72 PNG kare ve 4× MSAA.
Özgün karakter, dekor, kamera hareketleri ve nesne animasyonları aynı Blender dosyasından glTF olarak aktarılır. Blender'a özgü prosedürel bump malzemeleri taşınamadığı için yüzey dokusu yerel, dikişsiz bir normal haritasıyla yaklaşık olarak yeniden oluşturulur. Dört geniş spot ile başlıca aydınlatma rolleri yeniden kurulur. Kamera lensi ve sinyal parlaklığı Blender'dan her kareye kaydedilen JSON verisinden uygulanır.

Godot'un [resmî 4.7.2 sürümü](https://github.com/godotengine/godot-builds/releases/tag/4.7.2-stable) MIT lisanslıdır. Harici model, ses veya ücretli varlık kullanılmaz.

Depo kökünden, daha önce üretilmiş Blender sahnesi ve Godot Windows konsol çalıştırıcısı ile:

```powershell
& .\blender-4.3.2-windows-x64\blender.exe -b .\renders\windows-20261219-135526507\sinyal.blend --python-exit-code 1 --python .\experiments\01-sinyal\export_gltf.py -- .\renders\comparison\sinyal.glb
& .\experiments\01-sinyal\godot\benchmark.ps1 -GodotPath .\cache\godot\Godot_v4.7.2-stable_win64_console.exe -ScenePath .\renders\comparison\sinyal.glb -OutputDirectory .\renders\comparison\godot-run
```

Blender yolu yerel kuruluma göre değiştirilir. Godot çıktısı `frame-0001.png`–`frame-0072.png`, ölçüm JSON'u ve işlem günlüklerinden oluşur. `encode.py` ile özgün stereo ses eklenebilir. VRAM ölçümü cihazın toplam kullanımından 250 ms aralık ve NVIDIA sorgu gecikmesiyle örneklenir. RAM değeri görülen en yüksek süreç çalışma kümesidir. Bir defada tek motor çalıştırılır.

İlk Windows denemesinde karakterin uzanması, kamera yaklaşması ve vericinin ışığının açılması görülür. Spot gölgeleri daha keskin, aydınlatma soğuk mavi ve camgöbeği doygunluğu daha yüksek, yüzeyler ise Blender'a göre daha düzdür. EEVEE'nin prosedürel doku etkisi korunmadığı için ikisi görsel olarak eşdeğer değildir.

Kalite iyileştirmesinde yumuşak gölge boyutu, 4096 piksel gölge atlası ve SSAO kullanıldı. Aydınlatma renkleri daha nötr, parlaklık dengesi daha ılımlı ve sinyalin yerel yansıması daha kontrollü olacak şekilde ayarlandı. Enamel malzemenin pürüzlülüğü artırıldı. Ortak normal haritası asfalt, enamel, beton ve kumaş için ayrı güç değerleriyle kullanılır. Son test `renders/comparison/godot-quality-final` altında 72 farklı PNG, 3,88 saniye, 454 MiB süreç RAM tepesi, 658 MiB örneklenen toplam kart VRAM tepesi ve çıkış kodu 0 üretti. 1, 38 ve 72. kareler görsel olarak kontrol edildi. Gölgelerde hâlâ belirgin sert konturlar bulunuyor, ancak sinyal ekranı ve karakterin ceket/ten renkleri daha iyi korunuyor.
