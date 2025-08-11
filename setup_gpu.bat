@echo off
chcp 65001 >nul
echo 🚀 DeepSex TRPG System GPU 快速設置腳本
echo ================================================
echo.

echo 🔍 檢查 Python 環境...
python --version
if %errorlevel% neq 0 (
    echo ❌ Python 未安裝或不在 PATH 中
    echo 請先安裝 Python 3.8+ 並添加到 PATH
    pause
    exit /b 1
)

echo.
echo 🔍 檢查 CUDA 環境...
nvidia-smi
if %errorlevel% neq 0 (
    echo ❌ NVIDIA GPU 驅動未安裝或 CUDA 不可用
    echo 請先安裝 NVIDIA 驅動和 CUDA Toolkit
    echo 參考: https://developer.nvidia.com/cuda-downloads
    pause
    exit /b 1
)

echo.
echo ✅ CUDA 環境檢查通過
echo.

echo 🐍 安裝/更新 PyTorch GPU 版本...
echo 請選擇您的 CUDA 版本:
echo 1. CUDA 11.8
echo 2. CUDA 12.1  
echo 3. CUDA 12.4
echo 4. 跳過 (已安裝)
echo.
set /p choice="請輸入選擇 (1-4): "

if "%choice%"=="1" (
    echo 安裝 CUDA 11.8 版本的 PyTorch...
    pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118 --force-reinstall
) else if "%choice%"=="2" (
    echo 安裝 CUDA 12.1 版本的 PyTorch...
    pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121 --force-reinstall
) else if "%choice%"=="3" (
    echo 安裝 CUDA 12.4 版本的 PyTorch...
    pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu124 --force-reinstall
) else (
    echo 跳過 PyTorch 安裝
)

echo.
echo 🦙 安裝 llama-cpp-python GPU 版本...
echo 注意: 這可能需要幾分鐘時間...
pip install llama-cpp-python --force-reinstall --index-url https://jllllll.github.io/llama-cpp-python-cuBLAS-wheels/AVX2/cu118

echo.
echo 🔧 安裝其他依賴...
pip install -r requirements.txt

echo.
echo ✅ 安裝完成！
echo.
echo 🧪 運行 GPU 測試...
python test_gpu.py

echo.
echo 🎯 下一步:
echo 1. 如果測試通過，運行 'python gpu_config.py' 進行配置
echo 2. 啟動應用: 'python run.py'
echo 3. 參考 'GPU_SETUP.md' 獲取詳細說明
echo.
pause
