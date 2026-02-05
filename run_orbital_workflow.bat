@echo off
REM 轨道坐标完整转换工作流
REM 轨道六根数 -> J2000 ECI -> WGS84 ECEF -> 经纬度 (BLH)

setlocal enabledelayedexpansion

REM 检查参数
if "%1"=="" (
    echo 用法: run_orbital_workflow.bat ^<input_file^> [output_file] [temp_dir]
    echo   input_file : 轨道六根数输入文件
    echo   output_file: 经纬度输出文件 (默认: input_file_blh.txt)
    echo   temp_dir   : 临时目录 (默认: .temp)
    exit /b 1
)

set INPUT_FILE=%1
set OUTPUT_FILE=%2
set TEMP_DIR=%3

REM 设置默认值
if "%OUTPUT_FILE%"=="" set OUTPUT_FILE=%~dpn1_blh.txt
if "%TEMP_DIR%"=="" set TEMP_DIR=%~dp1.temp

REM 创建临时目录
if not exist "%TEMP_DIR%" mkdir "%TEMP_DIR%"

echo ========================================
echo 轨道坐标完整转换工作流
echo ========================================
echo 输入文件: %INPUT_FILE%
echo 输出文件: %OUTPUT_FILE%
echo 临时目录: %TEMP_DIR%
echo.

REM 步骤1: 轨道六根数 -> J2000 ECI
echo [步骤 1/3] 轨道六根数 -^> J2000 ECI 状态矢量...
python D:/cc/test2/refly-test/convert_gnss.py "%INPUT_FILE%" "%TEMP_DIR%/step1_j2000.txt" classic --ref-year 2010
if errorlevel 1 (
    echo 错误: 步骤1 失败
    exit /b 1
)
echo 完成: %TEMP_DIR%/step1_j2000.txt
echo.

REM 步骤2: J2000 ECI -> WGS84 ECEF
echo [步骤 2/3] J2000 ECI -^> WGS84 ECEF 状态矢量...
python D:/cc/test2/refly-test/convert_to_wgs84.py "%TEMP_DIR%/step1_j2000.txt" "%TEMP_DIR%/step2_wgs84.txt" --eop 0.122798 0.316777 0.0769848
if errorlevel 1 (
    echo 错误: 步骤2 失败
    exit /b 1
)
echo 完成: %TEMP_DIR%/step2_wgs84.txt
echo.

REM 步骤3: WGS84 ECEF -> 经纬度 (BLH)
echo [步骤 3/3] WGS84 ECEF -^> 经纬度 (BLH)...
node D:/cc/test2/test-skill/convert_xyz_to_blh.js "%TEMP_DIR%/step2_wgs84.txt" "%OUTPUT_FILE%"
if errorlevel 1 (
    echo 错误: 步骤3 失败
    exit /b 1
)
echo 完成: %OUTPUT_FILE%
echo.

REM 完成
echo ========================================
echo 转换完成！
echo ========================================
echo 最终输出: %OUTPUT_FILE%
echo.

REM 清理临时文件（可选）
REM if exist "%TEMP_DIR%" rmdir /s /q "%TEMP_DIR%"

endlocal
