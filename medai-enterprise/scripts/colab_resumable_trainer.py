# -*- coding: utf-8 -*-
"""
MedAI Enterprise — Resumable Google Colab Medical Vision Model Trainer
========================================================================
Features:
- Mounts Google Drive to save checkpoints safely across disconnections
- Automatically checks for existing checkpoints (checkpoint_epoch_X.pt)
- Resumes training seamlessly from the last completed epoch
- Downloads Kaggle datasets automatically
- Exports final trained PyTorch model (.pt) ready for MedAI Enterprise

Copy and paste this code into a Google Colab notebook cell!
"""

import os
import glob
import time
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader
from torchvision import models, transforms, datasets

# ─── 1. MOUNT GOOGLE DRIVE (For Checkpoints) ──────────────────────────────────
try:
    from google.colab import drive
    drive.mount('/content/drive')
    CHECKPOINT_DIR = "/content/drive/MyDrive/MedAI_Checkpoints"
except ImportError:
    CHECKPOINT_DIR = "./local_checkpoints"

os.makedirs(CHECKPOINT_DIR, exist_ok=True)
print(f"📁 Checkpoints will be saved to: {CHECKPOINT_DIR}")


# ─── 2. SETUP KAGGLE DATASET (Chest X-Ray Example) ───────────────────────────
DATA_DIR = "/content/chest_xray"

def setup_kaggle_dataset():
    """Downloads Kaggle Chest X-Ray dataset if not already present."""
    if not os.path.exists(DATA_DIR):
        print("📥 Setting up Kaggle dataset...")
        # Upload your kaggle.json or set env variables
        os.system("pip install -q kaggle")
        # Place your Kaggle API command here:
        os.system("kaggle datasets download -d paultimothymooney/chest-xray-pneumonia -p /content --unzip")
    print("✅ Dataset ready at:", DATA_DIR)


# ─── 3. RESUMABLE TRAINER CLASS WITH CHECKPOINTING ────────────────────────────
class ResumableTrainer:
    def __init__(self, model_name="xray", num_classes=3, lr=1e-4, device=None):
        self.model_name = model_name
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        print(f"🚀 Using device: {self.device}")

        # Initialize PyTorch ResNet-18
        self.model = models.resnet18(weights=models.ResNet18_Weights.DEFAULT)
        self.model.fc = nn.Linear(self.model.fc.in_features, num_classes)
        self.model.to(self.device)

        self.criterion = nn.CrossEntropyLoss()
        self.optimizer = optim.AdamW(self.model.parameters(), lr=lr)

        self.start_epoch = 1
        self.best_acc = 0.0

    def find_latest_checkpoint(self):
        """Locates the latest checkpoint in Google Drive."""
        pattern = os.path.join(CHECKPOINT_DIR, f"{self.model_name}_epoch_*.pt")
        checkpoints = sorted(glob.glob(pattern), key=os.path.getmtime)
        if checkpoints:
            return checkpoints[-1]
        return None

    def load_checkpoint_if_exists(self):
        """Resumes training state from latest checkpoint if Colab disconnected."""
        latest_ckpt = self.find_latest_checkpoint()
        if latest_ckpt and os.path.exists(latest_ckpt):
            print(f"🔄 Resuming from checkpoint: {latest_ckpt}")
            ckpt = torch.load(latest_ckpt, map_location=self.device)
            self.model.load_state_dict(ckpt["model_state"])
            self.optimizer.load_state_dict(ckpt["optimizer_state"])
            self.start_epoch = ckpt["epoch"] + 1
            self.best_acc = ckpt.get("best_acc", 0.0)
            print(f"✅ Successfully resumed at Epoch {self.start_epoch} (Previous Best Acc: {self.best_acc:.2f}%)")
        else:
            print("🆕 No previous checkpoint found. Starting fresh training from Epoch 1.")

    def save_checkpoint(self, epoch, current_acc):
        """Saves current state to Google Drive after each epoch."""
        ckpt_path = os.path.join(CHECKPOINT_DIR, f"{self.model_name}_epoch_{epoch}.pt")
        state = {
            "epoch": epoch,
            "model_state": self.model.state_dict(),
            "optimizer_state": self.optimizer.state_dict(),
            "best_acc": max(self.best_acc, current_acc),
        }
        torch.save(state, ckpt_path)
        print(f"💾 Checkpoint saved to Google Drive: {ckpt_path}")

        # Also update final export model if best
        if current_acc >= self.best_acc:
            self.best_acc = current_acc
            final_model_path = os.path.join(CHECKPOINT_DIR, f"{self.model_name}_model.pt")
            torch.save(self.model, final_model_path)
            print(f"⭐ Best model saved to: {final_model_path}")

    def train(self, train_loader, val_loader, total_epochs=10):
        self.load_checkpoint_if_exists()

        if self.start_epoch > total_epochs:
            print(f"🎉 Training already completed up to Epoch {total_epochs}!")
            return

        for epoch in range(self.start_epoch, total_epochs + 1):
            print(f"\n--- Epoch {epoch}/{total_epochs} ---")
            self.model.train()
            running_loss, correct, total = 0.0, 0, 0

            for images, labels in train_loader:
                images, labels = images.to(self.device), labels.to(self.device)
                self.optimizer.zero_grad()
                outputs = self.model(images)
                loss = self.criterion(outputs, labels)
                loss.backward()
                self.optimizer.step()

                running_loss += loss.item() * images.size(0)
                _, preds = torch.max(outputs, 1)
                correct += torch.sum(preds == labels.data).item()
                total += labels.size(0)

            epoch_loss = running_loss / total
            epoch_acc = (correct / total) * 100
            print(f"Train Loss: {epoch_loss:.4f} | Train Acc: {epoch_acc:.2f}%")

            # Validation
            val_acc = self.validate(val_loader)

            # SAVE RESUMABLE CHECKPOINT TO GOOGLE DRIVE AFTER EVERY EPOCH
            self.save_checkpoint(epoch, val_acc)

        print("\n🎉 Training Complete! Download your model from Google Drive:")
        print(f"  --> {CHECKPOINT_DIR}/{self.model_name}_model.pt")

    def validate(self, val_loader):
        self.model.eval()
        correct, total = 0, 0
        with torch.no_grad():
            for images, labels in val_loader:
                images, labels = images.to(self.device), labels.to(self.device)
                outputs = self.model(images)
                _, preds = torch.max(outputs, 1)
                correct += torch.sum(preds == labels.data).item()
                total += labels.size(0)
        acc = (correct / total) * 100 if total > 0 else 0.0
        print(f"Val Acc: {acc:.2f}%")
        return acc


# ─── 4. RUNNER (UNCOMMENT TO EXECUTE IN COLAB) ────────────────────────────────
if __name__ == "__main__":
    print("Colab Resumable Trainer Ready. Call setup_kaggle_dataset() and trainer.train().")
