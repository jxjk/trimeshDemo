# trimeshDemo - CAM特征识别系统

## 目录结构

```
trimeshDemo/
├── agents/                 # 特征识别代理模块
│   ├── __init__.py
│   ├── model_feature_manager.py    # 模型特征管理器
│   ├── mold_feature_agent.py       # 模具特征识别代理
│   ├── plate_feature_agent.py      # 板类零件特征识别代理
│   └── rotational_feature_agent.py # 回转体特征识别代理
├── ui/                     # 用户界面模块
│   ├── __init__.py
│   └── cam_feature_ui.py   # Streamlit Web界面
├── utils/                  # 工具模块
│   ├── __init__.py
│   ├── api_key_manager.py  # API密钥管理器
│   └── iflow_cli.py        # iFlow CLI工具
├── docs/                   # 文档
│   ├── __init__.py
│   ├── API_KEY_USAGE.md    # API密钥使用说明
│   ├── trimesh_api_manual_zh.txt      # Trimesh API手册
│   ├── trimesh_documentation_zh.txt   # Trimesh文档
│   └── trimesh_examples_zh.txt        # Trimesh示例
├── config.json             # 配置文件（包含API密钥）
├── idea.md                 # 项目想法文档
├── start.bat               # Windows启动脚本
├── test_api_key.py         # API密钥测试脚本
└── .gitignore             # Git忽略配置
```

## 功能特性

- **特征识别**：自动识别3D模型中的CAM特征
- **API密钥管理**：支持API密钥认证
- **多类型支持**：支持模具、板类零件、回转体零件等不同类型

## 使用方法

### 1. 启动Web界面
```
streamlit run ui\cam_feature_ui.py
```

### 2. 管理API密钥
```
python utils\iflow_cli.py set      # 设置API密钥
python utils\iflow_cli.py get      # 查看API密钥状态
python utils\iflow_cli.py validate # 验证API密钥
python utils\iflow_cli.py clear    # 清除API密钥
```

### 3. 使用启动脚本（Windows）
```
start.bat
```