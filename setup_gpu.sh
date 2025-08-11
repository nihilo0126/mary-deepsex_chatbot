#!/bin/bash

# DeepSex TRPG System GPU 快速設置腳本
# 適用於 Linux 和 macOS

echo "🚀 DeepSex TRPG System GPU 快速設置腳本"
echo "================================================"
echo

# 檢查 Python 環境
echo "🔍 檢查 Python 環境..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 未安裝"
    echo "請先安裝 Python 3.8+"
    exit 1
fi

python3 --version
echo

# 檢查 CUDA 環境 (僅 Linux)
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    echo "🔍 檢查 CUDA 環境..."
    if ! command -v nvidia-smi &> /dev/null; then
        echo "❌ NVIDIA GPU 驅動未安裝或 CUDA 不可用"
        echo "請先安裝 NVIDIA 驅動和 CUDA Toolkit"
        echo "參考: https://developer.nvidia.com/cuda-downloads"
        exit 1
    fi
    
    nvidia-smi
    echo
    echo "✅ CUDA 環境檢查通過"
    echo
fi

# 檢查 pip
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 未安裝"
    echo "請先安裝 pip3"
    exit 1
fi

# 安裝/更新 PyTorch GPU 版本
echo "🐍 安裝/更新 PyTorch GPU 版本..."
echo "請選擇您的 CUDA 版本:"
echo "1. CUDA 11.8"
echo "2. CUDA 12.1"
echo "3. CUDA 12.4"
echo "4. 跳過 (已安裝)"
echo
read -p "請輸入選擇 (1-4): " choice

case $choice in
    1)
        echo "安裝 CUDA 11.8 版本的 PyTorch..."
        pip3 install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118 --force-reinstall
        ;;
    2)
        echo "安裝 CUDA 12.1 版本的 PyTorch..."
        pip3 install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121 --force-reinstall
        ;;
    3)
        echo "安裝 CUDA 12.4 版本的 PyTorch..."
        pip3 install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu124 --force-reinstall
        ;;
    4)
        echo "跳過 PyTorch 安裝"
        ;;
    *)
        echo "無效選擇，跳過 PyTorch 安裝"
        ;;
esac

echo
echo "🦙 安裝 llama-cpp-python GPU 版本..."
echo "注意: 這可能需要幾分鐘時間..."

# 根據作業系統選擇安裝方法
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    # Linux: 使用預編譯的 wheel
    pip3 install llama-cpp-python --force-reinstall --index-url https://jllllll.github.io/llama-cpp-python-cuBLAS-wheels/AVX2/cu118
else
    # macOS: 從源碼編譯
    echo "macOS 系統，從源碼編譯 llama-cpp-python..."
    export CMAKE_ARGS="-DLLAMA_METAL=on"
    export FORCE_CMAKE=1
    pip3 install llama-cpp-python --force-reinstall
fi

echo
echo "🔧 安裝其他依賴..."
pip3 install -r requirements.txt

echo
echo "✅ 安裝完成！"
echo

# 運行 GPU 測試
echo "🧪 運行 GPU 測試..."
python3 test_gpu.py

echo
echo "🎯 下一步:"
echo "1. 如果測試通過，運行 'python3 gpu_config.py' 進行配置"
echo "2. 啟動應用: 'python3 run.py'"
echo "3. 參考 'GPU_SETUP.md' 獲取詳細說明"
echo

# 設置執行權限
chmod +x gpu_config.py
chmod +x test_gpu.py
chmod +x run.py

echo "✅ 腳本執行權限已設置"
echo
