"""数据集格式验证脚本：确认抽帧结果符合训练要求。"""

# backend/training/check_dataset.py

import cv2
from pathlib import Path

DATASET_DIR = "backend/dataset/train"
REQUIRED_CLASSES = ["L1_normal", "L2_weak", "L3_under", "L4_uneven"]
MIN_SAMPLES = 20  # 15秒视频放宽到20张（原计划30张）

print("=" * 50)
print("数据集格式验证")
print("=" * 50)

errors: list[str] = []
warnings: list[str] = []
total = 0

for cls in REQUIRED_CLASSES:
    cls_dir = Path(DATASET_DIR) / cls
    if not cls_dir.exists():
        errors.append(f"缺少文件夹: {cls}/")
        continue

    images = list(cls_dir.glob("*.jpg")) + list(cls_dir.glob("*.png"))
    count = len(images)
    total += count

    # 抽查第一张图片能否正常读取
    if images:
        img = cv2.imread(str(images[0]))
        if img is None:
            errors.append(f"{cls}: 图片损坏，无法读取")
        else:
            h, w = img.shape[:2]
            if h < 50 or w < 50:
                warnings.append(f"{cls}: 图片分辨率过低 ({w}x{h})")

    # 数量检查
    flag = "✓" if count >= MIN_SAMPLES else "✗"
    note = "" if count >= MIN_SAMPLES else f"← 建议至少{MIN_SAMPLES}张"
    print(f"  {flag} {cls:15s}: {count:3d} 张  {note}")

    if count == 0:
        warnings.append(f"{cls} 无图片（可能缺对应视频，可跳过）")
    elif count < MIN_SAMPLES:
        warnings.append(f"{cls} 仅 {count} 张，建议补充")

# 验证 ImageFolder 格式
print(f"\n总计: {total} 张图片，{len(REQUIRED_CLASSES)} 个类别")

if errors:
    print("\n[错误] 以下问题必须修复才能训练：")
    for e in errors:
        print(f"  - {e}")
elif warnings:
    print("\n[提示] 以下问题不影响训练，但可能影响效果：")
    for w in warnings:
        print(f"  - {w}")
    print("\n数据集格式正确，可以进行训练（带上述注意事项）。")
else:
    print("\n数据集验证通过，可以开始 Day 7 训练。")
