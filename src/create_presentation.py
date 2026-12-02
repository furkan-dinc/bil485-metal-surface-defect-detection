import os
import glob
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
blank_layout = prs.slide_layouts[6]

NAVY = RGBColor(24, 48, 82)
DARK_GRAY = RGBColor(38, 42, 48)
LIGHT_GRAY = RGBColor(110, 118, 128)
BG_COLOR = RGBColor(250, 251, 253)
LINE_COLOR = RGBColor(210, 218, 228)
HIGHLIGHT_GREEN = RGBColor(28, 115, 65)
WHITE = RGBColor(255, 255, 255)


def setup_slide(slide, title, subtitle, page_no):
    bg = slide.background
    bg.fill.solid()
    bg.fill.fore_color.rgb = BG_COLOR

    tb = slide.shapes.add_textbox(Inches(0.65), Inches(0.35), Inches(12.0), Inches(0.55))
    p = tb.text_frame.paragraphs[0]
    p.text = title
    p.font.size = Pt(24)
    p.font.bold = True
    p.font.color.rgb = NAVY

    tb_sub = slide.shapes.add_textbox(Inches(0.65), Inches(0.88), Inches(12.0), Inches(0.35))
    p_sub = tb_sub.text_frame.paragraphs[0]
    p_sub.text = subtitle
    p_sub.font.size = Pt(13)
    p_sub.font.color.rgb = LIGHT_GRAY

    line = slide.shapes.add_shape(1, Inches(0.65), Inches(1.28), Inches(12.03), Inches(0.02))
    line.fill.solid()
    line.fill.fore_color.rgb = LINE_COLOR
    line.line.fill.background()

    ft = slide.shapes.add_textbox(Inches(11.8), Inches(7.05), Inches(0.9), Inches(0.3))
    fp = ft.text_frame.paragraphs[0]
    fp.text = f"{page_no} / 10"
    fp.alignment = PP_ALIGN.RIGHT
    fp.font.size = Pt(11)
    fp.font.color.rgb = LIGHT_GRAY


def add_notes_list(slide, left, top, width, height, lines, font_size=16):
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    for i, text in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(14)
        p.text = "•  " + text
        p.font.size = Pt(font_size)
        p.font.color.rgb = DARK_GRAY


s1 = prs.slides.add_slide(blank_layout)
s1.background.fill.solid()
s1.background.fill.fore_color.rgb = WHITE

left_bar = s1.shapes.add_shape(1, Inches(0), Inches(0), Inches(0.35), Inches(7.5))
left_bar.fill.solid()
left_bar.fill.fore_color.rgb = NAVY
left_bar.line.fill.background()

t1 = s1.shapes.add_textbox(Inches(1.1), Inches(2.0), Inches(11.2), Inches(1.6))
tf1 = t1.text_frame
tf1.word_wrap = True
p = tf1.paragraphs[0]
p.text = "Derin Öğrenme Tabanlı Metal Yüzey Kusuru\nTespiti ve Sınıflandırma Sistemi"
p.font.size = Pt(36)
p.font.bold = True
p.font.color.rgb = NAVY

sub1 = s1.shapes.add_textbox(Inches(1.1), Inches(3.75), Inches(11.0), Inches(0.6))
p_sub = sub1.text_frame.paragraphs[0]
p_sub.text = "BİL485 Derin Öğrenme Dönem Projesi"
p_sub.font.size = Pt(18)
p_sub.font.color.rgb = LIGHT_GRAY

sep = s1.shapes.add_shape(1, Inches(1.1), Inches(4.6), Inches(10.8), Inches(0.02))
sep.fill.solid()
sep.fill.fore_color.rgb = LINE_COLOR
sep.line.fill.background()

info = s1.shapes.add_textbox(Inches(1.1), Inches(4.85), Inches(11.0), Inches(1.3))
itf = info.text_frame
ip1 = itf.paragraphs[0]
ip1.text = "Furkan Dinç  —  23120205051"
ip1.font.size = Pt(18)
ip1.font.bold = True
ip1.font.color.rgb = DARK_GRAY

ip2 = itf.add_paragraph()
ip2.space_before = Pt(6)
ip2.text = "İstanbul Medeniyet Üniversitesi  |  Bilgisayar Mühendisliği Bölümü"
ip2.font.size = Pt(15)
ip2.font.color.rgb = LIGHT_GRAY


