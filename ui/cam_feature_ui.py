import streamlit as st
import numpy as np
import trimesh
import json
import os
import tempfile
from typing import Dict, Any, List, Optional

import sys
import os
# 添加项目根目录到模块搜索路径
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

# 导入我们创建的特征管理Agent
from agents.model_feature_manager import FeatureManagerAgent, PartType
# 导入API密钥管理器
from utils.api_key_manager import APIKeyManager
# 导入CAM评估功能
from agents.simplified_cam_assessment_agent import analyze_model_machinability


# 设置页面配置
st.set_page_config(
    page_title="CAM特征识别系统",
    page_icon="🔧",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 页面标题
st.title("🔧 CAM特征识别系统")
st.markdown("---")

# 侧边栏
st.sidebar.header("系统设置")

# API密钥管理
st.sidebar.subheader("API认证")
api_manager = APIKeyManager()

# 检查是否已设置API密钥
if not api_manager.get_api_key():
    st.sidebar.warning("未设置API密钥，部分功能可能受限")
    if st.sidebar.button("设置API密钥"):
        # 创建一个弹窗来输入API密钥
        with st.sidebar.expander("输入API密钥", expanded=True):
            api_key_input = st.text_input("API Key:", type="password")
            if st.button("保存API密钥"):
                if api_key_input:
                    if api_manager.save_api_key(api_key_input):
                        st.success("API密钥已保存！")
                        st.rerun()
                    else:
                        st.error("保存失败")
                else:
                    st.warning("请输入API密钥")
else:
    st.sidebar.success("API密钥已设置")
    if st.sidebar.button("清除API密钥"):
        if api_manager.clear_api_key():
            st.sidebar.success("API密钥已清除")
            st.rerun()

# 文件上传
st.sidebar.subheader("上传3D模型")
uploaded_file = st.sidebar.file_uploader(
    "选择一个3D模型文件",
    type=["stl", "obj", "ply", "off", "3mf", "collada"],
    help="支持 STL, OBJ, PLY, OFF, 3MF, COLLADA 等格式"
)

# 零件类型选择
st.sidebar.subheader("零件类型")
part_type_options = {
    "自动识别": None,
    "模具": "mold",
    "板类零件": "plate",
    "回转体零件": "rotational"
}

selected_part_type = st.sidebar.selectbox(
    "选择零件类型",
    options=list(part_type_options.keys()),
    index=0,
    help="选择零件类型以使用专门的识别算法，或选择自动识别"
)

# 处理按钮
process_button = st.sidebar.button("开始分析", type="primary", use_container_width=True)

# 检查API密钥是否已设置
api_key_available = api_manager.get_api_key() is not None and len(api_manager.get_api_key()) > 0

# 显示说明信息
st.sidebar.markdown("---")
st.sidebar.info("""
### 系统功能
- 上传3D模型文件
- 自动识别或指定零件类型
- 提取制造特征
- 生成分析报告
- 提供优化建议
""")

# 主内容区域
if uploaded_file is None:
    # 显示欢迎信息
    st.info("请在侧边栏上传一个3D模型文件开始分析")
    st.image("https://images.unsplash.com/photo-1633077097098-74d041b72e7b?ixlib=rb-4.0.3&auto=format&fit=crop&w=600&q=80", 
             caption="CAM加工", use_column_width=True)
    
    # 显示系统功能介绍
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.subheader("模具特征识别")
        st.markdown("""
        - 分型面
        - 胶位面
        - 流道
        - 水道
        - 顶针
        - 排气槽
        """)
    
    with col2:
        st.subheader("板类零件识别")
        st.markdown("""
        - 平面
        - 孔/螺纹孔
        - 台阶孔
        - 键槽/沟槽
        - 侧边
        - 方肩铣削
        """)
    
    with col3:
        st.subheader("回转体零件识别")
        st.markdown("""
        - 键槽
        - 螺纹
        - 孔/镗孔
        - 端面
        - 外圆
        - 各类切槽
        """)
        
else:
    # 显示上传的文件信息
    st.subheader(f"已上传文件: {uploaded_file.name}")
    st.write(f"文件大小: {uploaded_file.size / 1024:.2f} KB")
    st.write(f"文件类型: {uploaded_file.type}")
    
    # 创建临时文件用于保存上传的模型
    temp_file_path = None
    
    try:
        # 保存上传的文件到临时位置
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(uploaded_file.name)[1]) as temp_file:
            temp_file.write(uploaded_file.getvalue())
            temp_file_path = temp_file.name
        
        # 显示模型预览（如果可能）
        try:
            mesh = trimesh.load(temp_file_path)
            st.write(f"模型信息: {len(mesh.vertices)} 顶点, {len(mesh.faces)} 面")
            
            # 显示模型尺寸
            if hasattr(mesh, 'bounds') and mesh.bounds is not None:
                extents = mesh.bounds[1] - mesh.bounds[0]
                st.write(f"模型尺寸: X={extents[0]:.2f}, Y={extents[1]:.2f}, Z={extents[2]:.2f}")
        except Exception as e:
            st.warning(f"无法预览模型: {str(e)}")
            
    except Exception as e:
        st.error(f"文件处理错误: {str(e)}")
    
    # 处理按钮事件
    if process_button:
        # 检查API密钥是否可用
        if not api_key_available:
            st.warning("⚠️ 警告: 未设置API密钥，某些高级功能可能不可用。请在侧边栏设置API密钥。")
            # 仍然允许用户继续，但显示警告
        
        with st.spinner("正在分析模型..."):
            try:
                # 创建特征管理Agent
                manager = FeatureManagerAgent()
                
                # 处理模型
                part_type = part_type_options[selected_part_type]
                result = manager.process_model(temp_file_path, part_type)
                
                if result.get("status") == "success":
                    st.success("分析完成！")
                    
                    # 显示分析结果
                    col1, col2, col3 = st.columns(3)
                    col1.metric("零件类型", result["part_type"])
                    col2.metric("识别特征数", result["total_features"])
                    col3.metric("文件名", os.path.basename(result["file_path"]))
                    
                    # 显示详细统计信息
                    st.subheader("特征统计")
                    stats = result.get("statistics", {})
                    
                    if "feature_types" in stats:
                        # 绘制特征类型分布图
                        feature_types = list(stats["feature_types"].keys())
                        counts = list(stats["feature_types"].values())
                        
                        st.bar_chart(dict(zip(feature_types, counts)))
                        
                        # 显示详细分布
                        st.write("特征类型详细分布:")
                        for feature_type, count in stats["feature_types"].items():
                            st.write(f"- {feature_type}: {count}")
                    
                    # 显示特征详情
                    if "feature_details" in stats:
                        st.subheader("特征详情")
                        
                        # 允许用户选择要查看的特征类型
                        all_feature_types = list(set([f.get('feature_type', 'unknown') for f in stats["feature_details"]]))
                        selected_features = st.multiselect(
                            "选择要查看的特征类型",
                            options=all_feature_types,
                            default=all_feature_types
                        )
                        
                        # 显示选中的特征
                        for feature in stats["feature_details"]:
                            if feature.get('feature_type') in selected_features:
                                with st.expander(f"特征: {feature.get('feature_type', 'unknown')} #{stats['feature_details'].index(feature)+1}"):
                                    col1, col2 = st.columns(2)
                                    
                                    with col1:
                                        st.write("**基本属性:**")
                                        st.write(f"- 面数: {feature.get('face_count', 0)}")
                                        st.write(f"- 顶点数: {feature.get('vertex_count', 0)}")
                                        st.write(f"- 中心点: [{', '.join([f'{x:.3f}' for x in feature.get('centroid', [])])}]")
                                    
                                    with col2:
                                        st.write("**几何尺寸:**")
                                        if feature.get('diameter') is not None:
                                            st.write(f"- 直径: {feature['diameter']:.3f}")
                                        if feature.get('radius') is not None:
                                            st.write(f"- 半径: {feature['radius']:.3f}")
                                        if feature.get('length') is not None:
                                            st.write(f"- 长度: {feature['length']:.3f}")
                                        if feature.get('width') is not None:
                                            st.write(f"- 宽度: {feature['width']:.3f}")
                                        if feature.get('depth') is not None:
                                            st.write(f"- 深度: {feature['depth']:.3f}")
                                    
                                    # 显示边界框信息
                                    st.write("**边界框信息:**")
                                    bbox = feature.get('bounding_box', {})
                                    if bbox:
                                        st.write(f"- 尺寸: X={bbox.get('length', 0):.3f}, Y={bbox.get('width', 0):.3f}, Z={bbox.get('height', 0):.3f}")
                                        st.write(f"- 体积: {bbox.get('volume', 0):.3f}")
                    
                    # 生成优化建议
                    st.subheader("加工优化建议")
                    recommendations = generate_optimization_recommendations(result, stats)
                    
                    for rec in recommendations:
                        st.markdown(f"- {rec}")
                    
                    # CAM可加工性与成本评估
                    st.subheader("CAM可加工性与成本评估")
                    with st.spinner("正在评估模型可加工性..."):
                        try:
                            # 使用完整的临时文件路径进行评估
                            cam_assessment = analyze_model_machinability(temp_file_path)
                            
                            if "error" in cam_assessment:
                                st.error(f"评估错误: {cam_assessment['error']}")
                            else:
                                # 显示评估结果
                                col1, col2, col3 = st.columns(3)
                                col1.metric("难度等级", cam_assessment["assessment"]["difficulty_level"])
                                col2.metric("复杂度评分", f"{cam_assessment['assessment']['complexity_score']}/100")
                                col3.metric("预估加工时间", f"{cam_assessment['estimates']['processing_time_hours']} 小时")
                                
                                # 显示成本估算
                                st.write("**成本估算:**")
                                cost_cols = st.columns(3)
                                with cost_cols[0]:
                                    st.write(f"材料成本: ¥{cam_assessment['estimates']['material_cost']:.2f}")
                                    st.write(f"加工成本: ¥{cam_assessment['estimates']['machining_cost']:.2f}")
                                with cost_cols[1]:
                                    st.write(f"刀具成本: ¥{cam_assessment['estimates']['tool_cost']:.2f}")
                                    st.write(f"夹具成本: ¥{cam_assessment['estimates']['fixture_cost']:.2f}")
                                with cost_cols[2]:
                                    st.write(f"总成本: ¥{cam_assessment['estimates']['total_cost']:.2f}")
                                
                                # 显示几何特性
                                st.write("**几何特性:**")
                                geom = cam_assessment["geometry"]
                                st.write(f"- 体积: {geom['volume_cm3']} cm³")
                                st.write(f"- 重量: {geom['weight_kg']} kg")
                                st.write(f"- 尺寸: {geom['dimensions_mm']['length']} × {geom['dimensions_mm']['width']} × {geom['dimensions_mm']['height']} mm")
                                
                                # 显示评估建议
                                if cam_assessment["recommendations"]:
                                    st.write("**评估建议:**")
                                    for rec in cam_assessment["recommendations"]:
                                        st.markdown(f"- {rec}")
                        
                        except Exception as e:
                            st.error(f"执行CAM评估时出错: {str(e)}")
                        
                    # 导出功能
                    st.subheader("导出结果")
                    # 确保recommendations变量存在
                    if 'recommendations' not in locals():
                        recommendations = generate_optimization_recommendations(result, stats)
                    if 'cam_assessment' not in locals():
                        cam_assessment = None
                    
                    if st.button("导出完整分析报告 (JSON)"):
                        # 生成报告文件
                        report_data = {
                            "model_file": uploaded_file.name,
                            "part_type": result["part_type"],
                            "analysis_result": result,
                            "recommendations": recommendations,
                            "cam_assessment": cam_assessment if cam_assessment and "error" not in cam_assessment else None,
                            "api_key_set": api_key_available  # 记录API密钥状态
                        }
                        
                        # 提供下载链接
                        st.download_button(
                            label="下载完整报告",
                            data=json.dumps(report_data, indent=2, ensure_ascii=False),
                            file_name=f"cam_analysis_{os.path.splitext(uploaded_file.name)[0]}.json",
                            mime="application/json"
                        )
                        
                else:
                    st.error(f"分析失败: {result.get('error', '未知错误')}")
                    
            except Exception as e:
                st.error(f"分析过程中出现错误: {str(e)}")
    
    # 清理临时文件
    if temp_file_path and os.path.exists(temp_file_path):
        try:
            os.unlink(temp_file_path)
        except:
            pass


