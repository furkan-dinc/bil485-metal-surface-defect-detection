import os
import time
import copy
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix, classification_report
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader
from torchvision import datasets, transforms, models

torch.manual_seed(42)
np.random.seed(42)

if torch.backends.mps.is_available():
    DEVICE = torch.device("mps")
elif torch.cuda.is_available():
    DEVICE = torch.device("cuda")
else:
    DEVICE = torch.device("cpu")

print(f"Kullanılan donanım hızlandırıcı: {DEVICE}")

DATA_DIR = Path("data/processed")
MODELS_DIR = Path("models")
PLOTS_DIR = Path("results/plots")
MODELS_DIR.mkdir(parents=True, exist_ok=True)
PLOTS_DIR.mkdir(parents=True, exist_ok=True)

BATCH_SIZE = 32
EPOCHS = 15
IMG_SIZE = 224

data_transforms = {
    "train": transforms.Compose([
        transforms.Resize((IMG_SIZE, IMG_SIZE)),
        transforms.RandomHorizontalFlip(p=0.5),
        transforms.RandomVerticalFlip(p=0.5),
        transforms.RandomRotation(15),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
    ]),
    "val": transforms.Compose([
        transforms.Resize((IMG_SIZE, IMG_SIZE)),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
    ]),
    "test": transforms.Compose([
        transforms.Resize((IMG_SIZE, IMG_SIZE)),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
    ]),
}

image_datasets = {x: datasets.ImageFolder(DATA_DIR / x, data_transforms[x]) for x in ["train", "val", "test"]}
dataloaders = {
    x: DataLoader(image_datasets[x], batch_size=BATCH_SIZE, shuffle=(x == "train"), num_workers=0)
    for x in ["train", "val", "test"]
}
CLASS_NAMES = image_datasets["train"].classes
NUM_CLASSES = len(CLASS_NAMES)


class CustomCNN(nn.Module):
    def __init__(self, num_classes=6):
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(3, 32, kernel_size=3, padding=1),
            nn.BatchNorm2d(32),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2, 2),
            nn.Conv2d(32, 64, kernel_size=3, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2, 2),
            nn.Conv2d(64, 128, kernel_size=3, padding=1),
            nn.BatchNorm2d(128),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2, 2),
            nn.Conv2d(128, 256, kernel_size=3, padding=1),
            nn.BatchNorm2d(256),
            nn.ReLU(inplace=True),
            nn.AdaptiveAvgPool2d((1, 1))
        )
        self.classifier = nn.Sequential(
            nn.Flatten(),
            nn.Dropout(0.4),
            nn.Linear(256, 128),
            nn.ReLU(inplace=True),
            nn.Linear(128, num_classes)
        )

    def forward(self, x):
        x = self.features(x)
        return self.classifier(x)


def build_model(model_name):
    if model_name == "CustomCNN":
        model = CustomCNN(NUM_CLASSES)
        lr = 1e-3
    elif model_name == "MobileNetV2":
        model = models.mobilenet_v2(weights=models.MobileNet_V2_Weights.DEFAULT)
        model.classifier[1] = nn.Linear(model.last_channel, NUM_CLASSES)
        lr = 3e-4
    elif model_name == "ResNet18":
        model = models.resnet18(weights=models.ResNet18_Weights.DEFAULT)
        model.fc = nn.Linear(model.fc.in_features, NUM_CLASSES)
        lr = 3e-4
    else:
        raise ValueError("Bilinmeyen model adı")
    return model.to(DEVICE), lr


