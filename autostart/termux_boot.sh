#!/data/data/com.termux/files/usr/bin/bash
# ─────────────────────────────────────────────────────────────────────────────
# Termux:Boot Auto-Start Script for Rejoin Tool v4.0 Ultra
# Đặt tại: ~/.termux/boot/start-rejoin.sh
# Tự động chạy khi Android khởi động (yêu cầu cài app Termux:Boot từ F-Droid)
# ─────────────────────────────────────────────────────────────────────────────

TERMUX_PREFIX="/data/data/com.termux/files/usr"
TERMUX_HOME="/data/data/com.termux/files/home"
RJ_DIR="$TERMUX_HOME/rejoin_tool"

export PATH="$TERMUX_PREFIX/bin:$PATH"
export TERM="xterm-256color"
export TMPDIR="$TERMUX_PREFIX/tmp"
export LD_LIBRARY_PATH="$TERMUX_PREFIX/lib"

# Giữ wake-lock để CPU không bị Android đưa vào Deep Sleep khi tắt màn hình
termux-wake-lock 2>/dev/null || true

# Chờ hệ thống khởi tạo mạng và dịch vụ
sleep 15

# Khởi động Rejoin Daemon kèm Web Panel
if [ -f "$RJ_DIR/rejoin" ]; then
    "$RJ_DIR/rejoin" daemon start --web > "$TERMUX_HOME/boot_rejoin.log" 2>&1
fi
