#!/usr/bin/env python3
"""
DeepSex TRPG System GPU配置工具
用於配置和優化GPU加速參數
"""

import os
import json
from pathlib import Path

class GPUConfig:
    """GPU配置管理類"""
    
    def __init__(self):
        self.config_file = Path("gpu_settings.json")
        self.default_config = {
            "llama_gpu_layers": 35,
            "llama_context_length": 4096,
            "llama_threads": 4,
            "llama_batch_size": 1024,
            "cuda_visible_devices": "0",
            "auto_detect_gpu": True,
            "fallback_to_cpu": True
        }
        self.load_config()
    
    def load_config(self):
        """載入配置文件"""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    self.config = json.load(f)
                print(f"✅ 已載入配置文件: {self.config_file}")
            except Exception as e:
                print(f"⚠️  配置文件載入失敗，使用預設配置: {e}")
                self.config = self.default_config.copy()
        else:
            print("📝 配置文件不存在，使用預設配置")
            self.config = self.default_config.copy()
            self.save_config()
    
    def save_config(self):
        """保存配置文件"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
            print(f"✅ 配置已保存到: {self.config_file}")
        except Exception as e:
            print(f"❌ 配置保存失敗: {e}")
    
    def get_gpu_config(self, gpu_memory_gb: float = 0):
        """根據GPU內存獲取最佳配置"""
        if gpu_memory_gb == 0:
            return self.config
        
        # 根據GPU內存自動調整配置
        if gpu_memory_gb >= 12:  # 12GB+ (RTX 3080, 4070 Ti等)
            optimal_config = {
                "llama_gpu_layers": 35,
                "llama_context_length": 8192,
                "llama_threads": 8,
                "llama_batch_size": 2048
            }
        elif gpu_memory_gb >= 8:  # 8GB+ (RTX 3070, 4060 Ti等)
            optimal_config = {
                "llama_gpu_layers": 35,
                "llama_context_length": 4096,
                "llama_threads": 6,
                "llama_batch_size": 1024
            }
        elif gpu_memory_gb >= 6:  # 6GB+ (RTX 3060等)
            optimal_config = {
                "llama_gpu_layers": 25,
                "llama_context_length": 4096,
                "llama_threads": 4,
                "llama_batch_size": 512
            }
        elif gpu_memory_gb >= 4:  # 4GB+ (GTX 1650等)
            optimal_config = {
                "llama_gpu_layers": 15,
                "llama_context_length": 2048,
                "llama_threads": 4,
                "llama_batch_size": 256
            }
        else:  # 4GB以下，使用CPU
            optimal_config = {
                "llama_gpu_layers": 0,
                "llama_context_length": 2048,
                "llama_threads": 8,
                "llama_batch_size": 256
            }
        
        return optimal_config
    
    def set_environment_variables(self):
        """設置環境變量"""
        for key, value in self.config.items():
            if key.startswith('llama_'):
                env_key = key.upper()
                os.environ[env_key] = str(value)
                print(f"🔧 設置環境變量: {env_key}={value}")
        
        if self.config.get('cuda_visible_devices'):
            os.environ['CUDA_VISIBLE_DEVICES'] = self.config['cuda_visible_devices']
            print(f"🔧 設置環境變量: CUDA_VISIBLE_DEVICES={self.config['cuda_visible_devices']}")
    
    def interactive_config(self):
        """互動式配置"""
        print("\n🎮 DeepSex TRPG System GPU配置工具")
        print("=" * 50)
        
        # GPU層數配置
        print(f"\n1. GPU加速層數 (當前: {self.config['llama_gpu_layers']})")
        print("   建議值:")
        print("   - 0: 純CPU模式")
        print("   - 15: 4GB GPU")
        print("   - 25: 6GB GPU")
        print("   - 35: 8GB+ GPU")
        
        try:
            gpu_layers = int(input("請輸入GPU層數 (0-35): ") or self.config['llama_gpu_layers'])
            self.config['llama_gpu_layers'] = max(0, min(35, gpu_layers))
        except ValueError:
            print("⚠️  輸入無效，保持原值")
        
        # 上下文長度配置
        print(f"\n2. 上下文長度 (當前: {self.config['llama_context_length']})")
        print("   建議值: 2048, 4096, 8192")
        
        try:
            context_length = int(input("請輸入上下文長度: ") or self.config['llama_context_length'])
            self.config['llama_context_length'] = max(1024, min(16384, context_length))
        except ValueError:
            print("⚠️  輸入無效，保持原值")
        
        # 批次大小配置
        print(f"\n3. 批次大小 (當前: {self.config['llama_batch_size']})")
        print("   建議值:")
        print("   - CPU模式: 256-512")
        print("   - GPU模式: 512-2048")
        
        try:
            batch_size = int(input("請輸入批次大小: ") or self.config['llama_batch_size'])
            self.config['llama_batch_size'] = max(64, min(4096, batch_size))
        except ValueError:
            print("⚠️  輸入無效，保持原值")
        
        # 保存配置
        self.save_config()
        print("\n✅ 配置完成！")
        
        # 設置環境變量
        self.set_environment_variables()
    
    def show_current_config(self):
        """顯示當前配置"""
        print("\n📋 當前GPU配置:")
        print("=" * 30)
        for key, value in self.config.items():
            print(f"{key}: {value}")
        
        # 顯示環境變量
        print("\n🔧 環境變量:")
        print("=" * 30)
        for key in ['LLAMA_GPU_LAYERS', 'LLAMA_CONTEXT_LENGTH', 'LLAMA_BATCH_SIZE', 'CUDA_VISIBLE_DEVICES']:
            value = os.environ.get(key, '未設置')
            print(f"{key}: {value}")

def main():
    """主函數"""
    config = GPUConfig()
    
    while True:
        print("\n🎮 DeepSex TRPG System GPU配置工具")
        print("1. 顯示當前配置")
        print("2. 互動式配置")
        print("3. 設置環境變量")
        print("4. 退出")
        
        choice = input("\n請選擇操作 (1-4): ").strip()
        
        if choice == '1':
            config.show_current_config()
        elif choice == '2':
            config.interactive_config()
        elif choice == '3':
            config.set_environment_variables()
        elif choice == '4':
            print("👋 再見！")
            break
        else:
            print("❌ 無效選擇，請重試")

if __name__ == "__main__":
    main()