def train_model(model_name):
    print(f"\n{'='*50}\nEğitim Başlıyor: {model_name}\n{'='*50}")
    model, lr = build_model(model_name)
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-4)
    scheduler = optim.lr_scheduler.ReduceLROnPlateau(optimizer, mode="min", factor=0.5, patience=3)

    best_model_wts = copy.deepcopy(model.state_dict())
    best_val_acc = 0.0
    history = {"train_loss": [], "val_loss": [], "train_acc": [], "val_acc": []}

    start_time = time.time()
    for epoch in range(EPOCHS):
        for phase in ["train", "val"]:
            if phase == "train":
                model.train()
            else:
                model.eval()

            running_loss = 0.0
            running_corrects = 0

            for inputs, labels in dataloaders[phase]:
                inputs, labels = inputs.to(DEVICE), labels.to(DEVICE)
                optimizer.zero_grad()

                with torch.set_grad_enabled(phase == "train"):
                    outputs = model(inputs)
                    _, preds = torch.max(outputs, 1)
                    loss = criterion(outputs, labels)

                    if phase == "train":
                        loss.backward()
                        optimizer.step()

                running_loss += loss.item() * inputs.size(0)
                running_corrects += torch.sum(preds == labels.data).item()

            epoch_loss = running_loss / len(image_datasets[phase])
            epoch_acc = running_corrects / len(image_datasets[phase])
            history[f"{phase}_loss"].append(epoch_loss)
            history[f"{phase}_acc"].append(epoch_acc)

            if phase == "val":
                scheduler.step(epoch_loss)
                if epoch_acc > best_val_acc:
                    best_val_acc = epoch_acc
                    best_model_wts = copy.deepcopy(model.state_dict())

        print(f"Epoch {epoch+1:02d}/{EPOCHS:02d} | "
              f"Train Loss: {history['train_loss'][-1]:.4f}, Acc: {history['train_acc'][-1]:.4f} | "
              f"Val Loss: {history['val_loss'][-1]:.4f}, Acc: {history['val_acc'][-1]:.4f}")

    elapsed = time.time() - start_time
    print(f"{model_name} tamamlandı ({elapsed:.1f} sn). En iyi Val Acc: {best_val_acc:.4f}")

    model.load_state_dict(best_model_wts)
    torch.save(model.state_dict(), MODELS_DIR / f"{model_name.lower()}.pth")
    return model, history, elapsed


def evaluate_on_test(model):
    model.eval()
    all_preds, all_labels, all_probs = [], [], []
    with torch.no_grad():
        for inputs, labels in dataloaders["test"]:
            inputs = inputs.to(DEVICE)
            outputs = model(inputs)
            probs = torch.softmax(outputs, dim=1)
            _, preds = torch.max(outputs, 1)
            all_preds.extend(preds.cpu().numpy())
            all_labels.extend(labels.numpy())
            all_probs.extend(probs.cpu().numpy())
    return np.array(all_labels), np.array(all_preds), np.array(all_probs)


def plot_training_curves(histories):
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    colors = {"CustomCNN": "#e74c3c", "MobileNetV2": "#2980b9", "ResNet18": "#27ae60"}

    for name, hist in histories.items():
        epochs_range = range(1, EPOCHS + 1)
        axes[0].plot(epochs_range, hist["train_loss"], "--", color=colors[name], alpha=0.6, label=f"{name} Train")
        axes[0].plot(epochs_range, hist["val_loss"], "-", linewidth=2, color=colors[name], label=f"{name} Val")

        axes[1].plot(epochs_range, hist["train_acc"], "--", color=colors[name], alpha=0.6, label=f"{name} Train")
        axes[1].plot(epochs_range, hist["val_acc"], "-", linewidth=2, color=colors[name], label=f"{name} Val")

    axes[0].set_title("Eğitim ve Doğrulama Kaybı (Cross-Entropy Loss)")
    axes[0].set_xlabel("Epoch")
    axes[0].set_ylabel("Loss")
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)

    axes[1].set_title("Eğitim ve Doğrulama Doğruluğu (Accuracy)")
    axes[1].set_xlabel("Epoch")
    axes[1].set_ylabel("Accuracy")
    axes[1].legend()
    axes[1].grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(PLOTS_DIR / "training_curves.png", dpi=300)
    plt.close()


