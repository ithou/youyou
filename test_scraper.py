#!/usr/bin/env python3
"""
测试脚本 - 测试更新后的爬虫
"""

from yonyou_security_scraper import YonyouSecurityScraper


def test_patches():
    """测试安全补丁"""
    print("=" * 60)
    print("测试安全补丁爬取")
    print("=" * 60)

    scraper = YonyouSecurityScraper()

    # 获取列表
    patch_list = scraper.fetch_patch_list()
    print(f"\n获取到 {len(patch_list)} 条补丁记录")

    if patch_list:
        # 测试获取第一条详情
        first_patch = patch_list[0]
        identifier = first_patch.get('identifier')
        print(f"\n测试获取第一条补丁详情: {first_patch.get('patchName')}")
        detail = scraper.fetch_patch_detail(identifier)
        if detail:
            print(f"详情字段: {list(detail.keys())[:10]}...")
            print("✓ 补丁详情获取成功")
        else:
            print("✗ 补丁详情获取失败")


def test_notices():
    """测试安全通告"""
    print("\n" + "=" * 60)
    print("测试安全通告爬取")
    print("=" * 60)

    scraper = YonyouSecurityScraper()

    # 获取列表
    notice_list = scraper.fetch_notice_list()
    print(f"\n获取到 {len(notice_list)} 条通告记录")

    if notice_list:
        # 测试获取第一条详情
        first_notice = notice_list[0]
        notice_id = first_notice.get('id')
        print(f"\n测试获取第一条通告详情: {first_notice.get('notice')}")
        print(f"ID: {notice_id}")
        detail = scraper.fetch_notice_detail(notice_id)
        if detail:
            print(f"详情字段: {list(detail.keys())}")
            if 'parsed_content' in detail:
                print(f"\n解析内容板块: {list(detail['parsed_content'].keys())}")
                parsed = detail['parsed_content']
                print(f"\n漏洞概述预览: {parsed['漏洞概述'][:200]}...")
                print(f"影响版本: {parsed['影响版本'][:100]}...")
                print(f"链接数量: {len(parsed['链接列表'])}")
            print("✓ 通告详情获取成功")
        else:
            print("✗ 通告详情获取失败")


if __name__ == '__main__':
    test_patches()
    test_notices()

    print("\n" + "=" * 60)
    print("测试完成")
    print("=" * 60)
