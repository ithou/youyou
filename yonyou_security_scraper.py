#!/usr/bin/env python3
"""
用友安全网站数据爬虫
爬取安全补丁和安全通告数据
"""

import requests
import json
import pandas as pd
from bs4 import BeautifulSoup
from datetime import datetime
import time
import os


class YonyouSecurityScraper:
    def __init__(self):
        self.base_url = "https://security.yonyou.com"
        self.headers = {
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'zh-CN,zh;q=0.9',
            'Content-Type': 'application/json;charset=UTF-8',
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
            'Referer': 'https://security.yonyou.com/',
            'Origin': 'https://security.yonyou.com'
        }
        self.output_dir = "data"
        os.makedirs(self.output_dir, exist_ok=True)

    def fetch_patch_list(self):
        """获取安全补丁列表"""
        print("正在获取安全补丁列表...")
        url = f"{self.base_url}/web-api/web/notice/patch/page"
        payload = {
            "pageNo": 1,
            "pageSize": 99999,
            "patchName": "",
            "versionsNumber": "",
            "strTime": "",
            "endTime": "",
            "riskLevel": "",
            "productLine": ""
        }

        try:
            response = requests.post(url, json=payload, headers=self.headers, timeout=30)
            response.raise_for_status()
            data = response.json()

            if data.get('code') == 0:
                records = data.get('data', {}).get('list', [])
                print(f"获取到 {len(records)} 条安全补丁记录")
                return records
            else:
                print(f"API返回失败: {data.get('msg')}")
                return []
        except Exception as e:
            print(f"获取补丁列表失败: {e}")
            return []

    def fetch_patch_detail(self, identifier):
        """获取单个安全补丁详情"""
        url = f"{self.base_url}/web-api/web/notice/patch/get"
        params = {'identifier': identifier}

        try:
            response = requests.get(url, params=params, headers=self.headers, timeout=30)
            response.raise_for_status()
            data = response.json()

            if data.get('code') == 0:
                return data.get('data', {})
            else:
                print(f"获取详情失败 (identifier={identifier}): {data.get('msg')}")
                return None
        except Exception as e:
            print(f"获取详情失败 (identifier={identifier}): {e}")
            return None

    def process_patches(self):
        """处理所有安全补丁数据"""
        print("\n=== 开始处理安全补丁数据 ===")

        # 获取列表
        patch_list = self.fetch_patch_list()
        if not patch_list:
            print("没有获取到补丁列表")
            return []

        # 获取每个补丁的详细信息
        all_patches = []
        for idx, patch in enumerate(patch_list, 1):
            identifier = patch.get('identifier')
            print(f"处理 {idx}/{len(patch_list)}: {patch.get('patchName', 'Unknown')}")

            detail = self.fetch_patch_detail(identifier)
            if detail:
                # 合并列表和详情数据
                merged_data = {**patch, **detail}
                all_patches.append(merged_data)
            else:
                all_patches.append(patch)

            # 避免请求过快
            time.sleep(0.5)

        return all_patches

    def fetch_notice_list(self):
        """获取安全通告列表"""
        print("\n=== 开始获取安全通告列表 ===")
        url = f"{self.base_url}/web-api/web/notice/page"
        payload = {
            "pageNo": 1,
            "pageSize": 99999,
            "productLine": "",
            "notice": ""
        }

        try:
            response = requests.post(url, json=payload, headers=self.headers, timeout=30)
            response.raise_for_status()
            data = response.json()

            if data.get('code') == 0:
                records = data.get('data', {}).get('list', [])
                print(f"获取到 {len(records)} 条安全通告记录")
                return records
            else:
                print(f"API返回失败: {data.get('msg')}")
                return []
        except Exception as e:
            print(f"获取通告列表失败: {e}")
            return []

    def fetch_notice_detail(self, notice_id):
        """获取单个安全通告详情并解析HTML"""
        url = f"{self.base_url}/web-api/web/notice/get"
        params = {'id': notice_id}

        try:
            response = requests.get(url, params=params, headers=self.headers, timeout=30)
            data = response.json()

            if data.get('code') != 0:
                print(f"获取详情失败 (id={notice_id}): {data.get('msg')}")
                return None

            detail = data.get('data', {})

            # 解析HTML字段并提取链接和文本
            parsed_data = {
                '漏洞概述': '',
                '影响版本': '',
                '修复方案': '',
                '漏洞得分': detail.get('cvssScore', ''),
                '更新记录': [],
                '致谢': '',
                '链接列表': []
            }

            all_links = []

            # 解析漏洞描述
            description_html = detail.get('description', '')
            if description_html:
                soup = BeautifulSoup(description_html, 'html.parser')
                parsed_data['漏洞概述'] = soup.get_text(separator='\n', strip=True)
                for a_tag in soup.find_all('a', href=True):
                    all_links.append({'text': a_tag.get_text(strip=True), 'url': a_tag['href']})

            # 解析影响版本
            versions_html = detail.get('versions', '')
            if versions_html:
                soup = BeautifulSoup(versions_html, 'html.parser')
                parsed_data['影响版本'] = soup.get_text(separator='\n', strip=True)
                for a_tag in soup.find_all('a', href=True):
                    all_links.append({'text': a_tag.get_text(strip=True), 'url': a_tag['href']})

            # 解析修复方案
            solution_html = detail.get('solution', '')
            if solution_html:
                soup = BeautifulSoup(solution_html, 'html.parser')
                parsed_data['修复方案'] = soup.get_text(separator='\n', strip=True)
                for a_tag in soup.find_all('a', href=True):
                    all_links.append({'text': a_tag.get_text(strip=True), 'url': a_tag['href']})

            # 解析致谢信息
            thanks_info = detail.get('thanksInfo', '')
            if thanks_info:
                if isinstance(thanks_info, str):
                    soup = BeautifulSoup(thanks_info, 'html.parser')
                    parsed_data['致谢'] = soup.get_text(separator='\n', strip=True)
                else:
                    parsed_data['致谢'] = str(thanks_info)

            # 处理更新记录
            update_records = detail.get('updateRelRespVOS', [])
            if update_records:
                parsed_data['更新记录'] = update_records

            parsed_data['链接列表'] = all_links
            detail['parsed_content'] = parsed_data

            return detail
        except Exception as e:
            print(f"获取详情失败 (id={notice_id}): {e}")
            return None

    def process_notices(self):
        """处理所有安全通告数据"""
        print("\n=== 开始处理安全通告数据 ===")

        # 获取列表
        notice_list = self.fetch_notice_list()
        if not notice_list:
            print("没有获取到通告列表")
            return []

        # 获取每个通告的详细信息
        all_notices = []
        for idx, notice in enumerate(notice_list, 1):
            notice_id = notice.get('id')
            print(f"处理 {idx}/{len(notice_list)}: {notice.get('notice', 'Unknown')}")

            detail = self.fetch_notice_detail(notice_id)
            if detail:
                # 合并列表和详情数据
                merged_data = {**notice, **detail}
                all_notices.append(merged_data)
            else:
                all_notices.append(notice)

            # 避免请求过快
            time.sleep(0.5)

        return all_notices

    def save_to_json(self, data, filename):
        """保存为JSON文件"""
        filepath = os.path.join(self.output_dir, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"已保存JSON文件: {filepath}")

    def save_to_excel(self, data, filename, sheet_name='Sheet1'):
        """保存为Excel文件"""
        filepath = os.path.join(self.output_dir, filename)

        # 展平嵌套数据用于Excel
        flattened_data = []
        for item in data:
            flat_item = {}
            for key, value in item.items():
                if isinstance(value, (dict, list)):
                    flat_item[key] = json.dumps(value, ensure_ascii=False)
                else:
                    flat_item[key] = value
            flattened_data.append(flat_item)

        df = pd.DataFrame(flattened_data)
        df.to_excel(filepath, index=False, sheet_name=sheet_name)
        print(f"已保存Excel文件: {filepath}")

    def run(self):
        """运行爬虫"""
        print("=" * 60)
        print("用友安全网站数据爬虫")
        print("=" * 60)

        # 处理安全补丁
        patches = self.process_patches()
        if patches:
            self.save_to_json(patches, 'security_patches.json')
            self.save_to_excel(patches, 'security_patches.xlsx', '安全补丁')
            print(f"\n安全补丁数据处理完成，共 {len(patches)} 条记录")

        # 处理安全通告
        notices = self.process_notices()
        if notices:
            self.save_to_json(notices, 'security_notices.json')
            self.save_to_excel(notices, 'security_notices.xlsx', '安全通告')
            print(f"\n安全通告数据处理完成，共 {len(notices)} 条记录")

        print("\n" + "=" * 60)
        print("爬虫执行完成！")
        print(f"所有数据已保存到 {self.output_dir} 目录")
        print("=" * 60)


if __name__ == '__main__':
    scraper = YonyouSecurityScraper()
    scraper.run()
