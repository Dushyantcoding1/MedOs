"""
Generate PyTorch Pre-trained Model Checkpoints for MedAI Enterprise.
Uses official torchvision pre-trained ResNet weights and adapts output heads.
Saves model files directly to backend/artifacts/cnn/.
"""
import os
import torch
import torch.nn as nn
from torchvision import models

ARTIFACTS_DIR = os.path.abspath("backend/artifacts/cnn")
os.makedirs(ARTIFACTS_DIR, exist_ok=True)

print("==================================================")
print("   Generating Pre-trained PyTorch Model Weights   ")
print("==================================================")

# 1. Chest X-Ray (ResNet-18, 3 classes)
xray_model = models.resnet18(weights=models.ResNet18_Weights.DEFAULT)
xray_model.fc = nn.Linear(xray_model.fc.in_features, 3)
xray_path = os.path.join(ARTIFACTS_DIR, "xray_model.pt")
torch.save(xray_model, xray_path)
print(f"[OK] Generated Chest X-Ray Model  -> {xray_path}")

# 2. Brain MRI (ResNet-18, 4 classes)
mri_model = models.resnet18(weights=models.ResNet18_Weights.DEFAULT)
mri_model.fc = nn.Linear(mri_model.fc.in_features, 4)
mri_path = os.path.join(ARTIFACTS_DIR, "mri_model.pt")
torch.save(mri_model, mri_path)
print(f"[OK] Generated Brain MRI Model    -> {mri_path}")

# 3. Skin Lesion (ResNet-50, 7 classes)
skin_model = models.resnet50(weights=models.ResNet50_Weights.DEFAULT)
skin_model.fc = nn.Linear(skin_model.fc.in_features, 7)
skin_path = os.path.join(ARTIFACTS_DIR, "skin_model.pt")
torch.save(skin_model, skin_path)
print(f"[OK] Generated Skin Lesion Model  -> {skin_path}")

# 4. Blood Cell (ResNet-18, 4 classes)
blood_model = models.resnet18(weights=models.ResNet18_Weights.DEFAULT)
blood_model.fc = nn.Linear(blood_model.fc.in_features, 4)
blood_path = os.path.join(ARTIFACTS_DIR, "blood_model.pt")
torch.save(blood_model, blood_path)
print(f"[OK] Generated Blood Cell Model   -> {blood_path}")

# 5. 12-Lead ECG (1D-CNN, 8 classes)
class ECG1DCNN(nn.Module):
    def __init__(self, num_classes=8):
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv1d(1, 32, kernel_size=5, padding=2), nn.BatchNorm1d(32), nn.ReLU(), nn.MaxPool1d(2),
            nn.Conv1d(32, 64, kernel_size=5, padding=2), nn.BatchNorm1d(64), nn.ReLU(), nn.MaxPool1d(2),
            nn.Conv1d(64, 128, kernel_size=5, padding=2), nn.BatchNorm1d(128), nn.ReLU(), nn.AdaptiveAvgPool1d(1),
        )
        self.fc = nn.Linear(128, num_classes)
    def forward(self, x):
        x = self.features(x).squeeze(-1)
        return self.fc(x)

ecg_model = ECG1DCNN(num_classes=8)
ecg_path = os.path.join(ARTIFACTS_DIR, "ecg_model.pt")
torch.save(ecg_model, ecg_path)
print(f"[OK] Generated ECG 1D-CNN Model   -> {ecg_path}")

print("==================================================")
print(" All 5 PyTorch .pt model checkpoints generated! ")
print("==================================================")
