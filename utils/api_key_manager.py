import os
import json
import getpass
from typing import Optional
from pathlib import Path


class APIKeyManager:
    """API密钥管理器，用于处理API密钥的存储和认证"""
    
    def __init__(self, config_file: str = "config.json"):
        self.config_file = Path(config_file)
        self.api_key = None
        self.load_api_key()
    
    def load_api_key(self) -> bool:
        """从配置文件加载API密钥"""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    self.api_key = config.get('api_key')
                    return True
            except (json.JSONDecodeError, KeyError):
                print("配置文件格式错误，将重新设置API密钥")
                return False
        return False
    
    def save_api_key(self, api_key: str) -> bool:
        """保存API密钥到配置文件"""
        try:
            config = {}
            if self.config_file.exists():
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
            
            config['api_key'] = api_key
            
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            
            self.api_key = api_key
            return True
        except Exception as e:
            print(f"保存API密钥失败: {e}")
            return False
    
    def get_api_key(self) -> Optional[str]:
        """获取API密钥"""
        return self.api_key
    
    def set_api_key_interactive(self):
        """交互式设置API密钥"""
        print("请输入API密钥:")
        api_key = getpass.getpass("API Key: ")
        
        if self.save_api_key(api_key):
            print("API密钥已保存成功！")
        else:
            print("API密钥保存失败！")
    
    def validate_api_key(self) -> bool:
        """验证API密钥是否有效"""
        if not self.api_key:
            return False
        
        # 这里可以添加具体的验证逻辑，例如调用API进行验证
        # 由于我们没有具体的API端点，这里只做基本格式检查
        return len(self.api_key.strip()) > 0
    
    def clear_api_key(self) -> bool:
        """清除已保存的API密钥"""
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                
                if 'api_key' in config:
                    del config['api_key']
                    
                    with open(self.config_file, 'w', encoding='utf-8') as f:
                        json.dump(config, f, indent=2, ensure_ascii=False)
                    
                    self.api_key = None
                    return True
            return True  # 如果文件不存在或没有API密钥，也视为成功清除
        except Exception as e:
            print(f"清除API密钥失败: {e}")
            return False


def get_api_key_manager() -> APIKeyManager:
    """获取API密钥管理器实例"""
    return APIKeyManager()


# 使用示例
if __name__ == "__main__":
    manager = get_api_key_manager()
    
    # 如果没有API密钥，则提示用户输入
    if not manager.get_api_key():
        print("未检测到API密钥，请设置API密钥以继续使用服务。")
        manager.set_api_key_interactive()
    else:
        print("已加载现有API密钥")
        print(f"API密钥状态: {'有效' if manager.validate_api_key() else '无效'}")