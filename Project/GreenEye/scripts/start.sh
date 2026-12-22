#!/bin/bash
# GreenEye 一键启动
cd "$(dirname "$0")/.." || exit 1
PID_FILE="/tmp/greeneye.pid"
PORT=8765

# 检测可用的虚拟环境
if [ -d ".venv11/bin" ]; then
    PYTHON=".venv11/bin/python3"
elif [ -d ".venv/bin" ]; then
    PYTHON=".venv/bin/python3"
else
    PYTHON="python3"
fi

# 如果已有进程则先汇报
if [ -f "$PID_FILE" ]; then
    OLD_PID=$(cat "$PID_FILE")
    if kill -0 "$OLD_PID" 2>/dev/null; then
        echo "GreenEye is already running → http://localhost:$PORT"
        IP=$(ifconfig en0 2>/dev/null | grep 'inet ' | awk '{print $2}')
        [ -n "$IP" ] && echo "LAN access → http://$IP:$PORT"
        exit 0
    fi
fi

# 检查数据库
if [ ! -f "greeneye_stats.db" ]; then
    echo "First launch, initializing statistics database..."
fi

# 启动
nohup "$PYTHON" -m uvicorn server:app --host 0.0.0.0 --port $PORT > /tmp/greeneye.log 2>&1 &
echo $! > "$PID_FILE"
echo "GreenEye starting (first launch loads model ~25s, please wait)..."
sleep 4
echo "Server startup requested → http://localhost:$PORT"
IP=$(ifconfig en0 2>/dev/null | grep 'inet ' | awk '{print $2}')
[ -n "$IP" ] && echo "Mobile access → http://$IP:$PORT"
