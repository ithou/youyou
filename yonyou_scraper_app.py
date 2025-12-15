#!/usr/bin/env python3
"""
用友安全中心数据采集工具 - 可执行版本
双击运行，自动采集所有数据
"""

import sys
import os

# 确保在exe模式下也能正确找到资源
if getattr(sys, 'frozen', False):
    os.chdir(os.path.dirname(sys.executable))

from yonyou_security_scraper_v2 import YonyouSecurityScraperV2


def main():
    print()
    print("=" * 60)
    print("       用友安全中心数据采集工具 v2.0")
    print("=" * 60)
    print()
    print("  本工具将自动采集:")
    print("  - 安全补丁 (约340条)")
    print("  - 安全通告 (约490条)")
    print()
    print("  输出文件将保存到当前目录的 data 文件夹")
    print()
    print("-" * 60)

    # 询问用户是否开始
    try:
        choice = input("  按 Enter 开始采集，输入 q 退出: ").strip().lower()
        if choice == 'q':
            print("\n  已取消，再见！")
            input("\n  按 Enter 关闭窗口...")
            return
    except EOFError:
        pass

    print()

    # 运行爬虫（使用5线程）
    try:
        scraper = YonyouSecurityScraperV2(max_workers=5)
        scraper.run()

        print()
        print("=" * 60)
        print("  数据文件已保存到 data 文件夹:")
        print("  - security_patches.json / .xlsx")
        print("  - security_notices.json / .xlsx")
        print("=" * 60)

    except KeyboardInterrupt:
        print("\n\n  用户中断，已停止采集。")
    except Exception as e:
        print(f"\n  发生错误: {e}")

    # 等待用户确认后关闭
    print()
    input("  按 Enter 关闭窗口...")


if __name__ == '__main__':
    main()
