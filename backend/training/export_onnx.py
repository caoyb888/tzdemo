"""导出 ONNX 模型并验证推理速度与 PyTorch 结果一致性。"""

# backend/training/export_onnx.py

import os
import time

import numpy as np
import onnxruntime as ort
import torch
import timm

# ---- 配置 ----
PTH_PATH  = "backend/models/ignition_best.pth"
ONNX_PATH = "backend/models/ignition_efficientnet.onnx"

os.makedirs("backend/models", exist_ok=True)

# ---- 加载 checkpoint ----
ckpt = torch.load(PTH_PATH, map_location="cpu", weights_only=False)
# 支持裸 state_dict 和 Day 7 保存的带元信息 dict 两种格式
if isinstance(ckpt, dict) and "state_dict" in ckpt:
    state_dict  = ckpt["state_dict"]
    num_classes = ckpt.get("num_classes", 4)
    model_name  = ckpt.get("model_name", "efficientnet_b0")
    classes     = ckpt.get("classes", [])
else:
    state_dict  = ckpt
    num_classes = 4
    model_name  = "efficientnet_b0"
    classes     = []

print(f"模型: {model_name} | 类别数: {num_classes} | 类别: {classes}")

model = timm.create_model(model_name, pretrained=False, num_classes=num_classes)
model.load_state_dict(state_dict)
model.eval()

# ---- 导出 ONNX ----
dummy = torch.randn(1, 3, 224, 224)
with torch.no_grad():
    torch.onnx.export(
        model, dummy, ONNX_PATH,
        input_names=["input"],
        output_names=["output"],
        dynamic_axes={"input": {0: "batch"}},
        opset_version=12,           # opset 12 对 EfficientNet BN/Swish 兼容性更好
        do_constant_folding=True,
    )
size_mb = os.path.getsize(ONNX_PATH) / 1024 / 1024
print(f"\nONNX 导出完成: {ONNX_PATH}  ({size_mb:.1f} MB)")

# ---- 推理速度验证 ----
sess = ort.InferenceSession(ONNX_PATH, providers=["CPUExecutionProvider"])
inp  = np.random.randn(1, 3, 224, 224).astype(np.float32)

print("\n--- 推理速度验证 ---")
for _ in range(5):   # 预热
    sess.run(None, {"input": inp})

N  = 50
t0 = time.perf_counter()
for _ in range(N):
    sess.run(None, {"input": inp})
avg_ms = (time.perf_counter() - t0) / N * 1000
print(f"CPU 推理延迟（均值/{N}次）: {avg_ms:.1f} ms")
print(f"状态: {'✓ 达标' if avg_ms < 500 else '✗ 超过500ms，建议换 MobileNetV3'}")

# ---- ONNX 与 PyTorch 结果一致性验证 ----
print("\n--- PyTorch vs ONNX 一致性验证（10 组随机输入）---")
max_diff = 0.0
all_match = True
for i in range(10):
    x_np  = np.random.randn(1, 3, 224, 224).astype(np.float32)
    x_pt  = torch.from_numpy(x_np)

    with torch.no_grad():
        pt_out = model(x_pt).numpy()

    onnx_out = sess.run(None, {"input": x_np})[0]

    diff = float(np.abs(pt_out - onnx_out).max())
    max_diff = max(max_diff, diff)

    pt_cls   = int(pt_out.argmax())
    onnx_cls = int(onnx_out.argmax())
    match    = pt_cls == onnx_cls
    if not match:
        all_match = False
    print(f"  样本 {i+1:02d}: PyTorch={classes[pt_cls] if classes else pt_cls}  "
          f"ONNX={classes[onnx_cls] if classes else onnx_cls}  "
          f"最大误差={diff:.2e}  {'✓' if match else '✗ 不一致'}")

print(f"\n最大数值误差: {max_diff:.2e}  (< 1e-4 为正常浮点精度)")
print(f"分类结果一致: {'✓ 全部一致' if all_match else '✗ 存在不一致，请检查导出配置'}")

# ---- 汇总 ----
print("\n" + "=" * 50)
print("Day 8 交付物验收：")
print(f"  {'✓' if os.path.exists(ONNX_PATH) else '✗'} ignition_efficientnet.onnx 已生成")
print(f"  {'✓' if avg_ms < 500 else '✗'} CPU 推理延迟 {avg_ms:.1f}ms < 500ms")
print(f"  {'✓' if all_match else '✗'} ONNX 与 PyTorch 分类结果一致")
