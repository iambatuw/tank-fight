# Ege ve Kaldera

[Blender kaynağı](NightArenas.blend) iki ayrı sahne içerir. İkisi de mevcut oyundaki başlangıç ve güçlendirme koordinatlarına göre tasarlandı. Unity sahnesi ve oyun içi gezinme ağı henüz doğrulanmadığı için bu haritalar maç sırasına eklenmedi.

## Ege

![Ege meydanı](../UI-Preview/arena-aegean.png)

Ortadaki açık taş yol iki kıyıdaki güçlendirmeleri birbirine bağlar. Kubbe çatılı evler çapraz atışları keser. Pazar tezgâhlarının arkasından dolaşarak karşı kıyıya çıkmak da mümkün. Yel değirmenleri sınırın dışındadır.

[FBX modelini aç](FBX/Aegean.fbx)

## Kaldera

![Kaldera dökümhanesi](../UI-Preview/arena-caldera.png)

Merkezdeki reaktör doğrudan geçişi kapatır. Rayların iki yanındaki döküm potaları ve boru sıraları siper görevi görür. Lav alanı oyun sınırının dışındadır.

[FBX modelini aç](FBX/Caldera.fbx)

## Yeniden üretim

Blender 5.3.1 ile proje kökünde çalıştırın. İlk komut model kaynağını ve iki önizlemeyi yeniden oluşturur. İkinci komut FBX dosyalarını yazar ve boş sahnelere yeniden aktarır.

```sh
blender -b --python-exit-code 1 -P Blender/night_arenas.py
blender -b Blender/NightArenas.blend --python-exit-code 1 -P Blender/check_night_fbx.py
```

Rota kontrolü bir metrelik ızgarada her engelin çevresine iki metre pay ekler. Dört başlangıç ve dört güçlendirme noktasının aynı erişilebilir bölgede olmasını sınar. FBX kontrolü çarpışma kutuları ve referans işaretlerinin dünya koordinatlarındaki sınırlarını 0,001 birim toleransla karşılaştırır.
