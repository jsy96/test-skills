#!/usr/bin/env python3
"""
轨道坐标完整转换工作流
轨道六根数 -> J2000 ECI -> WGS84 ECEF -> 经纬度 (BLH)
"""

import os
import sys
import subprocess
import shutil
import argparse
from pathlib import Path


def run_command(cmd, description):
    """执行命令并显示进度"""
    print(f"\n[{description}]")
    print(f"执行: {' '.join(cmd)}")

    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        print(f"错误: 命令执行失败")
        print(result.stderr)
        return False

    # 显示输出
    if result.stdout:
        for line in result.stdout.split('\n'):
            if '转换完成' in line or '完成' in line or '输出文件' in line:
                print(f"  {line}")

    return True


def main():
    parser = argparse.ArgumentParser(
        description='轨道坐标完整转换工作流：轨道六根数 -> J2000 ECI -> WGS84 ECEF -> 经纬度'
    )
    parser.add_argument('input_file', help='轨道六根数输入文件')
    parser.add_argument('output_file', nargs='?', help='经纬度输出文件 (默认: input_file_blh.txt)')
    parser.add_argument('--temp-dir', default=None, help='临时目录 (默认: .temp)')
    parser.add_argument('--keep-temp', action='store_true', help='保留临时文件')
    parser.add_argument('--ref-year', type=int, default=2010, help='参考年份 (默认: 2010)')
    parser.add_argument('--eop-xp', type=float, default=0.122798, help='EOP 极移 X (角秒)')
    parser.add_argument('--eop-yp', type=float, default=0.316777, help='EOP 极移 Y (角秒)')
    parser.add_argument('--eop-ut1utc', type=float, default=0.0769848, help='EOP UT1-UTC (秒)')

    args = parser.parse_args()

    # 路径处理
    input_path = Path(args.input_file).resolve()
    if not input_path.exists():
        print(f"错误: 输入文件不存在: {input_path}")
        sys.exit(1)

    # 设置输出文件
    if args.output_file:
        output_path = Path(args.output_file).resolve()
    else:
        output_path = input_path.parent / f"{input_path.stem}_blh.txt"

    # 设置临时目录
    if args.temp_dir:
        temp_dir = Path(args.temp_dir).resolve()
    else:
        temp_dir = input_path.parent / ".temp"

    # 创建临时目录
    temp_dir.mkdir(parents=True, exist_ok=True)

    print("=" * 50)
    print("轨道坐标完整转换工作流")
    print("=" * 50)
    print(f"输入文件: {input_path}")
    print(f"输出文件: {output_path}")
    print(f"临时目录: {temp_dir}")
    print()

    # 中间文件路径
    step1_output = temp_dir / "step1_j2000.txt"
    step2_output = temp_dir / "step2_wgs84.txt"

    try:
        # 步骤1: 轨道六根数 -> J2000 ECI
        cmd1 = [
            "python",
            "D:/cc/test2/refly-test/convert_gnss.py",
            str(input_path),
            str(step1_output),
            "classic",
            "--ref-year", str(args.ref_year)
        ]

        if not run_command(cmd1, "步骤 1/3: 轨道六根数 -> J2000 ECI"):
            sys.exit(1)

        print(f"  中间文件: {step1_output}")

        # 步骤2: J2000 ECI -> WGS84 ECEF
        cmd2 = [
            "python",
            "D:/cc/test2/refly-test/convert_to_wgs84.py",
            str(step1_output),
            str(step2_output),
            "--eop",
            str(args.eop_xp),
            str(args.eop_yp),
            str(args.eop_ut1utc)
        ]

        if not run_command(cmd2, "步骤 2/3: J2000 ECI -> WGS84 ECEF"):
            sys.exit(1)

        print(f"  中间文件: {step2_output}")

        # 步骤3: WGS84 ECEF -> 经纬度 (BLH)
        cmd3 = [
            "node",
            "D:/cc/test2/test-skill/convert_xyz_to_blh.js",
            str(step2_output),
            str(output_path)
        ]

        if not run_command(cmd3, "步骤 3/3: WGS84 ECEF -> 经纬度 (BLH)"):
            sys.exit(1)

        print(f"  输出文件: {output_path}")

        # 完成
        print("\n" + "=" * 50)
        print("转换完成！")
        print("=" * 50)
        print(f"最终输出: {output_path}")

        # 显示统计
        with open(output_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            print(f"数据行数: {len(lines) - 1} 条")

        # 清理临时文件
        if not args.keep_temp:
            print(f"\n清理临时文件: {temp_dir}")
            shutil.rmtree(temp_dir)
        else:
            print(f"\n保留临时文件: {temp_dir}")

    except Exception as e:
        print(f"\n错误: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
