"""抽帧脚本：15秒短视频专用版，高密度采样 + 感知哈希去重。"""

# backend/training/prepare_dataset.py

import cv2
from pathlib import Path


def phash(img, size: int = 8) -> int:
    """感知哈希：把图片缩成 8x8 灰度，计算哈希值用于相似度比较。"""
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    small = cv2.resize(gray, (size, size))
    mean = small.mean()
    return sum(1 << i for i, v in enumerate(small.flatten()) if v > mean)


def hamming(h1: int, h2: int) -> int:
    """汉明距离：两个哈希值有多少位不同，越小越相似。"""
    return bin(h1 ^ h2).count('1')


def extract_frames(
    video_path: str,
    label: str,
    output_dir: str,
    max_frames: int = 50,
    sim_threshold: int = 5,
) -> int:
    """
    从视频抽帧，自动过滤相似帧。

    Args:
        video_path: 视频文件路径
        label: 类别标签，也是输出子目录名
        output_dir: 输出根目录
        max_frames: 最多保存帧数
        sim_threshold: 汉明距离阈值，低于此值视为重复帧跳过
                       5 = 只过滤几乎完全一样的帧（推荐）
                       10 = 过滤更多相似帧（样本更多样，但数量更少）

    Returns:
        实际保存的帧数
    """
    save_dir = Path(output_dir) / label
    save_dir.mkdir(parents=True, exist_ok=True)

    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        print(f"  [错误] 无法打开视频: {video_path}")
        return 0

    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    duration = total_frames / fps if fps > 0 else 0
    print(f"  视频信息: {total_frames} 帧 / {fps:.1f}fps / 时长 {duration:.1f}s")

    saved = 0
    last_hashes: list[int] = []  # 最近几帧的哈希，用于去重（滑动窗口）

    while cap.isOpened() and saved < max_frames:
        ret, frame = cap.read()
        if not ret:
            break

        h = phash(frame)

        # 与最近保存的帧比较，过滤重复
        is_dup = any(hamming(h, prev) < sim_threshold for prev in last_hashes)
        if is_dup:
            continue

        # 裁剪 ROI：去掉画面边缘黑边/水印区域，保留中心 80%
        height, width = frame.shape[:2]
        top = int(height * 0.10)
        bottom = int(height * 0.90)
        left = int(width * 0.10)
        right = int(width * 0.90)
        roi = frame[top:bottom, left:right]

        save_path = save_dir / f"frame_{saved:04d}.jpg"
        cv2.imwrite(str(save_path), roi, [cv2.IMWRITE_JPEG_QUALITY, 95])
        saved += 1

        # 记录最近10帧哈希（滑动窗口）
        last_hashes.append(h)
        if len(last_hashes) > 10:
            last_hashes.pop(0)

    cap.release()
    return saved


if __name__ == "__main__":
    # ── 配置：你有哪些视频就填哪些 ──────────────────────────────
    VIDEO_DIR = "backend/videos"
    OUTPUT_DIR = "backend/dataset/train"

    scenarios = {
        "L1_normal": "normal.mp4",
        "L2_weak":   "weak.mp4",
        "L3_under":  "under.mp4",
        "L4_uneven": "uneven.mp4",
    }
    # ──────────────────────────────────────────────────────────────

    print("=" * 50)
    print("开始抽帧，15秒短视频模式（高密度采样 + 去重）")
    print("=" * 50)

    results: dict[str, int] = {}
    for label, filename in scenarios.items():
        video_path = Path(VIDEO_DIR) / filename
        if not video_path.exists():
            print(f"\n[跳过] {label}: 文件不存在 ({video_path})")
            results[label] = 0
            continue

        print(f"\n处理 {label} ← {filename}")
        count = extract_frames(str(video_path), label, OUTPUT_DIR)
        results[label] = count
        print(f"  已保存: {count} 张")

    # ── 统计报告 ─────────────────────────────────────────────────
    print("\n" + "=" * 50)
    print("抽帧完成，数据集统计：")
    print("=" * 50)
    all_ok = True
    for label, count in results.items():
        status = "✓" if count >= 30 else f"✗ 不足30张（当前{count}张）"
        print(f"  {label:15s}: {count:3d} 张   {status}")
        if count < 30:
            all_ok = False

    print()
    if all_ok:
        print("全部达标，可以进行 Day 7 训练。")
    else:
        print("部分类别不足30张，建议：")
        print("  1. 检查视频是否完整（时长是否真有15秒）")
        print("  2. 适当调低 sim_threshold（当前=5，可改为3）让更多帧通过去重")
        print("  3. 不足的类别可以先用现有帧训练，验收标准放宽到 ≥ 65%")
