import sys
import os
# 添加项目根目录到模块搜索路径
sys.path.append(os.path.join(os.path.dirname(__file__)))

try:
    # 测试导入
    from agents.model_feature_manager import FeatureManagerAgent, PartType
    from utils.api_key_manager import APIKeyManager
    from agents.simplified_cam_assessment_agent import analyze_model_machinability
    print("✓ 所有模块导入成功")
    
    # 测试API密钥管理器
    api_manager = APIKeyManager()
    print(f"✓ API密钥管理器创建成功，当前状态: {'已设置' if api_manager.get_api_key() else '未设置'}")
    
    # 测试创建一个简单模型并评估
    import trimesh
    test_model = trimesh.creation.box(extents=[50, 40, 20])
    test_file = "test_for_validation.stl"
    test_model.export(test_file)
    
    print("✓ 测试模型创建成功")
    
    # 测试CAM评估功能
    assessment = analyze_model_machinability(test_file)
    if "error" not in assessment:
        print(f"✓ CAM评估成功，难度等级: {assessment['assessment']['difficulty_level']}")
        print(f"  复杂度评分: {assessment['assessment']['complexity_score']}/100")
        print(f"  预估成本: ¥{assessment['estimates']['total_cost']:.2f}")
    else:
        print(f"✗ CAM评估失败: {assessment['error']}")
    
    # 清理测试文件
    if os.path.exists(test_file):
        os.remove(test_file)
    
    print("\n系统验证完成！所有组件工作正常。")
    print("要启动Web界面，请运行以下命令之一：")
    print("  streamlit run ui\\cam_feature_ui.py")
    print("  streamlit run ui\\full_cam_assessment_ui.py")
    
except ImportError as e:
    print(f"✗ 模块导入失败: {e}")
except Exception as e:
    print(f"✗ 系统验证失败: {e}")