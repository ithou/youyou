#!/usr/bin/env python3
"""
测试脚本 - 只爬取少量数据验证功能
"""

import requests
import json


def test_patch_api():
    """测试安全补丁API"""
    print("=== 测试安全补丁API ===")
    url = "https://security.yonyou.com/web-api/web/notice/patch/page"
    headers = {
        'Accept': 'application/json, text/plain, */*',
        'Content-Type': 'application/json;charset=UTF-8',
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
    }
    payload = {
        "pageNo": 1,
        "pageSize": 3,
        "patchName": "",
        "versionsNumber": "",
        "strTime": "",
        "endTime": "",
        "riskLevel": "",
        "productLine": ""
    }

    try:
        response = requests.post(url, json=payload, headers=headers, timeout=30)
        print(f"HTTP状态码: {response.status_code}")
        response.raise_for_status()

        data = response.json()
        print(f"返回的code: {data.get('code')}")

        # code=0表示成功
        if data.get('code') == 0:
            records = data.get('data', {}).get('list', [])
            print(f"获取到 {len(records)} 条记录")
            if records:
                print(f"\n第一条记录:")
                print(json.dumps(records[0], ensure_ascii=False, indent=2))

            # 测试获取详情
            if records:
                identifier = records[0].get('identifier')
                print(f"\n=== 测试获取补丁详情 (identifier={identifier}) ===")
                detail_url = f"https://security.yonyou.com/web-api/web/notice/patch/get"
                detail_response = requests.get(detail_url, params={'identifier': identifier}, headers=headers, timeout=30)
                detail_data = detail_response.json()
                print(f"详情返回的code: {detail_data.get('code')}")
                if detail_data.get('code') == 0:
                    print("详情获取成功")
                    detail = detail_data.get('data', {})
                    print(f"详情字段: {list(detail.keys())}")
        else:
            print(f"API返回错误: {data.get('msg')}")
        return True
    except Exception as e:
        print(f"测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_notice_api():
    """测试安全通告API"""
    print("\n=== 测试安全通告API ===")
    url = "https://security.yonyou.com/web-api/web/notice/security/page"
    headers = {
        'Accept': 'application/json, text/plain, */*',
        'Content-Type': 'application/json;charset=UTF-8',
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
        'Referer': 'https://security.yonyou.com/',
        'Origin': 'https://security.yonyou.com'
    }
    payload = {
        "pageNo": 1,
        "pageSize": 3,
        "noticeName": "",
        "versionsNumber": "",
        "strTime": "",
        "endTime": "",
        "riskLevel": ""
    }

    try:
        response = requests.post(url, json=payload, headers=headers, timeout=30)
        print(f"HTTP状态码: {response.status_code}")
        response.raise_for_status()

        data = response.json()
        print(f"返回的code: {data.get('code')}")

        if data.get('code') == 0:
            records = data.get('data', {}).get('list', [])
            print(f"获取到 {len(records)} 条记录")
            if records:
                print(f"\n第一条记录:")
                print(json.dumps(records[0], ensure_ascii=False, indent=2))

            # 测试获取详情
            if records:
                identifier = records[0].get('identifier')
                print(f"\n=== 测试获取通告详情 (identifier={identifier}) ===")
                detail_url = f"https://security.yonyou.com/web-api/web/notice/security/get"
                detail_response = requests.get(detail_url, params={'identifier': identifier}, headers=headers, timeout=30)
                detail_data = detail_response.json()
                print(f"详情返回的code: {detail_data.get('code')}")
                if detail_data.get('code') == 0:
                    print("详情获取成功")
                    content = detail_data.get('data', {}).get('noticeContent', '')
                    print(f"HTML内容长度: {len(content)} 字符")
                    print(f"HTML内容预览:\n{content[:500]}...")
        else:
            print(f"API返回错误: {data.get('msg')}")
        return True
    except Exception as e:
        print(f"测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == '__main__':
    print("=" * 60)
    print("API测试脚本")
    print("=" * 60)

    test_patch_api()
    test_notice_api()

    print("\n" + "=" * 60)
    print("测试完成")
    print("=" * 60)
