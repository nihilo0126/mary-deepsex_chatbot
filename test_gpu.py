#!/usr/bin/env python3
"""
DeepSex TRPG System GPU 測試腳本
用於驗證 GPU 配置和性能
"""

import os
import sys
import time
import traceback
from pathlib import Path

def test_cuda_installation():
    """測試 CUDA 安裝"""
    print("🔍 測試 CUDA 安裝...")
    
    try:
        # 檢查 nvidia-smi
        import subprocess
        result = subprocess.run(['nvidia-smi'], capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ nvidia-smi 可用")
            print("GPU 信息:")
            print(result.stdout)
        else:
            print("❌ nvidia-smi 不可用")
            return False
    except Exception as e:
        print(f"❌ nvidia-smi 測試失敗: {e}")
        return False
    
    return True

def test_pytorch_cuda():
    """測試 PyTorch CUDA 支持"""
    print("\n🔍 測試 PyTorch CUDA 支持...")
    
    try:
        import torch
        print(f"✅ PyTorch 版本: {torch.__version__}")
        
        if torch.cuda.is_available():
            print("✅ CUDA 可用")
            print(f"   CUDA 版本: {torch.version.cuda}")
            print(f"   GPU 數量: {torch.cuda.device_count()}")
            
            for i in range(torch.cuda.device_count()):
                gpu_name = torch.cuda.get_device_name(i)
                gpu_memory = torch.cuda.get_device_properties(i).total_memory / (1024**3)
                print(f"   GPU {i}: {gpu_name} ({gpu_memory:.1f} GB)")
            
            return True
        else:
            print("❌ CUDA 不可用")
            return False
            
    except ImportError:
        print("❌ PyTorch 未安裝")
        return False
    except Exception as e:
        print(f"❌ PyTorch CUDA 測試失敗: {e}")
        return False

def test_llama_cpp_cuda():
    """測試 llama-cpp-python CUDA 支持"""
    print("\n🔍 測試 llama-cpp-python CUDA 支持...")
    
    try:
        from llama_cpp import Llama
        print("✅ llama-cpp-python 導入成功")
        
        # 檢查模型文件
        model_path = Path("models/Tifa-DeepsexV2-7b-0218-Q8.gguf")
        if not model_path.exists():
            print(f"⚠️  模型文件不存在: {model_path}")
            print("   跳過 llama-cpp-python 測試")
            return False
        
        print(f"✅ 模型文件存在: {model_path}")
        
        # 測試 CPU 模式
        print("   測試 CPU 模式...")
        try:
            cpu_llm = Llama(
                model_path=str(model_path),
                n_ctx=512,
                n_threads=1,
                n_gpu_layers=0,
                verbose=False
            )
            
            # 簡單測試
            response = cpu_llm("Hello", max_tokens=10)
            print("   ✅ CPU 模式測試成功")
            cpu_llm = None  # 釋放資源
            
        except Exception as e:
            print(f"   ❌ CPU 模式測試失敗: {e}")
            return False
        
        # 測試 GPU 模式
        print("   測試 GPU 模式...")
        try:
            gpu_llm = Llama(
                model_path=str(model_path),
                n_ctx=512,
                n_threads=1,
                n_gpu_layers=1,  # 使用 1 層 GPU 測試
                verbose=False
            )
            
            # 簡單測試
            response = gpu_llm("Hello", max_tokens=10)
            print("   ✅ GPU 模式測試成功")
            gpu_llm = None  # 釋放資源
            
            return True
            
        except Exception as e:
            print(f"   ❌ GPU 模式測試失敗: {e}")
            print("   這可能表示 llama-cpp-python 沒有 CUDA 支持")
            return False
            
    except ImportError:
        print("❌ llama-cpp-python 未安裝")
        return False
    except Exception as e:
        print(f"❌ llama-cpp-python 測試失敗: {e}")
        return False

def test_environment_variables():
    """測試環境變量配置"""
    print("\n🔍 測試環境變量配置...")
    
    env_vars = {
        'LLAMA_GPU_LAYERS': 'GPU 層數',
        'LLAMA_CONTEXT_LENGTH': '上下文長度',
        'LLAMA_THREADS': '執行緒數',
        'LLAMA_BATCH_SIZE': '批次大小',
        'CUDA_VISIBLE_DEVICES': 'CUDA 設備'
    }
    
    all_set = True
    for var, desc in env_vars.items():
        value = os.environ.get(var)
        if value:
            print(f"✅ {var}: {value} ({desc})")
        else:
            print(f"⚠️  {var}: 未設置 ({desc})")
            all_set = False
    
    return all_set

def benchmark_performance():
    """性能基準測試"""
    print("\n🚀 性能基準測試...")
    
    try:
        from llama_cpp import Llama
        
        model_path = Path("models/Tifa-DeepsexV2-7b-0218-Q8.gguf")
        if not model_path.exists():
            print("⚠️  模型文件不存在，跳過性能測試")
            return
        
        # CPU 模式測試
        print("   測試 CPU 模式性能...")
        start_time = time.time()
        
        cpu_llm = Llama(
            model_path=str(model_path),
            n_ctx=512,
            n_threads=4,
            n_gpu_layers=0,
            verbose=False
        )
        
        cpu_load_time = time.time() - start_time
        print(f"   CPU 載入時間: {cpu_load_time:.2f} 秒")
        
        # 推理測試
        prompt = "請簡單介紹一下你自己"
        start_time = time.time()
        response = cpu_llm(prompt, max_tokens=50)
        cpu_inference_time = time.time() - start_time
        
        print(f"   CPU 推理時間: {cpu_inference_time:.2f} 秒")
        cpu_llm = None  # 釋放資源
        
        # GPU 模式測試
        print("   測試 GPU 模式性能...")
        start_time = time.time()
        
        try:
            gpu_llm = Llama(
                model_path=str(model_path),
                n_ctx=512,
                n_threads=4,
                n_gpu_layers=35,  # 使用所有 GPU 層
                verbose=False
            )
            
            gpu_load_time = time.time() - start_time
            print(f"   GPU 載入時間: {gpu_load_time:.2f} 秒")
            
            # 推理測試
            start_time = time.time()
            response = gpu_llm(prompt, max_tokens=50)
            gpu_inference_time = time.time() - start_time
            
            print(f"   GPU 推理時間: {gpu_inference_time:.2f} 秒")
            gpu_llm = None  # 釋放資源
            
            # 性能比較
            print(f"\n📊 性能比較:")
            print(f"   載入速度提升: {cpu_load_time/gpu_load_time:.2f}x")
            print(f"   推理速度提升: {cpu_inference_time/gpu_inference_time:.2f}x")
            
        except Exception as e:
            print(f"   ❌ GPU 模式測試失敗: {e}")
            print("   無法進行性能比較")
        
    except Exception as e:
        print(f"❌ 性能測試失敗: {e}")

def generate_gpu_config():
    """生成 GPU 配置建議"""
    print("\n⚙️  生成 GPU 配置建議...")
    
    try:
        import torch
        
        if torch.cuda.is_available():
            gpu_memory_gb = torch.cuda.get_device_properties(0).total_memory / (1024**3)
            print(f"   檢測到 GPU 內存: {gpu_memory_gb:.1f} GB")
            
            if gpu_memory_gb >= 12:
                config = {
                    'LLAMA_GPU_LAYERS': '35',
                    'LLAMA_CONTEXT_LENGTH': '8192',
                    'LLAMA_THREADS': '8',
                    'LLAMA_BATCH_SIZE': '2048'
                }
                print("   🚀 高內存 GPU 配置 (12GB+)")
            elif gpu_memory_gb >= 8:
                config = {
                    'LLAMA_GPU_LAYERS': '35',
                    'LLAMA_CONTEXT_LENGTH': '4096',
                    'LLAMA_THREADS': '6',
                    'LLAMA_BATCH_SIZE': '1024'
                }
                print("   ⚡ 中高內存 GPU 配置 (8GB+)")
            elif gpu_memory_gb >= 6:
                config = {
                    'LLAMA_GPU_LAYERS': '25',
                    'LLAMA_CONTEXT_LENGTH': '4096',
                    'LLAMA_THREADS': '4',
                    'LLAMA_BATCH_SIZE': '512'
                }
                print("   🔧 中等內存 GPU 配置 (6GB+)")
            elif gpu_memory_gb >= 4:
                config = {
                    'LLAMA_GPU_LAYERS': '15',
                    'LLAMA_CONTEXT_LENGTH': '2048',
                    'LLAMA_THREADS': '4',
                    'LLAMA_BATCH_SIZE': '256'
                }
                print("   📱 低內存 GPU 配置 (4GB+)")
            else:
                config = {
                    'LLAMA_GPU_LAYERS': '0',
                    'LLAMA_CONTEXT_LENGTH': '2048',
                    'LLAMA_THREADS': '8',
                    'LLAMA_BATCH_SIZE': '256'
                }
                print("   💻 CPU 模式配置 (<4GB)")
            
            print("\n   建議的環境變量配置:")
            for key, value in config.items():
                print(f"   {key}={value}")
            
            # 保存到文件
            config_file = Path("gpu_config_recommended.env")
            with open(config_file, 'w', encoding='utf-8') as f:
                for key, value in config.items():
                    f.write(f"{key}={value}\n")
            
            print(f"\n   💾 配置已保存到: {config_file}")
            
        else:
            print("   ❌ 未檢測到 CUDA GPU")
            
    except Exception as e:
        print(f"❌ 配置生成失敗: {e}")

def main():
    """主函數"""
    print("🎮 DeepSex TRPG System GPU 測試工具")
    print("=" * 50)
    
    # 檢查 Python 版本
    print(f"🐍 Python 版本: {sys.version}")
    
    # 運行測試
    tests = [
        ("CUDA 安裝", test_cuda_installation),
        ("PyTorch CUDA", test_pytorch_cuda),
        ("llama-cpp-python CUDA", test_llama_cpp_cuda),
        ("環境變量", test_environment_variables)
    ]
    
    test_results = {}
    for test_name, test_func in tests:
        try:
            result = test_func()
            test_results[test_name] = result
        except Exception as e:
            print(f"❌ {test_name} 測試異常: {e}")
            test_results[test_name] = False
    
    # 顯示測試結果摘要
    print("\n📋 測試結果摘要:")
    print("=" * 30)
    
    all_passed = True
    for test_name, result in test_results.items():
        status = "✅ 通過" if result else "❌ 失敗"
        print(f"{test_name}: {status}")
        if not result:
            all_passed = False
    
    # 如果基本測試通過，進行性能測試
    if all_passed:
        benchmark_performance()
    
    # 生成配置建議
    generate_gpu_config()
    
    # 最終建議
    print("\n🎯 最終建議:")
    if all_passed:
        print("✅ 所有測試通過！您的系統已準備好使用 GPU 加速。")
        print("   建議運行 'python gpu_config.py' 進行詳細配置。")
    else:
        print("⚠️  部分測試失敗，請檢查上述錯誤信息。")
        print("   參考 GPU_SETUP.md 進行故障排除。")
    
    print("\n📚 更多信息請參考:")
    print("   - GPU_SETUP.md: GPU 安裝和配置指南")
    print("   - gpu_config.py: GPU 配置工具")

if __name__ == "__main__":
    main()
