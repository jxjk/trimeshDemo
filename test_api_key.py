from api_key_manager import APIKeyManager

# 创建API密钥管理器实例
manager = APIKeyManager()

# 设置一个测试API密钥
test_api_key = 'my_real_api_key_67890'
success = manager.save_api_key(test_api_key)

if success:
    print(f"API密钥已设置: {manager.get_api_key()}")
    print(f"API密钥验证结果: {manager.validate_api_key()}")
    
    # 验证配置文件内容
    import json
    with open('config.json', 'r') as f:
        config_content = json.load(f)
        print(f"配置文件内容: {config_content}")
else:
    print("API密钥保存失败")