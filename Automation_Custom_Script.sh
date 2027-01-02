set -e
usermod -aG docker dietpi
mkdir /var/lib/dietpi/dietpi-autostart
install -o dietpi -g dietpi -m 755 /dev/stdin /var/lib/dietpi/dietpi-autostart/custom.sh << 'EOF'
#!/bin/sh -e
if pgrep llama-swap; then pkill llama-swap; fi
docker ps -q | xargs -r docker stop
eval "$(/home/linuxbrew/.linuxbrew/bin/brew shellenv)"
if brew update && brew outdated && brew upgrade -y; then brew cleanup -s --prune=all & fi
mountpoint -q /mnt/gguf || sudo mount --mkdir -o ro /dev/mmcblk1p2 /mnt/gguf
llama-swap --config /home/dietpi/.config/llama-swap.yaml
EOF
sudo -i -u dietpi sh -e << 'EOF'
NONINTERACTIVE=1 bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
eval "$(/home/linuxbrew/.linuxbrew/bin/brew shellenv)"
brew tap mostlygeek/llama-swap
brew trust mostlygeek/llama-swap
brew install llama-swap
mkdir ~/.config
EOF
su - dietpi -c "cat > ~/llama.env" << 'EOF'
LLAMA_ARG_UI=0
LLAMA_ARG_CTX_CHECKPOINTS=0
LLAMA_ARG_CTX_SIZE=524288
LLAMA_ARG_BATCH=512
LLAMA_ARG_UBATCH=128
LLAMA_ARG_THREADS=4
LLAMA_ARG_TEMPERATURE=1.0
LLAMA_ARG_TOP_K=0
LLAMA_ARG_TOP_P=1.0
LLAMA_ARG_MIN_P=0.0
LLAMA_ARG_CACHE_RAM=0
LLAMA_ARG_CACHE_TYPE_K=q8_0
LLAMA_ARG_CACHE_TYPE_V=q4_0
LLAMA_ARG_SPEC_DRAFT_CACHE_TYPE_K=q8_0
LLAMA_ARG_SPEC_DRAFT_CACHE_TYPE_V=q4_0
LLAMA_ARG_SPEC_DRAFT_N_MAX=2
EOF
su - dietpi -c "cat > ~/.config/llama-swap.yaml" << 'EOF'
globalTTL: 0
healthCheckTimeout: 1000
sendLoadingState: true
logToStdout: "both"
macros:
  llama: >
    docker run --rm --name ${MODEL_ID} --env-file /home/dietpi/llama.env -v /mnt/gguf:/gguf:ro -p ${PORT}:8080
    ghcr.io/ggml-org/llama.cpp:server --cpu-range 4-7 --cpu-strict 1
  stop: docker stop ${MODEL_ID}
models:
  update:
    cmd: sh /var/lib/dietpi/dietpi-autostart/custom.sh ${PORT}
    checkEndpoint: "none"
  qwen4-35b-a3b:
    cmd: >
      ${llama} --spec-type draft-mtp,ngram-mod
      --model /gguf/nokeepai/Qwen4-35B-A3B-Unbound-GGUF/IQ4_XS/Qwen4-35B-A3B-Unbound-IQ4_XS-00001-of-00002.gguf
      --mmproj /gguf/nokeepai/Qwen4-35B-A3B-Unbound-GGUF/mmproj-Q8_0.gguf
    cmdStop: ${stop}
  inkling-2-mini:
    cmd: >
      ${llama} --spec-type draft-dspark,ngram-mod
      --model /gguf/QuaintDrawer/Inkling-2-Mini-Unbound-v3.1-IQ4_XS-GGUF/Inkling-2-Mini-Unbound-v3.1-IQ4_XS.gguf
      --mmproj /gguf/nokeepai/Inkling-2-Mini-Unbound-GGUF/mmproj-Inkling-2-Mini-Q8_0.gguf
      --model-draft /gguf/unsloth/Inkling-2-Mini-GGUF/dspark-Inkling-2-Mini-Q8_0.gguf
    cmdStop: ${stop}
EOF
