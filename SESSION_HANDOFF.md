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

## Üretim

1. Harici klip erişildiğinde birincil 3ddamien.off ve ikincil akubi.exe
   örneklerini zaman kodlarıyla çözümle. Görüntü ve ses incelemesini kaydet.
2. “Sinyal”a sabit kemik uzunluklu rig ve el için temas hedefi ekle.
   Ağırlık aktarımı ile parmak/bilek hareketini yakın planda doğrula.
3. Godot ve Three.js ışık/doku farklarını iyileştirerek daha yakın bir
   görsel karşılaştırma yap. Aynı aksiyonu 2D varyantla da karşılaştır.
4. 1080p EEVEE örnek sayısını artırarak gürültü ve kaynak maliyeti ilişkisini
   ölç. ElevenLabs hesabının ticari koşullarını doğrulayıp nihai seslendirme
   gerektiğinde kullan.

[İlk deney komutları](experiments/01-sinyal/README.md)
