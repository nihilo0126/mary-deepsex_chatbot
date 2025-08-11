# 🚀 DeepSex TRPG System GPU 加速指南

## 📋 快速開始

### 1. 自動設置 (推薦)
```bash
# Windows
setup_gpu.bat

# Linux/macOS
chmod +x setup_gpu.sh
./setup_gpu.sh
```

### 2. 手動設置
```bash
# 1. 安裝 PyTorch GPU 版本
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# 2. 安裝 llama-cpp-python GPU 版本
pip install llama-cpp-python --force-reinstall --index-url https://jllllll.github.io/llama-cpp-python-cuBLAS-wheels/AVX2/cu118

# 3. 安裝其他依賴
pip install -r requirements.txt
```

## 🧪 測試 GPU 配置

### 運行測試腳本
```bash
python test_gpu.py
```

這個腳本會：
- ✅ 檢查 CUDA 安裝
- ✅ 驗證 PyTorch GPU 支持
- ✅ 測試 llama-cpp-python GPU 支持
- ✅ 進行性能基準測試
- ✅ 生成最佳配置建議

### 預期輸出
```
🎮 DeepSex TRPG System GPU 測試工具
==================================================
🐍 Python 版本: 3.9.7

🔍 測試 CUDA 安裝...
✅ nvidia-smi 可用
GPU 信息:
+-----------------------------------------------------------------------------+
| NVIDIA-SMI 470.82.01    Driver Version: 470.82.01    CUDA Version: 11.4     |
+-----------------------------------------------------------------------------+

🔍 測試 PyTorch CUDA 支持...
✅ PyTorch 版本: 2.8.0+cu118
✅ CUDA 可用
   CUDA 版本: 11.8
   GPU 數量: 1
   GPU 0: NVIDIA GeForce RTX 3070 (8.0 GB)

🔍 測試 llama-cpp-python CUDA 支持...
✅ llama-cpp-python 導入成功
✅ 模型文件存在: models/Tifa-DeepsexV2-7b-0218-Q8.gguf
   測試 CPU 模式...
   ✅ CPU 模式測試成功
   測試 GPU 模式...
   ✅ GPU 模式測試成功

📋 測試結果摘要:
==============================
CUDA 安裝: ✅ 通過
PyTorch CUDA: ✅ 通過
llama-cpp-python CUDA: ✅ 通過
環境變量: ⚠️  部分設置

🚀 性能基準測試...
   測試 CPU 模式性能...
   CPU 載入時間: 15.23 秒
   CPU 推理時間: 8.45 秒
   測試 GPU 模式性能...
   GPU 載入時間: 3.12 秒
   GPU 推理時間: 1.23 秒

📊 性能比較:
   載入速度提升: 4.88x
   推理速度提升: 6.87x

⚙️  生成 GPU 配置建議...
   檢測到 GPU 內存: 8.0 GB
   ⚡ 中高內存 GPU 配置 (8GB+)

   建議的環境變量配置:
   LLAMA_GPU_LAYERS=35
   LLAMA_CONTEXT_LENGTH=4096
   LLAMA_THREADS=6
   LLAMA_BATCH_SIZE=1024

   💾 配置已保存到: gpu_config_recommended.env

🎯 最終建議:
✅ 所有測試通過！您的系統已準備好使用 GPU 加速。
   建議運行 'python gpu_config.py' 進行詳細配置。
```

## ⚙️ GPU 配置

### 使用配置工具
```bash
python gpu_config.py
```

### 手動配置環境變量
```bash
# Windows (PowerShell)
$env:LLAMA_GPU_LAYERS="35"
$env:LLAMA_CONTEXT_LENGTH="4096"
$env:LLAMA_BATCH_SIZE="1024"

# Linux/macOS
export LLAMA_GPU_LAYERS=35
export LLAMA_CONTEXT_LENGTH=4096
export LLAMA_BATCH_SIZE=1024
```

### 配置參數說明

| 參數 | 說明 | 建議值 |
|------|------|--------|
| `LLAMA_GPU_LAYERS` | GPU 加速層數 | 0=CPU, 15-35=GPU |
| `LLAMA_CONTEXT_LENGTH` | 上下文長度 | 2048-8192 |
| `LLAMA_THREADS` | CPU 執行緒數 | 4-16 |
| `LLAMA_BATCH_SIZE` | 批次大小 | 256-2048 |