def generate_optimization_recommendations(result: Dict[str, Any], stats: Dict[str, Any]) -> List[str]:
    """
    根据分析结果生成优化建议
    
    Args:
        result: 处理结果
        stats: 统计信息
        
    Returns:
        List[str]: 优化建议列表
    """
    recommendations = []
    part_type = result.get("part_type", "unknown")
    total_features = result.get("total_features", 0)
    
    # 基于零件类型生成建议
    if part_type == "mold":
        recommendations.append("模具零件建议采用分层加工策略，先粗加工再精加工")
        recommendations.append("对于复杂分型面，建议使用五轴加工中心提高精度")
        recommendations.append("冷却水道建议采用专用钻头加工，确保表面质量")
        
    elif part_type == "plate":
        recommendations.append("板类零件建议采用端铣加工平面，保证平面度")
        recommendations.append("对于孔类特征，建议根据孔径选择合适的钻头和转速")
        recommendations.append("槽类特征建议采用立铣刀加工，注意刀具刚性")
        
    elif part_type == "rotational":
        recommendations.append("回转体零件建议采用车削加工外圆和端面")
        recommendations.append("螺纹特征建议采用螺纹铣刀或丝锥加工")
        recommendations.append("切槽加工建议使用专用槽铣刀，控制切削参数")
    
    # 基于特征数量生成建议
    if total_features > 20:
        recommendations.append("检测到特征数量较多，建议合理安排加工顺序，避免重复装夹")
    elif total_features < 5:
        recommendations.append("特征相对简单，可考虑使用高效加工参数提高效率")
    
    # 基于具体特征生成建议
    feature_types = stats.get("feature_types", {})
    
    if "hole" in feature_types or "thread_hole" in feature_types:
        recommendations.append("孔加工建议先钻中心孔，再钻孔，最后铰孔或镗孔以保证精度")
        
    if "slot" in feature_types or "keyway" in feature_types:
        recommendations.append("槽类加工建议采用多次走刀，逐步加深，避免刀具变形")
        
    if "pocket" in feature_types:
        recommendations.append("型腔加工建议采用螺旋插补或斜坡铣削方式下刀")
        
    if "flat_surface" in feature_types:
        recommendations.append("平面加工建议采用大切削深度、小进给量的策略提高效率")
    
    # 通用建议
    recommendations.append("建议制定详细的工艺路线卡，明确各工序的加工参数")
    recommendations.append("对于关键尺寸和表面粗糙度要求高的特征，应增加检测工序")
    recommendations.append("加工过程中应充分冷却润滑，延长刀具寿命")
    
    # 如果没有生成具体建议，则提供通用建议
    if not recommendations:
        recommendations = [
            "建议根据零件材料选择合适的刀具材料和切削参数",
            "制定合理的加工顺序，减少装夹次数",
            "对于复杂特征建议采用CAM软件进行刀路仿真验证",
            "关键尺寸建议设计专用检具进行检测"
        ]
    
    return recommendations


# 页面底部信息
st.markdown("---")
st.caption("CAM特征识别系统 v1.0 | 基于Trimesh和机器学习的智能特征识别")