s2 = prs.slides.add_slide(blank_layout)
setup_slide(s2, "1. Problem Tanımı ve Veri Seti", "NEU Surface Defect Database yapısı ve ön işleme adımları", 2)

add_notes_list(s2, Inches(0.65), Inches(1.55), Inches(7.1), Inches(5.2), [
    "Üretim hattındaki çelik levhalarda oluşan kusurların manuel kontrolü zaman alıcı ve hataya açık.",
    "NEU Surface Defect Database: 1.800 adet 200×200 piksel gri tonlamalı görüntü.",
    "6 kusur sınıfı (her birinde 300 örnek): Crazing, Inclusion, Patches, Pitted Surface, Rolled-in Scale, Scratches.",
    "Veri seti dağılımı: %70 Eğitim (1.260), %15 Doğrulama (270), %15 Test (270).",
    "Ön işleme: 224×224 boyutlandırma, normalizasyon ve eğitim verisinde döndürme/çevirme (augmentation)."
], font_size=15)

test_classes = ["crazing", "inclusion", "patches", "pitted_surface", "rolled-in_scale", "scratches"]
for idx, cls in enumerate(test_classes):
    col = idx % 2
    row = idx // 2
    x_pos = Inches(8.15 + col * 2.4)
    y_pos = Inches(1.5 + row * 1.82)
    cls_path = Path(f"data/processed/test/{cls}")
    if cls_path.exists():
        imgs = sorted(cls_path.glob("*.jpg"))
        if imgs:
            s2.shapes.add_picture(str(imgs[0]), x_pos, y_pos, width=Inches(1.42), height=Inches(1.42))
            lbl = s2.shapes.add_textbox(x_pos, y_pos + Inches(1.44), Inches(2.2), Inches(0.3))
            lp = lbl.text_frame.paragraphs[0]
            lp.text = cls
            lp.font.size = Pt(11)
            lp.font.color.rgb = DARK_GRAY


s3 = prs.slides.add_slide(blank_layout)
setup_slide(s3, "2. Literatürde Yapılan Çalışmalar", "Mevcut yaklaşımların karşılaştırılması", 3)

add_notes_list(s3, Inches(0.65), Inches(1.6), Inches(11.8), Inches(5.0), [
    "Klasik Görüntü İşleme (Sobel, Canny, LBP + SVM): Işık değişimlerine ve yüzey pürüzlülüğüne duyarlıdır, elle öznitelik çıkarımı gerektirir.",
    "Sıfırdan Eğitilen Sığ CNN Modelleri: 1.800 görüntülük veri setlerinde benzer dokular arasında aşırı öğrenmeye (overfitting) yatkındır.",
    "Transfer Learning (ResNet, MobileNet): Önceden eğitilmiş filtreler sayesinde küçük ve orta ölçekli endüstriyel verilerde yüksek başarı sağlar.",
    "Grad-CAM Görselleştirme: Modelin tahmin yaparken görüntünün hangi bölgesine baktığını ısı haritasıyla doğrular."
], font_size=17)


s4 = prs.slides.add_slide(blank_layout)
setup_slide(s4, "3. Kendi Çözümümüz: Mimari Seçim Gerekçesi", "Neden CNN ve Transfer Learning tercih edildi?", 4)

add_notes_list(s4, Inches(0.65), Inches(1.6), Inches(11.8), Inches(5.0), [
    "Metal yüzeylerdeki çizik ve kılcal çatlaklar yerel kenar ve doku örüntüleri içerir; evrişim filtreleri bu yapıları konumdan bağımsız yakalar.",
    "Model 1 — CustomCNN: Transfer öğrenmenin katkısını kıyaslamak için sıfırdan kurulan 4 bloklu temel CNN modeli.",
    "Model 2 — MobileNetV2: Düşük parametre sayısı ile hızlı çıkarım yapabilen hafif transfer learning modeli.",
    "Model 3 — ResNet-18 + Grad-CAM: Artık bağlantılar (skip connections) ile gradyan kaybını önleyen ve ısı haritası üreten ana model."
], font_size=17)