### 根據 GPU 內存優化

| GPU 內存 | 建議配置 |
|----------|----------|
| 12GB+ | `GPU_LAYERS=35, BATCH=2048, CTX=8192` |
| 8GB+ | `GPU_LAYERS=35, BATCH=1024, CTX=4096` |
| 6GB+ | `GPU_LAYERS=25, BATCH=512, CTX=4096` |
| 4GB+ | `GPU_LAYERS=15, BATCH=256, CTX=2048` |
| <4GB | `GPU_LAYERS=0, BATCH=256, CTX=2048` |

## 🚀 啟動應用

### 1. 設置環境變量
```bash
# 使用配置工具
python gpu_config.py

# 或手動設置
export LLAMA_GPU_LAYERS=35
export LLAMA_CONTEXT_LENGTH=4096
export LLAMA_BATCH_SIZE=1024
```

### 2. 啟動應用
```bash
python run.py
```

### 3. 檢查 GPU 狀態
```bash
# 監控 GPU 使用率
nvidia-smi -l 1

# 檢查 GPU 內存
nvidia-smi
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
export LLAMA_BATCH_SIZE=256
export LLAMA_GPU_LAYERS=15
```

#### 3. llama-cpp-python 編譯失敗
```bash
# 錯誤: CMake configuration failed
# 解決: 使用預編譯版本
pip install llama-cpp-python --force-reinstall --index-url https://jllllll.github.io/llama-cpp-python-cuBLAS-wheels/AVX2/cu118
```

#### 4. 模型載入失敗
```bash
# 錯誤: Failed to load model
# 解決: 檢查模型文件路徑和權限
ls -la models/Tifa-DeepsexV2-7b-0218-Q8.gguf
```

### 性能監控
```bash
# 實時監控 GPU
watch -n 1 nvidia-smi

# 檢查 GPU 內存使用
nvidia-smi --query-gpu=memory.used,memory.total --format=csv
```

## 📊 性能基準

### 典型性能提升
- **模型載入**: 3-5x 提升
- **推理速度**: 5-10x 提升
- **內存效率**: 2-3x 提升

### 性能測試
```bash
# 運行性能測試
python test_gpu.py

# 或手動測試
python -c "
import time
from llama_cpp import Llama

# CPU 模式
start = time.time()
llm = Llama('models/Tifa-DeepsexV2-7b-0218-Q8.gguf', n_gpu_layers=0)
cpu_load = time.time() - start

# GPU 模式
start = time.time()
llm = Llama('models/Tifa-DeepsexV2-7b-0218-Q8.gguf', n_gpu_layers=35)
gpu_load = time.time() - start

print(f'CPU 載入: {cpu_load:.2f}s')
print(f'GPU 載入: {gpu_load:.2f}s')
print(f'提升: {cpu_load/gpu_load:.2f}x')
"
```

## 🎯 最佳實踐

1. **根據硬體配置參數**: 不要超過 GPU 內存限制
2. **監控資源使用**: 定期檢查 GPU 溫度和內存使用
3. **批次處理優化**: 適當的批次大小可以提升吞吐量
4. **上下文長度平衡**: 在性能和記憶力之間找到平衡
5. **定期更新驅動**: 保持 NVIDIA 驅動程序最新

## 📚 更多資源

- [GPU_SETUP.md](GPU_SETUP.md): 詳細的 GPU 安裝和配置指南
- [gpu_config.py](gpu_config.py): GPU 配置工具
- [test_gpu.py](test_gpu.py): GPU 測試腳本
- [NVIDIA CUDA 文檔](https://docs.nvidia.com/cuda/)
- [PyTorch 文檔](https://pytorch.org/docs/)
- [llama-cpp-python 文檔](https://github.com/abetlen/llama-cpp-python)

## 🆘 技術支持

如果遇到問題：
1. 運行 `python test_gpu.py` 進行診斷
2. 檢查 [GPU_SETUP.md](GPU_SETUP.md) 的故障排除部分
3. 確保所有依賴版本兼容
4. 檢查 GPU 驅動程序是否最新

---

**🎉 享受 GPU 加速的 AI 推理體驗！**