def plot_confusion_matrices(test_results):
    fig, axes = plt.subplots(1, 3, figsize=(18, 5))
    for ax, (name, (y_true, y_pred, _)) in zip(axes, test_results.items()):
        cm = confusion_matrix(y_true, y_pred)
        sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", xticklabels=CLASS_NAMES, yticklabels=CLASS_NAMES, ax=ax, cbar=False)
        acc = accuracy_score(y_true, y_pred)
        ax.set_title(f"{name}\nTest Accuracy: %{acc*100:.2f}")
        ax.set_xlabel("Tahmin Edilen")
        ax.set_ylabel("Gerçek Sınıf")
        ax.tick_params(axis="x", rotation=35)

    plt.tight_layout()
    plt.savefig(PLOTS_DIR / "confusion_matrices.png", dpi=300)
    plt.close()


def save_error_analysis(y_true, y_pred, y_probs, model_name="ResNet18"):
    mis_idx = np.where(y_true != y_pred)[0]
    print(f"\n[{model_name}] Test setinde toplam {len(mis_idx)} / {len(y_true)} hatalı tahmin tespit edildi.")
    if len(mis_idx) == 0:
        return

    n_show = min(6, len(mis_idx))
    fig, axes = plt.subplots(1, n_show, figsize=(3.2 * n_show, 3.8))
    if n_show == 1:
        axes = [axes]

    mean = np.array([0.485, 0.456, 0.406])
    std = np.array([0.229, 0.224, 0.225])

    for ax, idx in zip(axes, mis_idx[:n_show]):
        img_tensor, _ = image_datasets["test"][idx]
        img = img_tensor.permute(1, 2, 0).numpy() * std + mean
        img = np.clip(img, 0, 1)

        true_cls = CLASS_NAMES[y_true[idx]]
        pred_cls = CLASS_NAMES[y_pred[idx]]
        conf = y_probs[idx][y_pred[idx]] * 100

        ax.imshow(img)
        ax.set_title(f"Gerçek: {true_cls}\nTahmin: {pred_cls} (%{conf:.1f})", fontsize=9, color="darkred")
        ax.axis("off")

    plt.suptitle(f"{model_name} Hata Analizi (Yanlış Sınıflandırılan Test Örnekleri)", fontsize=11)
    plt.tight_layout()
    plt.savefig(PLOTS_DIR / "misclassified_examples.png", dpi=300)
    plt.close()


if __name__ == "__main__":
    model_names = ["CustomCNN", "MobileNetV2", "ResNet18"]
    histories = {}
    test_results = {}
    summary_rows = []

    for name in model_names:
        model, hist, elapsed = train_model(name)
        histories[name] = hist
        y_true, y_pred, y_probs = evaluate_on_test(model)
        test_results[name] = (y_true, y_pred, y_probs)

        acc = accuracy_score(y_true, y_pred)
        prec, rec, f1, _ = precision_recall_fscore_support(y_true, y_pred, average="macro", zero_division=0)
        summary_rows.append({
            "Model": name,
            "Test Accuracy (%)": round(acc * 100, 2),
            "Macro Precision (%)": round(prec * 100, 2),
            "Macro Recall (%)": round(rec * 100, 2),
            "Macro F1-Score (%)": round(f1 * 100, 2),
            "Eğitim Süresi (sn)": round(elapsed, 1)
        })

    df_summary = pd.DataFrame(summary_rows)
    df_summary.to_csv("results/model_comparison.csv", index=False)
    print("\n" + "="*65)
    print("TEST KÜMESİ MODEL KARŞILAŞTIRMA TABLOSU")
    print("="*65)
    print(df_summary.to_string(index=False))

    plot_training_curves(histories)
    plot_confusion_matrices(test_results)

    best_model_name = df_summary.sort_values("Macro F1-Score (%)", ascending=False).iloc[0]["Model"]
    y_true, y_pred, y_probs = test_results[best_model_name]
    save_error_analysis(y_true, y_pred, y_probs, best_model_name)
    print("\nSınıf Bazlı Detaylı Rapor (" + best_model_name + "):")
    print(classification_report(y_true, y_pred, target_names=CLASS_NAMES))