s5 = prs.slides.add_slide(blank_layout)
setup_slide(s5, "3. Kendi Çözümümüz: Model Yapısı ve Eğitim Ayarları", "Kullanılan katmanlar ve hiperparametreler", 5)

add_notes_list(s5, Inches(0.65), Inches(1.6), Inches(6.0), Inches(5.0), [
    "CustomCNN: 4 × [Conv2d(3×3) + BatchNorm + ReLU + MaxPool] → AdaptiveAvgPool → Dropout(0.4) → Linear.",
    "MobileNetV2 & ResNet-18: Son sınıflandırma katmanları 6 kusur sınıfına göre güncellendi.",
    "Grad-CAM: ResNet-18'in son evrişim katmanı (layer4) üzerinden gradyan ağırlıklı ısı haritası çıkarıldı."
], font_size=16)

tbl = s5.shapes.add_table(7, 2, Inches(6.9), Inches(1.65), Inches(5.75), Inches(4.6)).table
tbl.columns[0].width = Inches(2.55)
tbl.columns[1].width = Inches(3.2)
params = [
    ("Hiperparametre", "Değer"),
    ("Kayıp Fonksiyonu", "Cross-Entropy Loss"),
    ("Optimizer", "AdamW (weight_decay=1e-4)"),
    ("Öğrenme Oranı", "CustomCNN: 1e-3 | TL: 3e-4"),
    ("LR Scheduler", "ReduceLROnPlateau (patience=3)"),
    ("Batch Size / Epoch", "32 / 15"),
    ("Donanım", "Apple M2 (PyTorch MPS)")
]
for r_idx, (k, v) in enumerate(params):
    for c_idx, val in enumerate([k, v]):
        cell = tbl.cell(r_idx, c_idx)
        cell.text = val
        p = cell.text_frame.paragraphs[0]
        p.font.size = Pt(14)
        if r_idx == 0:
            cell.fill.solid()
            cell.fill.fore_color.rgb = NAVY
            p.font.bold = True
            p.font.color.rgb = WHITE
        else:
            cell.fill.solid()
            cell.fill.fore_color.rgb = WHITE if r_idx % 2 == 1 else RGBColor(240, 244, 249)
            p.font.color.rgb = DARK_GRAY


s6 = prs.slides.add_slide(blank_layout)
setup_slide(s6, "3. Kendi Çözümümüz: Grad-CAM ile Odak Analizi", "Modelin karar verdiği bölgelerin görselleştirilmesi", 6)

add_notes_list(s6, Inches(0.65), Inches(1.6), Inches(6.2), Inches(5.0), [
    "Sadece sınıf etiketi üretmek yerine modelin görüntünün neresine odaklandığını kontrol etmek için Grad-CAM kullanıldı.",
    "Son evrişim katmanındaki öznitelik haritalarının hedef sınıfa göre gradyanları alınarak önem haritası hesaplandı.",
    "Kırmızı bölgeler modelin kusur tespiti yaparken en yüksek ağırlık verdiği alanları göstermektedir."
], font_size=16)

all_ss = sorted(glob.glob(os.path.expanduser("~/Desktop/Ekran Resmi*.png")), key=os.path.getmtime)
ui_ss = [p for p in all_ss if "15.52" in p or "15.53" in p or "15.47" in p]
if not ui_ss and len(all_ss) >= 3:
    ui_ss = all_ss[-4:-2]

if ui_ss:
    s6.shapes.add_picture(ui_ss[-1], Inches(7.1), Inches(1.8), width=Inches(5.55))


s7 = prs.slides.add_slide(blank_layout)
setup_slide(s7, "4. Elde Edilen Sonuçlar: Model Karşılaştırması", "Test seti (270 görüntü) performans metrikleri ve eğitim grafikleri", 7)

res_tbl = s7.shapes.add_table(4, 5, Inches(0.6), Inches(1.6), Inches(5.85), Inches(2.4)).table
headers = ["Model", "Accuracy", "Precision", "Recall", "F1-Score"]
rows_data = [
    ["CustomCNN", "%95.19", "%95.75", "%95.19", "%95.25"],
    ["MobileNetV2", "%99.63", "%99.64", "%99.63", "%99.63"],
    ["ResNet-18", "%100.00", "%100.00", "%100.00", "%100.00"]
]
for c, h in enumerate(headers):
    cell = res_tbl.cell(0, c)
    cell.text = h
    cell.fill.solid()
    cell.fill.fore_color.rgb = NAVY
    p = cell.text_frame.paragraphs[0]
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = WHITE

