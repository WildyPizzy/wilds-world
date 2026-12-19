# Proje durumu

Faz 0–3 başladı. Cloud donanımı ve GitHub erişimi incelendi, araç araştırması
kaydedildi ve ilk özgün 3D hareket deneyi üretildi. Görsel tarz ve içerik
nişi açık. ElevenLabs nihai seslendirme için birincil sağlayıcı.

| Deney | Sonuç |
| --- | --- |
| Sinyal, Blender 4.3.2 EEVEE | Cloud'da 241,3 saniyede 72 kare, 480×270, 24 fps. Blender sürecinin çalışma sırasında okunan bellek tepe değeri yaklaşık 1,92 GiB. PNG dizisi, sahne ve WAV toplam yaklaşık 19 MiB. |
| Sinyal, Cycles CPU | 38. kare 12 örnekle 2,74 saniye. Bulut Blender derlemesinde OpenImageDenoise olmadığı için ilk deneme hata verdi. Denoise kapalı karede belirgin örnekleme gürültüsü var. |
| Sinyal, dikey kadraj | 38. kare için 270×480 bağımsız kamera testi oluşturuldu. |
| Blender → Godot | 300 KiB GLB. Godot 4.7.2 headless aktarımında 109 düğüm, 101 mesh, bir kamera ve 15 animasyon kaydı bulundu. |
| HyperFrames 0.10.50 | Resmî WARM GRAIN başlangıç örneğinin ilk 2 saniyesi 48 kare olarak 10,5 saniyede çıktı. Hazır örnek eksik görsel medya uyarısı verdi. |
| Instagram referansları | Hesap metadatası doğrulandı. Kliplerin hareket ve ses çözümlemesi oynatılabilir örnek bekliyor. |

Windows'ta donanım ve RTX render ölçümleri henüz alınmadı. Three.js ve
Godot video karşılaştırması, 2D karşılaştırma, lisanslı ağır model pilotu,
pazar örneklemi ve 1080p prodüksiyon testi açık.
