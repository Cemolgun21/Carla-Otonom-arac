# CARLA Otonom Araç — başlangıç projesi

Bu klasör, CARLA'da kendi kendine rota izleyen ilk aracımızı ve öğrenme notlarını içerir.
Kurulum dosyaları masaüstündeki bu klasöre kopyalanır; büyük CARLA simülatörü ise
`C:\CARLA_0.9.16` konumunda kalır. Böylece yaklaşık 8 GB'lık simülatör ikinci kez
kopyalanıp disk alanı tüketmez.

## Klasörde neler var?

- `otonom_surucu.py`: Türkçe açıklamalı, bizim başlangıç sürüş kodumuz.
- `carla_automatic_control_ornek.py`: Dün çalıştırdığımız CARLA'nın hazır örneğinin kopyası.
- `Baslat_Otonom_Arac.bat`: Simülatörü gerekirse açar, bağlantıyı bekler ve başlangıç kodunu çalıştırır.
- `.vscode/settings.json`: VS Code'a CARLA'nın Python ortamını ve rota kodlarını gösterir.
- `gereksinimler.txt`: Bu projede kullanılan Python paketlerini ve sürümlerini listeler.

## Başlatma

1. `Baslat_Otonom_Arac.bat` dosyasına çift tıkla.
2. CARLA haritası yüklenince otonom sürüş penceresi açılır.
3. Araç otomatik hedefler seçip yol ağında ilerler. Kapatmak için açılan terminalde `Ctrl+C` kullan.

CARLA'yı ayrıca açtıysan başlatma dosyası yeni bir simülatör açmadan mevcut simülatöre
bağlanmayı dener.

## VS Code'da kodu inceleme ve çalıştırma

1. VS Code'da masaüstündeki `CARLA_Otonom_Arac` klasörünü aç.
2. `otonom_surucu.py` dosyasını açıp açıklamaları oku.
3. Önce CARLA'yı başlat; sonra VS Code terminalinde `(venv)` göründüğünü kontrol et.
4. Terminalde `python otonom_surucu.py` komutunu çalıştır.

VS Code yorumlayıcısı `C:\CARLA_0.9.16\venv\Scripts\python.exe` olarak ayarlanmıştır.

## Kodun yaptığı işler

1. `carla.Client`, Python kodunu çalışan simülatöre `127.0.0.1:2000` üzerinden bağlar.
2. Haritanın yol ve araç başlangıç noktalarını okur.
3. Uygun bir noktada Tesla Cybertruck (bulunamazsa başka bir araç) oluşturur.
4. `BasicAgent` harita üzerinde hedefe giden yolu ve direksiyon, gaz, fren komutlarını üretir.
5. Hedefe ulaşıldığında yeni bir hedef seçilir; `Ctrl+C` ile durana kadar sürüş sürer.
6. Program kapatılırken oluşturduğu aracı temizler.

## Şimdiki aşamanın sınırları

Bu, simülatörde çalışan başlangıç sürüşüdür. Henüz LiDAR veya kamera görüntüsü işlenmiyor;
tabela okuma ve bizim yazacağımız kırmızı ışık algılama sistemi bu klasörde yok. `BasicAgent`
CARLA'nın harita/benzetim bilgileriyle çalışır; bu yüzden sensörle algılama projesiyle aynı şey
değildir. Sonraki geliştirme adımlarında önce araca sensör ekleyip verisini göreceğiz, sonra
algılama ve karar kodlarını parça parça ekleyeceğiz.

## Kurulum özeti

- Windows 11 üzerinde CARLA 0.9.16 ve Python 3.12 kullanılıyor.
- İzole Python ortamı: `C:\CARLA_0.9.16\venv`
- CARLA Python API'si CARLA paketindeki yerel wheel dosyasından kuruldu.
- Bu sürüş örneği için `numpy`, `pygame`, `shapely` ve `networkx` gerekiyor.
- Görüntü performansı için simülatör düşük grafik ayarıyla başlatılıyor.
