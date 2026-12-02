import os
import cv2
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from torchvision import models, transforms
from PIL import Image
import streamlit as st

st.set_page_config(
    page_title="Metal Yüzey Kusuru Tespiti & Grad-CAM",
    page_icon="🏭",
    layout="wide"
)

if torch.backends.mps.is_available():
    DEVICE = torch.device("mps")
elif torch.cuda.is_available():
    DEVICE = torch.device("cuda")
else:
    DEVICE = torch.device("cpu")

CLASS_NAMES = [
    "crazing",
    "inclusion",
    "patches",
    "pitted_surface",
    "rolled-in_scale",
    "scratches"
]

CLASS_LABELS_TR = {
    "crazing": "Crazing (Kılcal Çatlak / Yarık)",
    "inclusion": "Inclusion (Kalıntı / Yabancı Madde)",
    "patches": "Patches (Lekelenme / Yüzey Yaması)",
    "pitted_surface": "Pitted Surface (Çukurlaşma / Karıncalanma)",
    "rolled-in_scale": "Rolled-in Scale (Hadde Tufalı / Kabuklanma)",
    "scratches": "Scratches (Yüzey Çiziği)"
}

CLASS_DESCRIPTIONS = {
    "crazing": "Yüzeyde ağ şeklinde ince kılcal çatlak yapıları tespit edildi.",
    "inclusion": "Metal matrisi içinde metalik olmayan yabancı kalıntı tespit edildi.",
    "patches": "Yüzeyde bölgesel oksitlenme veya renk/doku bozulması tespit edildi.",
    "pitted_surface": "Yüzeyde yerel mikro çukurlar ve korozyon izleri tespit edildi.",
    "rolled-in_scale": "Haddeleme sırasında yüzeye gömülmüş oksit kabukları tespit edildi.",
    "scratches": "Mekanik sürtünme kaynaklı doğrusal yüzey çizikleri tespit edildi."
}

@st.cache_resource
def load_model():
    model = models.resnet18(weights=None)
    model.fc = nn.Linear(model.fc.in_features, len(CLASS_NAMES))
    model.load_state_dict(torch.load("models/resnet18.pth", map_location=DEVICE))
    model.to(DEVICE)
    model.eval()
    return model

model = load_model()

transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
])

def analyze_image(pil_img):
    pil_img = pil_img.convert("RGB")
    orig_resized = np.array(pil_img.resize((224, 224)))

    gradients = []
    activations = []

    def forward_hook(module, inp, out):
        activations.append(out)

    def backward_hook(module, grad_in, grad_out):
        gradients.append(grad_out[0])

    target_layer = model.layer4[-1]
    fh = target_layer.register_forward_hook(forward_hook)
    bh = target_layer.register_full_backward_hook(backward_hook)

    input_tensor = transform(pil_img).unsqueeze(0).to(DEVICE)
    input_tensor.requires_grad = True

    model.zero_grad()
    output = model(input_tensor)
    probs = F.softmax(output, dim=1)[0]
    pred_idx = torch.argmax(probs).item()
    pred_class = CLASS_NAMES[pred_idx]
    confidence = probs[pred_idx].item() * 100

    score = output[0, pred_idx]
    score.backward()

    fh.remove()
    bh.remove()

    pooled_gradients = torch.mean(gradients[0], dim=[0, 2, 3])
    act = activations[0][0].detach()
    for i in range(act.shape[0]):
        act[i, :, :] *= pooled_gradients[i]

    heatmap = torch.mean(act, dim=0).cpu().numpy()
    heatmap = np.maximum(heatmap, 0)
    if np.max(heatmap) != 0:
        heatmap /= np.max(heatmap)

    heatmap_resized = cv2.resize(heatmap, (224, 224))
    heatmap_uint8 = np.uint8(255 * heatmap_resized)
    heatmap_color = cv2.applyColorMap(heatmap_uint8, cv2.COLORMAP_JET)
    heatmap_color = cv2.cvtColor(heatmap_color, cv2.COLOR_BGR2RGB)
    superimposed = cv2.addWeighted(orig_resized, 0.55, heatmap_color, 0.45, 0)

    return orig_resized, superimposed, pred_class, confidence, probs.detach().cpu().numpy()

# Arayüz Başlığı
st.title("Derin Öğrenme Tabanlı Metal Yüzey Kusuru Tespiti & Grad-CAM")
st.markdown("**BİL485 Derin Öğrenme Projesi** | ResNet-18 Transfer Learning + Görsel Açıklanabilirlik (XAI) Kalite Kontrol Sistemi")
st.divider()

# Sol Menü: Test Setinden Hızlı Seçim veya Dosya Yükleme
st.sidebar.header("Görüntü Seçimi")
source_mode = st.sidebar.radio("Kaynak Seçin:", ["NEU Test Klasöründen Hazır Örnek Seç", "Bilgisayardan Görüntü Yükle"])

selected_pil = None

if source_mode == "NEU Test Klasöründen Hazır Örnek Seç":
    selected_cls = st.sidebar.selectbox("Kusur Sınıfı (Test Seti):", CLASS_NAMES, format_func=lambda x: CLASS_LABELS_TR[x])
    cls_dir = f"data/processed/test/{selected_cls}"
    files = sorted(os.listdir(cls_dir))
    selected_file = st.sidebar.selectbox("Test Görüntüsü:", files)
    selected_pil = Image.open(os.path.join(cls_dir, selected_file))
else:
    uploaded = st.sidebar.file_uploader("Metal yüzey görüntüsü yükleyin (.jpg, .png, .bmp)", type=["jpg", "jpeg", "png", "bmp"])
    if uploaded is not None:
        selected_pil = Image.open(uploaded)

if selected_pil is not None:
    orig_img, gradcam_img, pred_class, conf, all_probs = analyze_image(selected_pil)

    st.error(f"**KALİTE KONTROL KARARI: RED (KUSURLU YÜZEY)** — Tespit Edilen Sınıf: **{CLASS_LABELS_TR[pred_class]}** (**%{conf:.2f}** Güven)")
    st.info(f"**Teknik Analiz:** {CLASS_DESCRIPTIONS[pred_class]}")

    col1, col2, col3 = st.columns([1, 1, 1.3])
    with col1:
        st.subheader("1. Orijinal Metal Yüzeyi")
        st.image(orig_img, use_container_width=True)
    with col2:
        st.subheader("2. Grad-CAM Kusur Odak Haritası")
        st.image(gradcam_img, use_container_width=True)
    with col3:
        st.subheader("3. Softmax Güven Dağılımı")
        for idx, cls in enumerate(CLASS_NAMES):
            prob_val = float(all_probs[idx])
            st.write(f"**{CLASS_LABELS_TR[cls]}**: %{prob_val*100:.2f}")
            st.progress(prob_val)