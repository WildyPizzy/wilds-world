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

## Üretim

1. Harici klip erişildiğinde birincil 3ddamien.off ve ikincil akubi.exe
   örneklerini zaman kodlarıyla çözümle. Görüntü ve ses incelemesini kaydet.
2. “Sinyal”a sabit kemik uzunluklu rig ve el için temas hedefi ekle.
   Ağırlık aktarımı ile parmak/bilek hareketini yakın planda doğrula.
3. Aynı aksiyonu Godot'ta ışıkları yeniden kurarak render et. Üçüncü
   uygulamada Three.js ölçütleri ve bir 2D varyantla karşılaştır.
4. Windows ölçümlerini ve hangi test çözünürlüğünün sürdürülebilir olduğunu
   kaydet. ElevenLabs hesabının ticari koşullarını doğrulayıp nihai
   seslendirme gerektiğinde kullan.

[İlk deney komutları](experiments/01-sinyal/README.md)
