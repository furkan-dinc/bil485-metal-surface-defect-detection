# BİL485 Derin Öğrenme Dönem Projesi Teknik Raporu
**Proje Başlığı:** Derin Öğrenme Tabanlı Metal Yüzey Kusuru Tespiti ve Sınıflandırma Sistemi  
**Öğrenci Adı Soyadı:** Furkan Dinç  
**Öğrenci Numarası:** 23120205051  
**Bölüm:** Bilgisayar Mühendisliği — İstanbul Medeniyet Üniversitesi  

---

## 1. Problemin Tanımı ve Önemi
Endüstriyel çelik ve metal levha üretim hatlarında oluşan yüzey kusurları, nihai ürünün mekanik dayanımını ve kalite standartlarını doğrudan düşürmektedir. Geleneksel insan gözüne dayalı kalite kontrol süreçleri yüksek üretim hızlarında yetersiz kalmakta, yorgunluğa bağlı hatalara yol açmaktadır. Bu projede, 6 farklı metal yüzey kusurunu milisaniyeler içinde yüksek doğrulukla sınıflandıran ve **Grad-CAM** yöntemiyle karar bölgelerini görselleştiren otomatik bir derin öğrenme sistemi geliştirilmiştir.

## 2. Veri Seti ve Ön İşleme
Çalışmada akademik literatürde standart kabul edilen **NEU Surface Defect Database** veri seti kullanılmıştır.
- **Sınıf Yapısı:** Her biri 300 görüntü içeren 6 dengeli sınıf (toplam 1.800 gri tonlamalı, 200×200 piksel görüntü):
  1. *Crazing* (Kılcal Çatlak / Yarık)
  2. *Inclusion* (Kalıntı / Yabancı Madde)
  3. *Patches* (Lekelenme / Yüzey Yaması)
  4. *Pitted Surface* (Çukurlaşma / Karıncalanma)
  5. *Rolled-in Scale* (Hadde Tufalı / Kabuklanma)
  6. *Scratches* (Yüzey Çiziği)
- **Veri Bölünmesi:** Stratified (sınıf dengesini koruyan) örnekleme ile **%70 Eğitim (1.260)**, **%15 Doğrulama (270)** ve **%15 Test (270)** olarak ayrılmıştır.
- **Ön İşleme ve Veri Artırma (Data Augmentation):** Görüntüler ön eğitimli ağların giriş boyutuna uygun olarak `224×224` piksele ölçeklenmiş, ImageNet ortalama ve standart sapma değerleri (`mean=[0.485, 0.456, 0.406]`, `std=[0.229, 0.224, 0.225]`) ile normalize edilmiştir. Eğitim kümesinde aşırı öğrenmeyi (overfitting) önlemek amacıyla rastgele yatay çevirme (`p=0.5`), dikey çevirme (`p=0.5`) ve `±15°` döndürme uygulanmıştır.

## 3. Yöntem ve Mimari Karşılaştırması
Metal yüzeylerdeki çizik ve kılcal çatlaklar yerel uzamsal örüntüler ve yüksek frekanslı kenar geçişleri içerdiğinden Evrişimli Sinir Ağları (CNN) tercih edilmiştir. Çalışmada üç farklı mimari karşılaştırmalı olarak eğitilmiştir:
1. **CustomCNN (Baseline):** Sıfırdan tasarlanan 4 evrişim bloklu (`Conv2D + BatchNorm2d + ReLU + MaxPool2d`), `AdaptiveAvgPool2d` ve `Dropout(0.4)` içeren temel mimari.
2. **MobileNetV2 (Transfer Learning):** Derinlik ayrımlı evrişim (Depthwise Separable Convolution) kullanan hafif mimari.
3. **ResNet-18 (Transfer Learning + Grad-CAM):** Artık bağlantılar (Residual/Skip Connections) sayesinde gradyan kaybını engelleyen mimari. Son evrişim katmanı (`layer4[-1]`) üzerine **Grad-CAM** kancaları (hooks) eklenerek sınıf aktivasyon ısı haritaları üretilmiştir.

**Eğitim Hiperparametreleri:**
- **Kayıp Fonksiyonu:** Cross-Entropy Loss
- **Optimizasyon:** AdamW (`weight_decay=1e-4`, CustomCNN için `lr=1e-3`, Transfer Learning modelleri için `lr=3e-4`)
- **Öğrenme Oranı Planlayıcı:** `ReduceLROnPlateau` (`factor=0.5`, `patience=3`)
- **Batch Boyutu & Epoch:** `32` batch size, `15` epoch

## 4. Deneysel Sonuçlar ve Hata Analizi
Eğitimde hiç görülmemiş 270 adet test görüntüsü üzerinde elde edilen sonuçlar aşağıdaki gibidir:

| Model | Test Accuracy (%) | Macro Precision (%) | Macro Recall (%) | Macro F1-Score (%) |
| :--- | :---: | :---: | :---: | :---: |
| **CustomCNN** | 95.19 | 95.75 | 95.19 | 95.25 |
| **MobileNetV2** | 99.63 | 99.64 | 99.63 | 99.63 |
| **ResNet-18** | **100.00** | **100.00** | **100.00** | **100.00** |

- Sıfırdan eğitilen **CustomCNN** %95.19 doğruluk elde ederken, ImageNet üzerinde ön eğitimli **MobileNetV2** %99.63 ve **ResNet-18** %100.00 test doğruluğuna (270/270 doğru tahmin) ulaşmıştır.
- Karmaşıklık matrisleri incelendiğinde CustomCNN modelinin dokusal olarak birbirine benzeyen *Crazing* ve *Rolled-in Scale* sınıfları arasında kısıtlı sayıda karışıklık yaşadığı, ResNet-18'in artık bağlantılar sayesinde bu ince doku farklarını tamamen ayırt edebildiği görülmüştür.

## 5. Canlı Kalite Kontrol Uygulaması
**Streamlit** tabanlı geliştirilen etkileşimli arayüz ile kullanıcı test kümesinden örnek seçebilmekte veya dışarıdan metal yüzey görüntüsü yükleyebilmektedir. Sistem anlık olarak kusur sınıfını, 6 sınıfın Softmax olasılık dağılımını, otomatik **RED (Kusurlu Yüzey)** kararını ve **Grad-CAM** odak ısı haritasını üretmektedir.