for r, row in enumerate(rows_data, start=1):
    for c, val in enumerate(row):
        cell = res_tbl.cell(r, c)
        cell.text = val
        cell.fill.solid()
        cell.fill.fore_color.rgb = RGBColor(232, 246, 237) if r == 3 else WHITE
        p = cell.text_frame.paragraphs[0]
        p.font.size = Pt(13)
        p.font.bold = (r == 3)
        p.font.color.rgb = HIGHLIGHT_GREEN if r == 3 else DARK_GRAY

add_notes_list(s7, Inches(0.6), Inches(4.3), Inches(5.85), Inches(2.5), [
    "Transfer learning modelleri sıfırdan eğitilen CNN'e göre çok daha hızlı yakınsadı.",
    "ResNet-18 test kümesindeki 270 görüntünün tamamını doğru sınıflandırdı."
], font_size=14)

if Path("results/plots/training_curves.png").exists():
    s7.shapes.add_picture("results/plots/training_curves.png", Inches(6.6), Inches(1.6), width=Inches(6.1))


s8 = prs.slides.add_slide(blank_layout)
setup_slide(s8, "4. Elde Edilen Sonuçlar: Karmaşıklık Matrisleri ve Hata Analizi", "Modellerin sınıf bazlı tahmin dağılımları", 8)

if Path("results/plots/confusion_matrices.png").exists():
    s8.shapes.add_picture("results/plots/confusion_matrices.png", Inches(0.65), Inches(1.45), width=Inches(12.0))

add_notes_list(s8, Inches(0.65), Inches(5.1), Inches(12.0), Inches(1.8), [
    "CustomCNN (257/270): Dokusal olarak benzeyen Crazing ve Rolled-in Scale sınıfları arasında toplam 13 hata yaptı.",
    "ResNet-18 (270/270): Artık bağlantılar sayesinde ince doku farklarını ayırt ederek hatasız sonuç verdi."
], font_size=14)


s9 = prs.slides.add_slide(blank_layout)
setup_slide(s9, "5. Demo / Uygulama: Kalite Kontrol Arayüzü", "Streamlit tabanlı test ve görselleştirme ekranı", 9)

if len(ui_ss) >= 2:
    s9.shapes.add_picture(ui_ss[0], Inches(0.6), Inches(1.55), width=Inches(5.9))
    s9.shapes.add_picture(ui_ss[1], Inches(6.8), Inches(1.55), width=Inches(5.9))
elif len(ui_ss) == 1:
    s9.shapes.add_picture(ui_ss[0], Inches(3.3), Inches(1.5), width=Inches(6.7))

add_notes_list(s9, Inches(0.65), Inches(5.35), Inches(12.0), Inches(1.6), [
    "Kullanıcı test klasöründen örnek seçebilmekte veya dışarıdan görüntü yükleyebilmektedir.",
    "Ekranda tespit edilen kusur sınıfı, Softmax olasılıkları ve Grad-CAM ısı haritası anlık gösterilmektedir."
], font_size=14)


s10 = prs.slides.add_slide(blank_layout)
setup_slide(s10, "5. Sonuç ve Gelecek Çalışmalar", "Proje özeti ve canlı uygulama gösterimi", 10)

add_notes_list(s10, Inches(0.65), Inches(1.65), Inches(11.8), Inches(4.5), [
    "NEU veri seti üzerinde CustomCNN (%95.19), MobileNetV2 (%99.63) ve ResNet-18 (%100.00) karşılaştırmalı olarak eğitildi.",
    "Grad-CAM entegrasyonu ile modelin tahmin kararları görsel olarak doğrulandı.",
    "Gelecek çalışma olarak aynı yüzeyde birden fazla kusurun konumunu kutulamak için YOLOv8 tabanlı nesne tespiti planlanmaktadır.",
    "Kod ve dokümantasyon: github.com/furkan-dinc/bil485-metal-surface-defect-detection"
], font_size=16)

out_file = Path("docs/BIL485_Sunum_Furkan_Dinc.pptx")
prs.save(out_file)
print("Sunum kaydedildi:", out_file.resolve())