# Sinyal — Blender 3D pilot

Blender 4.3.2 EEVEE, 1920×1080, 24 fps, 192 kare, 64 örnek. İlk sahnenin özgün karakter, dekor, materyal ve ışıklarını yeniden kullanır. `scene.py --build-only` var olan sahneyi render başlatmadan kurar; eski giriş noktasının davranışı korunur.

Pilot; iki parçalı analitik ters kinematik ile sabit kol ve bacak uzunlukları, el/başparmak ve işaret parmağı, vericiye hedeflenmiş temas, küçük düğme hareketi, ağırlık aktarımı, nefes, bakış, kaş, göz kırpma ve rahatlama gülüşü ekler. Kamera harekete yakınlaşır. Pilotun 3. saniyesi etrafındaki hedef uzaklığı konsolda ölçülür.

```powershell
& .\experiments\03-sinyal-pilot\3d\benchmark.ps1 -Samples 64 -OutputDirectory .\renders\pilot-3d
```

Seçilen ana kare için (örneğin temas anı) hızlı deneme:

```powershell
& .\blender-4.3.2-windows-x64\blender.exe -b --python-exit-code 1 --python .\experiments\03-sinyal-pilot\3d\pilot.py -- --output .\renders\pilot-3d-preview --width 480 --height 270 --samples 8 --test-frame 73
```

Ölçüm 165,63 sn, 560 MiB Blender RAM tepe, 1437 MiB kart VRAM tepe, 192 kare, çıkış kodu 0. Temas hedefinin ölçülen en büyük uzaklığı 0,0124 m. `render.log` ve `error.log` benchmark dizininde saklanır. Ortak WAV ve MP4 için üst dizindeki README komutunu kullan.
