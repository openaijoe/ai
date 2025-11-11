import modal, os, textwrap, time, threading

app = modal.App("All-In-One-ComfyUI")
vol = modal.Volume.from_name("workspace", create_if_missing=True)

def auto_sync_to_volume():
    """Auto-sync ephemeral outputs to volume every 1 minute"""
    while True:
        time.sleep(60)  # 1 minute
        os.system("rsync -av --update /root/sandbox/comfy_output/ /root/workspace/ComfyUI/output/")
        vol.commit()
        print("🔄 Auto-synced outputs to volume")

def install_comfyui():
    # 1. Clone ComfyUI
    print("Cloning ComfyUI...⬇️")
    os.system("cd /root/workspace && git clone https://github.com/comfyanonymous/ComfyUI")
    
    # 2. Clone ComfyUI Manager  
    print("Installing ComfyUI Manager...⬇️")
    os.system("cd /root/workspace/ComfyUI/custom_nodes && git clone https://github.com/Comfy-Org/ComfyUI-Manager")

    # 3. Clone Custom Nodes { parallel method }
    print("Cloning Custom_nodes...⬇️")
    os.system(textwrap.dedent("""
        cd /root/workspace/ComfyUI/custom_nodes && \
        cat <<'EOF' | parallel -j32 "git clone --depth=1 {} || true"
        https://github.com/crystian/ComfyUI-Crystools
        https://github.com/Kosinkadink/ComfyUI-VideoHelperSuite
        https://github.com/rgthree/rgthree-comfy
        https://github.com/Fannovel16/ComfyUI-Frame-Interpolation
        https://github.com/cubiq/ComfyUI_essentials
        ## add more custom nodes here if needed and make sure each URL is in a new line
        ## example:
        ## https://github.com/example/example-custom-node  
        ## rwemove all comments before running the script 
        EOF
    """))
    
    # 5. Downloading ComfyUI Model {Hf Transfer Method}
    print("Downloading diffusion models...⬇️")
    os.system(
        'python hf.py '
        '--url "https://huggingface.co/Comfy-Org/Wan_2.2_ComfyUI_Repackaged/resolve/main/split_files/diffusion_models/wan2.2_t2v_low_noise_14B_fp8_scaled.safetensors" '
        '--url "https://huggingface.co/Comfy-Org/Wan_2.2_ComfyUI_Repackaged/resolve/main/split_files/diffusion_models/wan2.2_t2v_high_noise_14B_fp8_scaled.safetensors" ' #add more --url "" if needed
        '--url "https://huggingface.co/starnixce/Wan2.2_Pro/resolve/main/wan2.2_i2v_high_noise_14B_fp8_scaled.safetensors" ' #add more --url "" if needed
        '--url "https://huggingface.co/starnixce/Wan2.2_Pro/resolve/main/wan2.2_i2v_low_noise_14B_fp8_scaled.safetensors" ' #add more --url "" if needed
        '--dir /root/workspace/ComfyUI/models/diffusion_models'
    )
    print("Downloading vae...⬇️")
    os.system(
        'python hf.py '
        '--url "https://huggingface.co/starnixce/Wan2.2_Pro/resolve/main/wan_2.1_vae.safetensors" '
        '--url "" ' #add more --url "" if needed
        '--dir /root/workspace/ComfyUI/models/vae'
    )
    print("Downloading text_encoders...⬇️")
    os.system(
        'python hf.py '
        '--url "https://huggingface.co/Comfy-Org/Wan_2.1_ComfyUI_repackaged/resolve/main/split_files/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors" '
        '--url "" ' #add more --url "" if needed
        '--dir /root/workspace/ComfyUI/models/text_encoders'
    )
    print("Downloading diffusion loras ...⬇️")
    os.system(
        'python hf.py '
        '--url "https://huggingface.co/Kijai/WanVideo_comfy/resolve/main/Lightx2v/lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensor" '
        '--url "https://huggingface.co/starnixce/Wan2.2_Pro/resolve/main/wan2.2_i2v_lightx2v_4steps_lora_v1_high_noise.safetensors" ' #add more --url "" if needed
        '--url "https://huggingface.co/starnixce/Wan2.2_Pro/resolve/main/wan2.2_i2v_lightx2v_4steps_lora_v1_low_noise.safetensors" ' #add more --url "" if needed
        '--url "https://huggingface.co/allyourtech/instagirl/resolve/main/Instagirlv2.5-HIGH.safetensors" ' #add more --url "" if needed
        '--url "https://huggingface.co/allyourtech/instagirl/resolve/main/Instagirlv2.5-LOW.safetensors" ' #add more --url "" if needed
        '--dir /root/workspace/ComfyUI/models/loras'
    )
    
    # 6. Install ComfyUI Deps
    print("Installing all dependencies (ComfyUI + Manager + custom_nodes)...⬇️")
    os.system("""
    uv pip install --system -r /root/workspace/ComfyUI/requirements.txt && \
    uv pip install --system -r /root/workspace/ComfyUI/custom_nodes/ComfyUI-Manager/requirements.txt && \
    python /root/workspace/ComfyUI/custom_nodes/ComfyUI-Manager/cm-cli.py restore-dependencies
    """)
    print("ComfyUI Installation Complete...✅")
    
