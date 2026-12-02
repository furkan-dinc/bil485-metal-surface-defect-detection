# Derin Öğrenme Tabanlı Metal Yüzey Kusuru Tespiti ve Grad-CAM Analizi

**Ders:** BİL485 Derin Öğrenme  
**Öğrenci:** Furkan Dinç (23120205051)  

## 1. Proje Özeti
Bu proje, endüstriyel çelik üretim hatlarında oluşan 6 farklı yüzey kusurunu (*Crazing, Inclusion, Patches, Pitted Surface, Rolled-in Scale, Scratches*) derin öğrenme tabanlı evrişimli sinir ağları (CNN) ile otomatik olarak sınıflandıran ve **Grad-CAM** (Gradient-weighted Class Activation Mapping) yöntemiyle karar bölgelerini ısı haritası üzerinde görselleştiren uçtan uca bir kalite kontrol sistemidir.

## 2. Veri Seti ve Ön İşleme (NEU Surface Defect Database)
- **Toplam Görüntü:** 1.800 adet (6 sınıf × 300 görüntü, 200×200 piksel)
- **Veri Bölünmesi:** %70 Eğitim (1.260) – %15 Doğrulama (270) – %15 Test (270)
- **Ön İşleme & Veri Artırma:** 224×224 yeniden boyutlandırma, ImageNet normalizasyonu, rastgele yatay/dikey çevirme ve ±15° döndürme.

## 3. Model Karşılaştırması ve Test Sonuçları

| Model | Mimari Yaklaşımı | Test Accuracy (%) | Macro Precision (%) | Macro Recall (%) | Macro F1-Score (%) |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **CustomCNN** | 4 Bloklu Sıfırdan CNN | 95.19 | 95.75 | 95.19 | 95.25 |
| **MobileNetV2** | Transfer Learning (ImageNet) | 99.63 | 99.64 | 99.63 | 99.63 |
| **ResNet-18** | Transfer Learning + Grad-CAM | **100.00** | **100.00** | **100.00** | **100.00** |

## 4. Kurulum ve Çalıştırma
```bash
# 1. Gerekli kütüphaneleri yükleyin
python3 -m pip install -r requirements.txt streamlit opencv-python-headless

# 2. Veri setini hazırlayın
python3 src/prepare_data.py

# 3. Modelleri eğitin ve değerlendirin
python3 src/train_and_evaluate.py

# 4. Canlı Kalite Kontrol & Grad-CAM arayüzünü başlatın
python3 -m streamlit run app/demo_app.py