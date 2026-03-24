"""EfficientNet-B0 迁移学习训练脚本（烧结点火等级分类）。"""

# backend/training/train_efficientnet.py

import os
import torch
import torchvision.transforms as T
from torchvision.datasets import ImageFolder
from torch.utils.data import DataLoader, Subset
import timm

# ---- 配置 ----
DATA_DIR   = "backend/dataset/train"
MODEL_NAME = "efficientnet_b0"
EPOCHS     = 30
BATCH_SIZE = 16
LR         = 1e-4
SAVE_PATH  = "backend/models/ignition_best.pth"
VAL_RATIO  = 0.2
SEED       = 42

os.makedirs("backend/models", exist_ok=True)
torch.manual_seed(SEED)

# ---- 数据增强 ----
train_tf = T.Compose([
    T.Resize((224, 224)),
    T.RandomHorizontalFlip(),
    T.ColorJitter(brightness=0.35, contrast=0.35, saturation=0.25),
    T.RandomRotation(10),
    T.GaussianBlur(3, sigma=(0.1, 1.5)),
    T.ToTensor(),
    T.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
])
val_tf = T.Compose([
    T.Resize((224, 224)),
    T.ToTensor(),
    T.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
])

# ---- 数据集分割 ----
# 用两个独立 ImageFolder 实例避免 random_split 共享 transform 的问题
# is_valid_file 过滤空类别（如 L3_under 目前无样本）
full_ref  = ImageFolder(DATA_DIR, allow_empty=True)  # 仅用于获取索引，allow_empty 支持空类别目录
num_total = len(full_ref)
n_val     = max(int(num_total * VAL_RATIO), len(full_ref.classes))
n_train   = num_total - n_val

indices = torch.randperm(num_total).tolist()
train_idx = indices[:n_train]
val_idx   = indices[n_train:]

train_full = ImageFolder(DATA_DIR, transform=train_tf, allow_empty=True)
val_full   = ImageFolder(DATA_DIR, transform=val_tf,   allow_empty=True)

train_ds = Subset(train_full, train_idx)
val_ds   = Subset(val_full,   val_idx)

num_classes = len(full_ref.classes)
print(f"检测到 {num_classes} 个类别: {full_ref.classes}")
print(f"类别映射: {full_ref.class_to_idx}")

train_loader = DataLoader(train_ds, batch_size=BATCH_SIZE, shuffle=True,  num_workers=2, pin_memory=False)
val_loader   = DataLoader(val_ds,   batch_size=BATCH_SIZE, shuffle=False, num_workers=2, pin_memory=False)

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print(f"设备: {device} | 训练集: {n_train} | 验证集: {n_val}")

# ---- 模型 ----
model = timm.create_model(MODEL_NAME, pretrained=True, num_classes=num_classes)

# 冻结前 3/4 参数，只微调后段和分类头
params = list(model.parameters())
for p in params[:int(len(params) * 0.75)]:
    p.requires_grad = False

model     = model.to(device)
optimizer = torch.optim.Adam(
    filter(lambda p: p.requires_grad, model.parameters()), lr=LR
)
scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=EPOCHS)
criterion = torch.nn.CrossEntropyLoss()

# ---- 训练循环 ----
best_val_acc = 0.0
for epoch in range(EPOCHS):
    model.train()
    loss_sum, correct, total = 0.0, 0, 0
    for imgs, labels in train_loader:
        imgs, labels = imgs.to(device), labels.to(device)
        optimizer.zero_grad()
        out  = model(imgs)
        loss = criterion(out, labels)
        loss.backward()
        optimizer.step()
        loss_sum += loss.item()
        correct  += (out.argmax(1) == labels).sum().item()
        total    += labels.size(0)

    model.eval()
    val_correct, val_total = 0, 0
    with torch.no_grad():
        for imgs, labels in val_loader:
            imgs, labels = imgs.to(device), labels.to(device)
            val_correct += (model(imgs).argmax(1) == labels).sum().item()
            val_total   += labels.size(0)

    val_acc = val_correct / val_total if val_total > 0 else 0.0
    print(
        f"Epoch {epoch+1:02d}/{EPOCHS} | "
        f"Loss {loss_sum/len(train_loader):.4f} | "
        f"Train {correct/total:.3f} | Val {val_acc:.3f}"
    )

    if val_acc > best_val_acc:
        best_val_acc = val_acc
        torch.save(
            {
                "state_dict":   model.state_dict(),
                "classes":      full_ref.classes,
                "class_to_idx": full_ref.class_to_idx,
                "num_classes":  num_classes,
                "model_name":   MODEL_NAME,
            },
            SAVE_PATH,
        )
        print(f"  → 保存最优模型 (val={val_acc:.3f})")

    scheduler.step()

print(f"\n训练完成，最优验证准确率: {best_val_acc:.3f}")
if best_val_acc < 0.75:
    print("⚠ 准确率不达标，建议：1) 补充样本 2) 启用 HSV 规则兜底")
else:
    print("✓ 准确率达标，可进行 Day 8 ONNX 导出")
