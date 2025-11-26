# iFlow CLI API密钥管理说明

## 功能介绍

本项目集成了API密钥管理功能，允许用户设置和管理API密钥以访问高级功能。

## 使用方法

### 1. 命令行方式

```bash
# 查看当前API密钥状态
python iflow_cli.py

# 设置API密钥
python iflow_cli.py set

# 获取API密钥状态
python iflow_cli.py get

# 验证API密钥
python iflow_cli.py validate

# 清除API密钥
python iflow_cli.py clear
```

### 2. Web界面方式

运行Streamlit应用：

```bash
streamlit run cam_feature_ui.py
```

在侧边栏中可以：
- 设置API密钥
- 查看API密钥状态
- 清除API密钥

## 配置文件

API密钥存储在项目根目录的 `config.json` 文件中。

## 安全说明

- API密钥以明文形式存储在本地配置文件中
- 请勿将配置文件提交到版本控制系统
- 建议在生产环境中使用更安全的密钥管理方案