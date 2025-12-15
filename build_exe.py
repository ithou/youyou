#!/usr/bin/env python3
"""
打包脚本 - 将用友安全采集工具打包成exe
运行: python build_exe.py
"""

import subprocess
import sys
import os

def main():
    print("=" * 50)
    print("  用友安全采集工具 - 打包脚本")
    print("=" * 50)
    print()

    # 检查 PyInstaller 是否安装
    try:
        import PyInstaller
        print(f"  ✓ PyInstaller 已安装 (版本: {PyInstaller.__version__})")
    except ImportError:
        print("  ✗ PyInstaller 未安装，正在安装...")
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'pyinstaller'])
        print("  ✓ PyInstaller 安装完成")

    print()
    print("  开始打包...")
    print()

    # PyInstaller 打包命令
    cmd = [
        sys.executable, '-m', 'PyInstaller',
        '--onefile',                          # 单文件模式
        '--name', 'yonyou_scraper',           # 输出文件名
        '--console',                          # 控制台模式（显示进度条）
        '--clean',                            # 清理临时文件
        '--noconfirm',                        # 不询问确认
        # 隐式导入（确保所有依赖都被打包）
        '--hidden-import', 'requests',
        '--hidden-import', 'pandas',
        '--hidden-import', 'bs4',
        '--hidden-import', 'tqdm',
        '--hidden-import', 'openpyxl',
        '--hidden-import', 'lxml',
        # 添加数据文件
        '--add-data', f'yonyou_security_scraper_v2.py{os.pathsep}.',
        # 入口脚本
        'yonyou_scraper_app.py'
    ]

    try:
        subprocess.check_call(cmd)
        print()
        print("=" * 50)
        print("  ✓ 打包成功!")
        print()
        print("  输出文件: dist/yonyou_scraper.exe")
        print()
        print("  使用方法:")
        print("  1. 将 dist/yonyou_scraper.exe 复制到任意目录")
        print("  2. 双击运行即可采集数据")
        print("  3. 数据将保存到 exe 所在目录的 data 文件夹")
        print("=" * 50)
    except subprocess.CalledProcessError as e:
        print(f"  ✗ 打包失败: {e}")
        return 1

    return 0


if __name__ == '__main__':
    sys.exit(main())
