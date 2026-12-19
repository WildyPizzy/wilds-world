# Sinyal / Three.js

Aynı 72 karelik glTF sahnesi ve kare bazlı kamera/sinyal verisi ile 480×270, 24 fps WebGL çıktısı. Blender alan ışıkları SpotLight ile yeniden kurulmuştur. Malzeme, kamera ve dönüşüm animasyonları glTF dosyasından okunur. İşlemsel Blender bump ve AgX renk yönetiminin birebir karşılığı değildir.

İyileştirilmiş sürümde 5 texel yarıçaplı PCF gölgeleri, daha yumuşak gölge yoğunluğu, sıcak tavan/soğuk sokak ışığı dengesi ve sinyal ekranı için kontrollü emisyon kullanılır. Altı özgün yüzey malzemesinin dokusu GLSL nesne-uzayı gürültüsü ve türev tabanlı bump ile yeniden oluşturulur. Ekran-uzayı filtrelemesi ince doku aliasing'ini azaltır.

## Yeniden üretim

Node.js 22.16.0 Windows x64 (MIT) ve Three.js 0.179.1 (MIT) paketlerini `cache/three/` altında aç:

- https://nodejs.org/dist/v22.16.0/node-v22.16.0-win-x64.zip → `node-v22.16.0-win-x64/`
- https://registry.npmjs.org/three/-/three-0.179.1.tgz → `package/`

Ortak `renders/comparison/sinyal.glb` ve `sinyal.json` dosyalarını Blender aktarım betiği ile oluştur. Chrome varsayılan kurulum yolundan çalışır, `CHROME_PATH` ile değiştirebilirsin. Windows'ta depo kökünden, henüz var olmayan bir çıktı dizini seçerek çalıştır:

```powershell
& .\cache\three\node-v22.16.0-win-x64\node.exe .\experiments\01-sinyal\three\benchmark.mjs .\renders\comparison\three-quality
```

PNG dizisi, Chrome günlükleri ve `benchmark.json` oluşur. Benchmark tarayıcı başlatmadan son PNG alımına duvar zamanını, kare döngüsünü, WebGL renderer metnini, 500 ms çevresinde örneklenen tarayıcı süreç ağacı RAM ve ekran kartı toplam VRAM tepe değerlerini kaydeder. Başka tarayıcı oturumları veya işletim sistemi GPU belleği kart ölçümüne dahil olabilir.
