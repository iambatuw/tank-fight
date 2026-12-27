# Blender arena tasarımları

[Ege ve Kaldera](NightArenas.blend), [Sakura](Sakura.blend), [Gök İskele](Skyport.blend) ve [Yıldız Saati](Observatory.blend) mevcut oyundaki başlangıç ve güçlendirme koordinatlarına göre tasarlandı. Unity sahnesi ve oyun içi gezinme ağı henüz doğrulanmadığı için bu haritalar maç sırasına eklenmedi.

## Ege

![Ege meydanı](../UI-Preview/arena-aegean.png)

Ortadaki açık taş yol iki kıyıdaki güçlendirmeleri birbirine bağlar. Kubbe çatılı evler çapraz atışları keser. Pazar tezgâhlarının arkasından dolaşarak karşı kıyıya çıkmak da mümkün. Yel değirmenleri sınırın dışındadır.

[FBX modelini aç](FBX/Aegean.fbx)

## Kaldera

![Kaldera dökümhanesi](../UI-Preview/arena-caldera.png)

Merkezdeki reaktör doğrudan geçişi kapatır. Rayların iki yanındaki döküm potaları ve boru sıraları siper görevi görür. Lav alanı oyun sınırının dışındadır.

[FBX modelini aç](FBX/Caldera.fbx)

## Sakura

![Sakura fener bahçesi](../UI-Preview/arena-sakura.png)

İçteki iki kısa duvar doğu ve batı arasındaki atış hattını keser. Merkezdeki taş yol kuzey ve güney güçlendirmelerine uzanır. Yan yollarda kiraz ağaçlarının taş kaideleri ve iki köşk siper sağlar. Su üzerindeki kırmızı kapılar saha dışındadır.

[FBX modelini aç](FBX/Sakura.fbx)

## Gök İskele

![Gök İskele hava terminali](../UI-Preview/arena-skyport.png)

Batı ve doğu güçlendirmeleri aynı pist üzerinde. Hızlı geçiş için pist açık, ancak karşı uçtan görülebiliyor. Terminal binaları ve kargo sıraları çapraz atışları kesiyor. Kuzey ve güney bariyerlerinin arkasından dolaşarak pistten uzak kalabilirsiniz. İki zeplin ve dört türbin saha sınırlarının dışında.

Platformun altındaki taşıyıcı kafesler ve türbin bağlantıları açılı önizlemede görülebilir.

![Gök İskele açılı görünüm](../UI-Preview/arena-skyport-approach.png)

[FBX modelini aç](FBX/Skyport.fbx)

## Yıldız Saati

![Yıldız Saati](../UI-Preview/arena-observatory.png)

Merkezdeki astronomi saati geçilebilir taş avluya gömülü. Gözlemevi kubbeleri ve metal bariyerler çapraz atışlara karşı siper sağlıyor. Kenarlardaki teleskoplar ve dişliler oyun alanının dışında.

![Yıldız Saati cepheden](../UI-Preview/arena-observatory-approach.png)

[FBX modelini aç](FBX/Observatory.fbx)

## Yeniden üretim

Blender 5.3.1 ile proje kökünde çalıştırın. Her çiftin ilk komutu Blender kaynağını ve önizlemeleri oluşturur. İkincisi modelleri FBX olarak kaydeder ve boş sahnelerde tekrar açar.

```sh
blender -b --python-exit-code 1 -P Blender/night_arenas.py
blender -b Blender/NightArenas.blend --python-exit-code 1 -P Blender/check_night_fbx.py

blender -b --python-exit-code 1 -P Blender/sakura.py
blender -b Blender/Sakura.blend --python-exit-code 1 -P Blender/check_night_fbx.py

blender -b --python-exit-code 1 -P Blender/skyport.py
blender -b Blender/Skyport.blend --python-exit-code 1 -P Blender/check_night_fbx.py

blender -b --python-exit-code 1 -P Blender/observatory.py
blender -b Blender/Observatory.blend --python-exit-code 1 -P Blender/check_night_fbx.py
```

Rota kontrolü bir metrelik ızgarada her engelin çevresine iki metre pay ekler. Dört başlangıç ve dört güçlendirme noktasının aynı erişilebilir bölgede olmasını sınar. FBX kontrolü çarpışma kutuları ve referans işaretlerinin dünya koordinatlarındaki sınırlarını 0,001 birim toleransla karşılaştırır.

## Etkileşimli rota planı

[Rota planını](../UI-Preview/arena-routes.html) indirip bir tarayıcıda açın. Haritayı, başlangıcı ve güçlendirme noktasını seçerek 80 güzergâhı karşılaştırabilirsiniz. **Rakip rotası** karşı başlangıçtan aynı hedefe giden yolu gösterir. **Arena** görünümü Blender önizlemesini, **Siperler** görünümü çarpışma kutularını gösterir. Sakura’da 1. başlangıçtan doğuya giden yol, köşkler ve ağaç kaideleri dışa kaydırılınca 104,70 metreden 62,95 metreye indi.

FBX dosyalarını güncelledikten sonra proje kökünde `blender -b --python-exit-code 1 -P Blender/route_atlas.py` çalıştırın. Betik beş FBX modelini yeniden içe aktarır ve ilgili 1600 × 1024 PNG önizlemelerini HTML dosyasına gömer. 0,5 metrelik ızgarada sekiz yönde yol arar ve çapraz hareketle siper köşelerinin kesilmesini engeller. İki metre güvenlik payıyla karşılıklı başlangıçların simetrik hedeflere mesafelerini karşılaştırır. Her iki başlangıç çiftinin düz görüş hattında siper bulunduğunu denetler. Yüksekten geçen mermiler ve tankın dönüş süresi bu ölçüme dahil değildir.
