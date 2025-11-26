"""
iFlow CLI API密钥管理工具
用于设置和管理API密钥
"""
import sys
import os
import argparse
from api_key_manager import APIKeyManager
import getpass


def main():
    parser = argparse.ArgumentParser(description='iFlow CLI API密钥管理工具')
    parser.add_argument('command', nargs='?', choices=['set', 'get', 'clear', 'validate'], 
                        help='命令: set(设置), get(获取), clear(清除), validate(验证)')
    
    args = parser.parse_args()
    
    # 切换到脚本所在目录
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    manager = APIKeyManager()
    
    if args.command == 'set':
        print("请输入API密钥:")
        api_key = getpass.getpass("API Key: ")
        if manager.save_api_key(api_key):
            print("API密钥已保存成功！")
        else:
            print("API密钥保存失败！")
            sys.exit(1)
    
    elif args.command == 'get':
        api_key = manager.get_api_key()
        if api_key:
            print(f"API密钥已设置: {api_key[:8]}..." + "*" * (len(api_key) - 8))  # 隐藏大部分字符
        else:
            print("未设置API密钥")
    
    elif args.command == 'clear':
        if manager.clear_api_key():
            print("API密钥已清除")
        else:
            print("清除API密钥失败")
            sys.exit(1)
    
    elif args.command == 'validate':
        is_valid = manager.validate_api_key()
        if is_valid:
            print("API密钥有效")
        else:
            print("API密钥无效或未设置")
    
    elif args.command is None:
        # 如果没有提供命令，显示当前状态
        api_key = manager.get_api_key()
        if api_key:
            print(f"API密钥已设置: {api_key[:8]}..." + "*" * (len(api_key) - 8))
            is_valid = manager.validate_api_key()
            print(f"有效性: {'有效' if is_valid else '无效'}")
        else:
            print("未设置API密钥")
            print("\n使用方法:")
            print("  python iflow_cli.py set     # 设置API密钥")
            print("  python iflow_cli.py get     # 获取API密钥状态")
            print("  python iflow_cli.py clear   # 清除API密钥")
            print("  python iflow_cli.py validate # 验证API密钥")
    
    else:
        parser.print_help()


if __name__ == "__main__":
    main()