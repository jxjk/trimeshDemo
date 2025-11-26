@echo off
echo iFlow CLI - CAM特征识别系统
echo.

:menu
echo ================================
echo 1. 启动基础Web界面 (Streamlit)
echo 2. 启动完整CAM评估界面 (Streamlit)
echo 3. 设置API密钥
echo 4. 查看API密钥状态
echo 5. 验证API密钥
echo 6. 清除API密钥
echo 7. 退出
echo ================================
set /p choice="请选择操作 (1-7): "

if "%choice%"=="1" goto start_basic_ui
if "%choice%"=="2" goto start_full_ui
if "%choice%"=="3" goto set_key
if "%choice%"=="4" goto get_key
if "%choice%"=="5" goto validate_key
if "%choice%"=="6" goto clear_key
if "%choice%"=="7" goto exit

echo 无效选择，请重新输入。
goto menu

:start_basic_ui
echo 启动基础Web界面...
start "" cmd /c "streamlit run ui\cam_feature_ui.py"
goto menu

:start_full_ui
echo 启动完整CAM评估界面...
start "" cmd /c "streamlit run ui\full_cam_assessment_ui.py"
goto menu

:set_key
python utils\iflow_cli.py set
pause
goto menu

:get_key
python utils\iflow_cli.py get
pause
goto menu

:validate_key
python utils\iflow_cli.py validate
pause
goto menu

:clear_key
python utils\iflow_cli.py clear
pause
goto menu

:exit
echo 谢谢使用！
exit /b