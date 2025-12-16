#!/usr/bin/env python3
"""
用友安全中心数据采集工具 - 可执行版本
双击运行，自动采集所有数据
"""

import sys
import os
import re

# 确保在exe模式下也能正确找到资源
if getattr(sys, 'frozen', False):
    os.chdir(os.path.dirname(sys.executable))

from yonyou_security_scraper_v2 import YonyouSecurityScraperV2


def validate_date(date_str):
    """验证日期格式 YYYY-MM-DD"""
    if not date_str:
        return True
    pattern = r'^\d{4}-\d{2}-\d{2}$'
    return bool(re.match(pattern, date_str))


def main():
    print()
    print("=" * 60)
    print("       用友安全中心数据采集工具 v2.0")
    print("=" * 60)
    print()
    print("  本工具将自动采集:")
    print("  - 安全补丁")
    print("  - 安全通告")
    print()
    print("  输出文件将保存到当前目录的 data 文件夹")
    print()
    print("-" * 60)

    # 询问时间范围
    print()
    print("  时间筛选 (留空表示不限制):")
    print()

    try:
        start_date = input("  开始日期 (格式 YYYY-MM-DD，如 2024-01-01): ").strip()
        if start_date and not validate_date(start_date):
            print("  ⚠️ 日期格式错误，将采集全部数据")
            start_date = None

        end_date = input("  结束日期 (格式 YYYY-MM-DD，如 2024-12-31): ").strip()
        if end_date and not validate_date(end_date):
            print("  ⚠️ 日期格式错误，将采集全部数据")
            end_date = None

    except EOFError:
        start_date = None
        end_date = None

    print()
    print("-" * 60)

    # 显示配置
    if start_date or end_date:
        start_str = start_date or "最早"
        end_str = end_date or "最新"
        print(f"  📅 时间范围: {start_str} ~ {end_str}")
    else:
        print("  📅 时间范围: 全部数据")

    print()

    # 确认开始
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
        scraper = YonyouSecurityScraperV2(
            max_workers=5,
            start_date=start_date or None,
            end_date=end_date or None
        )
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
