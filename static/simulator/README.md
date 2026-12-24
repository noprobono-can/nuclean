# SMR tesis simülatörü

Küçük modüler reaktör sahaları için planlama aracı. Teknoloji ailesi, modül sayısı, saha ülkesi ve işletme varsayımları seçilir; model net güç, yıllık üretim, yerleşim, yakıt çevrimi, kadro, CAPEX, OPEX, LCOE ve geri ödemeyi hesaplar.

Kapsanan aileler: integral PWR, çevrim PWR, BWR, HTGR, erimiş tuz, sodyum hızlı, kurşun soğutmalı, mikroreaktör. Konuşlanma kara veya yüzer olabilir.

Bu bir lisans, güvenlik analizi veya işletme prosedürü aracı değildir. Sayılar kamuya açık katalog ve literatürdeki planlama aralıklarına dayanır. Ana sayfa IAEA katalog ailelerini, 300 MWe sınıfı maliyet aralıklarını ve 2025 toptan elektrik fiyatlarını planlama referansı olarak gösterir.

## Çalıştırma

Klasörde:

```
py -m http.server 8770 --bind 127.0.0.1
```

Tarayıcıda `http://127.0.0.1:8770` açılır. TR / EN, masaüstü / telefon görünümü vardır. Senaryo özeti PDF olarak yazdırılır. 3B ikiz, Blender’da üretilmiş saha varlıklarını seçilen yerleşime dizer.

Blender varlıklarını yenilemek için:

```
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" --background --python scripts\build_blender_twin.py
```

Kaynak sahne: `assets/twin/smr_twin_assets.blend`. Kampüs yerleşimi `assets/twin/smr_twin_campus.blend` dosyasındadır. Tarayıcı görünümü `smr-blend.html` ile açılır; dosya tek başına da çalışır.

Mobil mikroreaktör ikizi `smr-mobil.html` dosyasındadır. Kamuya açık Project Pele kavramını gösterir: dört 20 ft konteyner kamyonla taşınır, sahaya indirilir ve yüke bağlanır. Konvoy evresinde güç üretimi gösterilmez. Kaynak sahne `assets/twin/smr_mobile.blend` dosyasındadır.

HTML görünümü yenilemek için:

```
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" --background --python scripts\build_blender_twin.py
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" --background --python scripts\export_blend_scene.py
py -3 scripts\build_blend_html.py
```

Mobil ikizi yenilemek için:

```
& "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" --background --python scripts\build_mobile_twin.py
py -3 scripts\build_mobile_html.py
```
