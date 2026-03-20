#!/bin/bash
# start_demo.sh — 烧结看火 Demo 一键启动脚本

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "=============================="
echo " 烧结看火 Demo 启动中..."
echo "=============================="

# 检查 tmux
if ! command -v tmux &>/dev/null; then
  echo "[错误] 请先安装 tmux: sudo apt install tmux"
  exit 1
fi

# 检查虚拟环境
if [ ! -f "$SCRIPT_DIR/.venv/bin/activate" ]; then
  echo "[错误] Python 虚拟环境不存在，请先运行环境准备步骤"
  exit 1
fi

SESSION="sintering-demo"

# 关闭已有 session
tmux kill-session -t "$SESSION" 2>/dev/null || true

# 新建 session：左窗格跑后端
tmux new-session -d -s "$SESSION" -x 220 -y 50

tmux send-keys -t "$SESSION" \
  "cd '$SCRIPT_DIR/backend' && source '../.venv/bin/activate' && \
   uvicorn main:app --host 0.0.0.0 --port 8000" Enter

# 等待后端就绪
echo "等待后端启动..."
for i in $(seq 1 10); do
  sleep 1
  if curl -sf http://localhost:8000/api/health &>/dev/null; then
    echo "  后端已就绪"
    break
  fi
  if [ "$i" -eq 10 ]; then
    echo "[警告] 后端启动超时，请检查日志: tmux attach -t $SESSION"
  fi
done

# 右窗格跑前端预览
tmux split-window -t "$SESSION" -h
tmux send-keys -t "$SESSION" \
  "cd '$SCRIPT_DIR/frontend' && pnpm preview --host --port 5173" Enter

LOCAL_IP=$(hostname -I | awk '{print $1}')

echo ""
echo "══════════════════════════════════════"
echo "  后端 API:  http://localhost:8000/docs"
echo "  演示地址:  http://${LOCAL_IP}:5173"
echo "══════════════════════════════════════"
echo ""
echo "场景切换命令示例："
echo "  curl -X POST http://localhost:8000/api/scenario \\"
echo "    -H 'Content-Type: application/json' \\"
echo "    -d '{\"scenario\":\"under\"}'"
echo ""
echo "查看日志: tmux attach -t $SESSION"
echo "停止演示: tmux kill-session -t $SESSION"
