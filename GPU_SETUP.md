# 🚀 DeepSex TRPG System GPU 加速配置指南

## 📋 目錄
- [系統要求](#系統要求)
- [CUDA 安裝](#cuda-安裝)
- [PyTorch GPU 版本安裝](#pytorch-gpu-版本安裝)
- [llama-cpp-python GPU 版本安裝](#llama-cpp-python-gpu-版本安裝)
- [GPU 配置](#gpu-配置)
- [性能優化](#性能優化)
- [故障排除](#故障排除)

## 🖥️ 系統要求

### 硬體要求
- **GPU**: NVIDIA GPU (建議 RTX 3060 或更高)
- **VRAM**: 最少 4GB，建議 8GB+
- **RAM**: 最少 16GB，建議 32GB+
- **存儲**: 最少 10GB 可用空間

### 軟體要求
- **作業系統**: Windows 10/11, Linux, macOS
- **Python**: 3.8 或更高版本
- **CUDA**: 11.8 或更高版本
- **cuDNN**: 對應 CUDA 版本

## 🔧 CUDA 安裝

### Windows
1. 下載 [NVIDIA CUDA Toolkit](https://developer.nvidia.com/cuda-downloads)
2. 選擇對應的 Windows 版本和 CUDA 版本
3. 安裝時選擇「自定義安裝」，確保安裝以下組件：
   - CUDA
   - cuDNN
   - Visual Studio 整合
4. 重啟電腦

### Linux
```bash
# Ubuntu/Debian
wget https://developer.download.nvidia.com/compute/cuda/repos/ubuntu2204/x86_64/cuda-ubuntu2204.pin
sudo mv cuda-ubuntu2204.pin /etc/apt/preferences.d/cuda-repository-pin-600
sudo apt-key adv --fetch-keys https://developer.download.nvidia.com/compute/cuda/repos/ubuntu2204/x86_64/3bf863cc.pub
sudo add-apt-repository "deb https://developer.download.nvidia.com/compute/cuda/repos/ubuntu2204/x86_64/ /"
sudo apt update
sudo apt install cuda
```

### 驗證 CUDA 安裝
```bash
# 檢查 CUDA 版本
nvcc --version

# 檢查 GPU 狀態
nvidia-smi
```

## 🐍 PyTorch GPU 版本安裝

### 使用 pip 安裝
```bash
# CUDA 11.8
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# CUDA 12.1
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121

# CUDA 12.4
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu124
```

### 驗證 PyTorch GPU 支持
```python
import torch
print(f"PyTorch 版本: {torch.__version__}")
print(f"CUDA 可用: {torch.cuda.is_available()}")
print(f"CUDA 版本: {torch.version.cuda}")
print(f"GPU 數量: {torch.cuda.device_count()}")
if torch.cuda.is_available():
    print(f"當前 GPU: {torch.cuda.get_device_name(0)}")
```

## 🦙 llama-cpp-python GPU 版本安裝

### 方法 1: 使用預編譯版本
```bash
# 安裝 CUDA 支持的版本
pip install llama-cpp-python --force-reinstall --index-url https://jllllll.github.io/llama-cpp-python-cuBLAS-wheels/AVX2/cu118
```

### 方法 2: 從源碼編譯
```bash
# 克隆倉庫
git clone https://github.com/abetlen/llama-cpp-python.git
cd llama-cpp-python

# 設置編譯環境變量
set CMAKE_ARGS="-DLLAMA_CUBLAS=on"
set FORCE_CMAKE=1

# 安裝
pip install .
```

### 驗證 llama-cpp-python GPU 支持
```python
from llama_cpp import Llama

# 創建測試模型
llm = Llama(
    model_path="models/Tifa-DeepsexV2-7b-0218-Q8.gguf",
    n_gpu_layers=1,  # 使用 1 層 GPU 測試
    n_ctx=512,
    verbose=True
)

# 測試推理
response = llm("Hello", max_tokens=10)
print(response)
```

## ⚙️ GPU 配置

### 環境變量配置
創建 `.env` 文件或在系統中設置以下環境變量：

```bash
# GPU 加速配置
LLAMA_GPU_LAYERS=35          # GPU 層數 (0=CPU, 15-35=GPU)
LLAMA_CONTEXT_LENGTH=4096    # 上下文長度
LLAMA_THREADS=4              # CPU 執行緒數
LLAMA_BATCH_SIZE=1024        # 批次大小

# CUDA 配置
CUDA_VISIBLE_DEVICES=0       # 使用的 GPU 設備
```

### 使用配置工具
```bash
# 運行 GPU 配置工具
python gpu_config.py
```

### 配置參數說明

#### GPU 層數 (LLAMA_GPU_LAYERS)
- **0**: 純 CPU 模式
- **15**: 4GB GPU (GTX 1650 等)
- **25**: 6GB GPU (RTX 3060 等)
- **35**: 8GB+ GPU (RTX 3070, 4060 Ti 等)

#### 批次大小 (LLAMA_BATCH_SIZE)
- **CPU 模式**: 256-512
- **GPU 模式**: 512-2048
- **高內存 GPU**: 1024-4096

#### 上下文長度 (LLAMA_CONTEXT_LENGTH)
- **短對話**: 2048
- **標準對話**: 4096
- **長對話**: 8192
- **超長對話**: 16384

## 🚀 性能優化

### 根據 GPU 內存優化
```python
# 自動檢測 GPU 內存並優化配置
gpu_memory_gb = torch.cuda.get_device_properties(0).total_memory / (1024**3)

if gpu_memory_gb >= 12:
    config = {
        'n_gpu_layers': 35,
        'n_ctx': 8192,
        'n_batch': 2048
    }
elif gpu_memory_gb >= 8:
    config = {
        'n_gpu_layers': 35,
        'n_ctx': 4096,
        'n_batch': 1024
    }
elif gpu_memory_gb >= 6:
    config = {
        'n_gpu_layers': 25,
        'n_ctx': 4096,
        'n_batch': 512
    }
else:
    config = {
        'n_gpu_layers': 15,
        'n_ctx': 2048,
        'n_batch': 256
    }
```

### 多 GPU 支持
```bash
# 使用多個 GPU
CUDA_VISIBLE_DEVICES=0,1

# 在代碼中指定 GPU
import torch
torch.cuda.set_device(0)  # 使用第一個 GPU
```

## 🔍 故障排除

### 常見問題

#### 1. CUDA 版本不匹配
```bash
# 錯誤: CUDA version mismatch
# 解決: 重新安裝對應版本的 PyTorch
pip uninstall torch torchvision torchaudio
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

#### 2. GPU 內存不足
```bash
# 錯誤: CUDA out of memory
# 解決: 減少批次大小或 GPU 層數
LLAMA_BATCH_SIZE=256
LLAMA_GPU_LAYERS=15
```

#### 3. llama-cpp-python 編譯失敗
```bash
# 錯誤: CMake configuration failed
# 解決: 安裝必要的編譯工具
# Windows: Visual Studio Build Tools
# Linux: build-essential, cmake
```

#### 4. 模型載入失敗
```bash
# 錯誤: Failed to load model
# 解決: 檢查模型文件路徑和權限
# 確保模型文件存在且可讀
```

### 性能監控
```bash
# 監控 GPU 使用率
nvidia-smi -l 1

# 監控 GPU 內存
watch -n 1 nvidia-smi

# 使用 Python 監控
import torch
print(f"GPU 內存使用: {torch.cuda.memory_allocated(0) / 1024**3:.2f} GB")
print(f"GPU 內存緩存: {torch.cuda.memory_reserved(0) / 1024**3:.2f} GB")
```

## 📊 性能基準測試

### 測試腳本
```python
import time
from llama_cpp import Llama

def benchmark_model(model_path, n_gpu_layers=0, n_ctx=4096):
    """模型性能基準測試"""
    
    # 載入模型
    start_time = time.time()
    llm = Llama(
        model_path=model_path,
        n_gpu_layers=n_gpu_layers,
        n_ctx=n_ctx,
        verbose=False
    )
    load_time = time.time() - start_time
    
    # 測試推理速度
    prompt = "請介紹一下你自己，你是什麼樣的AI助手？"
    
    start_time = time.time()
    response = llm(prompt, max_tokens=100)
    inference_time = time.time() - start_time
    
    print(f"模型載入時間: {load_time:.2f} 秒")
    print(f"推理時間: {inference_time:.2f} 秒")
    print(f"回應: {response['choices'][0]['text']}")
    
    return load_time, inference_time

# 測試 CPU 和 GPU 模式
print("=== CPU 模式測試 ===")
cpu_load, cpu_inference = benchmark_model("models/Tifa-DeepsexV2-7b-0218-Q8.gguf", 0)

print("\n=== GPU 模式測試 ===")
gpu_load, gpu_inference = benchmark_model("models/Tifa-DeepsexV2-7b-0218-Q8.gguf", 35)

print(f"\n=== 性能比較 ===")
print(f"載入速度提升: {cpu_load/gpu_load:.2f}x")
print(f"推理速度提升: {cpu_inference/gpu_inference:.2f}x")
```

## 🎯 最佳實踐

1. **根據硬體配置參數**: 不要超過 GPU 內存限制
2. **監控資源使用**: 定期檢查 GPU 溫度和內存使用
3. **批次處理優化**: 適當的批次大小可以提升吞吐量
4. **上下文長度平衡**: 在性能和記憶力之間找到平衡
5. **定期更新驅動**: 保持 NVIDIA 驅動程序最新

## 📞 技術支持

如果遇到問題，請檢查：
1. CUDA 和 PyTorch 版本兼容性
2. GPU 驅動程序是否最新
3. 系統環境變量設置
4. 模型文件完整性

更多幫助請參考：
- [NVIDIA CUDA 文檔](https://docs.nvidia.com/cuda/)
- [PyTorch 文檔](https://pytorch.org/docs/)
- [llama-cpp-python 文檔](https://github.com/abetlen/llama-cpp-python)