def install_code_server():
    print("Installing code server...⬇️")
    # Configure JupyterLab
    os.system("mkdir -p /root/.jupyter/lab/user-settings/@jupyterlab/apputils-extension")
    os.system('echo \'{"theme": "JupyterLab Dark"}\' > /root/.jupyter/lab/user-settings/@jupyterlab/apputils-extension/themes.jupyterlab-settings')

    # Recreate banner
    os.system("""cat > /root/.bash_motd << 'EOF'
_________                 _____            ____ ___.___ 
\_   ___ \  ____   ______/ ____\__.__.    |    |   \   |
/    \  \/ /  _ \ /     \   __<   |  |    |    |   /   |
\     \___(  <_> )  Y Y  \  |  \___  |    |    |  /|   |
 \______  /\____/|__|_|  /__|  / ____|____|______/ |___|
        \/             \/      \/   /_____/             

📌 Commands to use:
• To run ComfyUI: ./start_comfyui.sh

EOF""")

    os.system("""cat > /root/.bashrc << 'EOF'
cat /root/.bash_motd 2>/dev/null
cd /root/workspace
EOF""")

    os.system("""cat > /root/.profile << 'EOF'
[ -n "$PS1" ] && exec bash
EOF""")
         
base_image = (
    # LAYER#1 PULL DEBIAN OS WITH PYTHON 3.11
    modal.Image.debian_slim(python_version="3.11")
    
    # LAYER#2 INSTALL REQUIRED  APP 
    .apt_install(
        #core dependencies
        "bash", "ffmpeg","git", "wget", "curl", "lsof", "unzip", "parallel", "rsync", "dos2unix",
        #OpenCV dependencies  
        "libgl1", "libglib2.0-0", "libsm6", "libxext6", "libxrender-dev", "libgomp1",
    )
    # LAYER#3 INSTALL REQUIRED PYTHON PACKAGE
    .uv_pip_install(
        #core python packages
        "torch==2.4.0", "torchvision", "torchaudio", "xformers",
        #other python packages
        "huggingface-hub", "hf-transfer", "jupyterlab", "notebook", "ipykernel", "opencv-python==4.7.0.72", "gdown",    
    )
    # LAYER#3.5 MOUNT ENTIRE LOCAL DIRECTORY (includes hf.py and everything else)
    .add_local_file("hf.py", remote_path="/root/hf.py", copy=True)
    .add_local_file("start_comfyui.sh", remote_path="/root/start_comfyui.sh", copy=True)
    # LAYER#3.8 
    .run_commands(
    "dos2unix /root/start_comfyui.sh",
    "chmod +x /root/start_comfyui.sh"
    )
    # LAYER#4 INSTALL COMFYUI
    .run_function(
        install_comfyui,
        volumes={"/root/workspace": vol},
    )
    # LAYER#5 INSTALL CODE SERVER & CLAUDFLARED
    .run_function(
        install_code_server,
    )
    #NOTE: ADD NEW FUNCTION HERE (LAST LAYER) SO THE IMAGE WOULDN'T REBUILD FROM FIRST
)

@app.function(
    image=base_image,
    timeout=24*3600, 
    gpu="L40S",
    ephemeral_disk=524288,
    volumes={"/root/workspace": vol},
)

def run():
    # Create sandbox directories on ephemeral disk
    os.makedirs("/root/sandbox/comfy_temp", exist_ok=True)
    os.makedirs("/root/sandbox/comfy_output", exist_ok=True)
    os.makedirs("/root/sandbox/custom_nodes", exist_ok=True)
    
    # copy startup scripts into workspace after mount
    os.system("cp /root/start_comfyui.sh /root/workspace/start_comfyui.sh")
    
    sync_thread = threading.Thread(target=auto_sync_to_volume, daemon=True)
    sync_thread.start()
    print("✅ Auto-sync to volume enabled (every 1 minute)")
    time.sleep(1) 

    # ===================== MODAL NOTEBOOK TUNNEL ======================
    print("ComfyUI Setup is Completed...✅")
    print("ComfyUI is ready to launch...🚀")
    
    # Start Jupyter FIRST (so logs don't cover our links)
    os.system("jupyter lab --ip=0.0.0.0 --port=5000 --no-browser --allow-root --NotebookApp.token='' --NotebookApp.password='' &")
    time.sleep(5)  # Wait for Jupyter logs to finish
    
    print("\n📌 ComfyUI is ready! Start it manually when needed:")
    
    # MODAL NATIVE TUNNELING 
    print("\n" + "="*60)
    print("🚀 MODAL TUNNELING ACTIVE")
    print("="*60)
    with modal.forward(8188) as comfy_tunnel, modal.forward(8888) as jupyter_tunnel:
        print(f"\n📌 ComfyUI:     {comfy_tunnel.url}")
        print(f"\n📌 Jupyter:     {jupyter_tunnel.url}")
        print("\n✅ Services ready! Press Ctrl+C in terminal to stop.")
        print("="*60 + "\n")
        # Keep the tunnels alive
        try:
            import signal
            signal.pause()
        except KeyboardInterrupt:
            print("\n👋 Shutting down gracefully...")
    # ===================== MODAL NOTEBOOK TUNNEL ======================
