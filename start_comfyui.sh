#!/bin/bash
set -e

echo "📌 wait for 2️⃣ minutes"

# 1️⃣ Clone custom nodes directly into sandbox using GNU Parallel
echo "📌 Cloning custom_nodes ⬇️"
cd /root/sandbox/custom_nodes

cat <<'EOF' | parallel -j32 "git clone --depth=1 {} >/dev/null 2>&1 || true"
#copy-paste the list of custom node git URLs here
https://github.com/crystian/ComfyUI-Crystools
# likewaise add more URLs, one per line  
# remember to delete all these comments before running the script
EOF

echo "📌 All custom_nodes cloned successfully ✅"

# 2️⃣ Tell ComfyUI to load nodes from sandbox
export COMFYUI_CUSTOM_NODES_PATH="/root/sandbox/custom_nodes"

# 3️⃣ Launch ComfyUI
echo "🚀 Starting ComfyUI..."
cd /root/workspace/ComfyUI

python main.py --listen 0.0.0.0 --port 8188 --temp-directory /root/sandbox/comfy_temp --output-directory /root/sandbox/comfy_output
