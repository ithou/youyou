#!/usr/bin/env python3
"""
生成样本数据 - 只爬取少量数据用于测试
"""

import requests
import json
import pandas as pd
from bs4 import BeautifulSoup
import time
import os


class YonyouSampleScraper:
    def __init__(self, sample_size=10):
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
        self.sample_size = sample_size
        os.makedirs(self.output_dir, exist_ok=True)

    def fetch_patch_sample(self):
        """获取安全补丁样本数据"""
        print(f"\n=== 获取 {self.sample_size} 条安全补丁样本 ===")
        url = f"{self.base_url}/web-api/web/notice/patch/page"
        payload = {
            "pageNo": 1,
            "pageSize": self.sample_size,
            "patchName": "",
            "versionsNumber": "",
            "strTime": "",
            "endTime": "",
            "riskLevel": "",
            "productLine": ""
        }

        try:
            response = requests.post(url, json=payload, headers=self.headers, timeout=30)
            data = response.json()

            if data.get('code') == 0:
                records = data.get('data', {}).get('list', [])
                print(f"获取到 {len(records)} 条记录")

                # 获取每条的详情
                all_patches = []
                for idx, patch in enumerate(records, 1):
                    identifier = patch.get('identifier')
                    print(f"  处理 {idx}/{len(records)}: {patch.get('patchName')}")

                    detail_url = f"{self.base_url}/web-api/web/notice/patch/get"
                    detail_response = requests.get(detail_url, params={'identifier': identifier}, headers=self.headers, timeout=30)
                    detail_data = detail_response.json()

                    if detail_data.get('code') == 0:
                        detail = detail_data.get('data', {})
                        merged = {**patch, **detail}
                        all_patches.append(merged)
                    else:
                        all_patches.append(patch)

                    time.sleep(0.5)

                return all_patches
            return []
        except Exception as e:
            print(f"获取失败: {e}")
            return []

    def fetch_notice_sample(self):
        """获取安全通告样本数据"""
        print(f"\n=== 获取 {self.sample_size} 条安全通告样本 ===")
        url = f"{self.base_url}/web-api/web/notice/page"
        payload = {
            "pageNo": 1,
            "pageSize": self.sample_size,
            "productLine": "",
            "notice": ""
        }

        try:
            response = requests.post(url, json=payload, headers=self.headers, timeout=30)
            data = response.json()

            if data.get('code') == 0:
                records = data.get('data', {}).get('list', [])
                print(f"获取到 {len(records)} 条记录")

                # 获取每条的详情
                all_notices = []
                for idx, notice in enumerate(records, 1):
                    notice_id = notice.get('id')
                    print(f"  处理 {idx}/{len(records)}: {notice.get('notice')}")

                    detail_url = f"{self.base_url}/web-api/web/notice/get"
                    detail_response = requests.get(detail_url, params={'id': notice_id}, headers=self.headers, timeout=30)
                    detail_data = detail_response.json()

                    if detail_data.get('code') == 0:
                        detail = detail_data.get('data', {})

                        # 解析HTML内容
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

                        # 解析各个HTML字段
                        for field_name, field_key in [('漏洞概述', 'description'), ('影响版本', 'versions'), ('修复方案', 'solution')]:
                            html_content = detail.get(field_key, '')
                            if html_content:
                                soup = BeautifulSoup(html_content, 'html.parser')
                                parsed_data[field_name] = soup.get_text(separator='\n', strip=True)
                                for a_tag in soup.find_all('a', href=True):
                                    all_links.append({'text': a_tag.get_text(strip=True), 'url': a_tag['href']})

                        # 致谢信息
                        thanks_info = detail.get('thanksInfo', '')
                        if thanks_info:
                            if isinstance(thanks_info, str):
                                soup = BeautifulSoup(thanks_info, 'html.parser')
                                parsed_data['致谢'] = soup.get_text(separator='\n', strip=True)
                            else:
                                parsed_data['致谢'] = str(thanks_info)

                        # 更新记录
                        update_records = detail.get('updateRelRespVOS', [])
                        if update_records:
                            parsed_data['更新记录'] = update_records

                        parsed_data['链接列表'] = all_links
                        detail['parsed_content'] = parsed_data

                        merged = {**notice, **detail}
                        all_notices.append(merged)
                    else:
                        all_notices.append(notice)

                    time.sleep(0.5)

                return all_notices
            return []
        except Exception as e:
            print(f"获取失败: {e}")
            return []

    def save_to_json(self, data, filename):
        """保存为JSON文件"""
        filepath = os.path.join(self.output_dir, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"✓ 已保存JSON文件: {filepath}")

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
        print(f"✓ 已保存Excel文件: {filepath}")

    def run(self):
        """运行样本数据采集"""
        print("=" * 60)
        print(f"用友安全网站数据采集 (样本模式: {self.sample_size}条)")
        print("=" * 60)

        # 采集补丁样本
        patches = self.fetch_patch_sample()
        if patches:
            self.save_to_json(patches, 'sample_patches.json')
            self.save_to_excel(patches, 'sample_patches.xlsx', '安全补丁样本')

        # 采集通告样本
        notices = self.fetch_notice_sample()
        if notices:
            self.save_to_json(notices, 'sample_notices.json')
            self.save_to_excel(notices, 'sample_notices.xlsx', '安全通告样本')

        print("\n" + "=" * 60)
        print("样本数据采集完成！")
        print(f"输出目录: {self.output_dir}")
        print("=" * 60)


if __name__ == '__main__':
    scraper = YonyouSampleScraper(sample_size=10)
    scraper.run()
