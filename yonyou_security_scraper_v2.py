#!/usr/bin/env python3
"""
用友安全网站数据爬虫 V2
多线程 + 单一进度条 + 反爬策略 + 智能获取途径解析
"""

import requests
import json
import pandas as pd
from bs4 import BeautifulSoup
from datetime import datetime
import time
import os
import random
from concurrent.futures import ThreadPoolExecutor, as_completed
from threading import Lock, Semaphore
from tqdm import tqdm
import argparse


class AntiCrawlStrategy:
    """反爬策略类"""

    USER_AGENTS = [
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0',
        'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    ]

    def __init__(self, min_delay=0.2, max_delay=0.6, max_retries=3, max_concurrent=5):
        self.min_delay = min_delay
        self.max_delay = max_delay
        self.max_retries = max_retries
        self.semaphore = Semaphore(max_concurrent)
        self.request_lock = Lock()
        self.last_request_time = 0

    def get_random_ua(self):
        return random.choice(self.USER_AGENTS)

    def smart_delay(self):
        with self.request_lock:
            now = time.time()
            elapsed = now - self.last_request_time
            min_interval = random.uniform(self.min_delay, self.max_delay)
            if elapsed < min_interval:
                time.sleep(min_interval - elapsed)
            self.last_request_time = time.time()

    def request_with_retry(self, method, url, session, **kwargs):
        for attempt in range(self.max_retries):
            try:
                with self.semaphore:
                    self.smart_delay()
                    if 'headers' in kwargs:
                        kwargs['headers']['User-Agent'] = self.get_random_ua()
                    if method.lower() == 'get':
                        response = session.get(url, **kwargs)
                    else:
                        response = session.post(url, **kwargs)
                    response.raise_for_status()
                    return response
            except requests.exceptions.RequestException:
                if attempt < self.max_retries - 1:
                    wait_time = (2 ** attempt) + random.uniform(0, 1)
                    time.sleep(wait_time)
                else:
                    return None
        return None


class YonyouSecurityScraperV2:
    def __init__(self, max_workers=5, start_date=None, end_date=None):
        """
        初始化爬虫
        :param max_workers: 并发线程数
        :param start_date: 开始日期 (格式: YYYY-MM-DD)
        :param end_date: 结束日期 (格式: YYYY-MM-DD)
        """
        self.base_url = "https://security.yonyou.com"
        self.output_dir = "data"
        self.max_workers = max_workers
        self.start_date = start_date or ""
        self.end_date = end_date or ""
        self.yunxunjian_data = None

        # 反爬策略
        self.anti_crawl = AntiCrawlStrategy(
            min_delay=0.15,
            max_delay=0.5,
            max_retries=3,
            max_concurrent=max_workers
        )

        # Session复用
        self.session = requests.Session()
        self.session.headers.update({
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'zh-CN,zh;q=0.9',
            'Content-Type': 'application/json;charset=UTF-8',
            'Referer': 'https://security.yonyou.com/',
            'Origin': 'https://security.yonyou.com'
        })

        # 线程锁
        self.data_lock = Lock()
        self.progress_lock = Lock()

        os.makedirs(self.output_dir, exist_ok=True)

    # ==================== 工具方法 ====================

    def parse_html(self, html_content):
        """解析HTML为纯文本"""
        if not html_content:
            return ''
        soup = BeautifulSoup(html_content, 'html.parser')
        return soup.get_text(separator='\n', strip=True)

    def timestamp_to_date(self, timestamp):
        """时间戳转日期"""
        if not timestamp:
            return ''
        try:
            if timestamp > 10000000000:
                timestamp = timestamp / 1000
            return datetime.fromtimestamp(timestamp).strftime('%Y-%m-%d %H:%M:%S')
        except:
            return str(timestamp)

    def fetch_yunxunjian_data(self):
        """获取云巡检工具数据（缓存）"""
        if self.yunxunjian_data is not None:
            return self.yunxunjian_data

        url = f"{self.base_url}/web-api/web/notice/yunxunjian/list"
        try:
            response = self.anti_crawl.request_with_retry(
                'get', url, self.session,
                headers=self.session.headers.copy(),
                timeout=30
            )
            if response:
                data = response.json()
                if data.get('code') == 0:
                    self.yunxunjian_data = data.get('data', [])
                else:
                    self.yunxunjian_data = []
            else:
                self.yunxunjian_data = []
        except:
            self.yunxunjian_data = []
        return self.yunxunjian_data

    def format_yunxunjian_table(self):
        """格式化云巡检工具表格"""
        yunxunjian = self.fetch_yunxunjian_data()
        if not yunxunjian:
            return ''

        lines = ['系统环境\t链接\t唯一识别码']
        for item in yunxunjian:
            system_type = item.get('systemType', '')
            file_url = item.get('fileUrl', '')
            foreign_key = item.get('foreignKey', '')
            lines.append(f"{system_type}\t{file_url}\t{foreign_key}")

        return '\n'.join(lines)

    def format_acquisition_method(self, path_url, identifier, product_line):
        """
        格式化获取途径
        1. pathUrl是URL → 补丁页面 + 下载链接
        2. pathUrl是文本 → 直接返回
        3. pathUrl为空 + productLine=2 (NC/NCC/BIP) → 云巡检工具表格
        4. pathUrl为空 + 其他productLine → 请查看漏洞概述
        """
        # 情况1: 有pathUrl且是URL
        if path_url and (path_url.startswith('http://') or path_url.startswith('https://')):
            patch_page_url = f"https://security.yonyou.com/#/patchInfo?identifier={identifier}"
            return f"补丁页面: {patch_page_url}\n下载链接: {path_url}"

        # 情况2: pathUrl是文本（非URL）
        if path_url:
            return path_url

        # 情况3: pathUrl为空，根据productLine判断
        # productLine=2 表示 NC/NCC/BIP 产品线，需要显示云巡检工具表格
        if str(product_line) == '2':
            return self.format_yunxunjian_table()

        # 情况4: 其他产品线，返回默认文本
        return '请查看漏洞概述'

    # ==================== 安全补丁 ====================

    def fetch_patch_detail(self, patch, pbar):
        """获取单个补丁详情"""
        identifier = patch.get('identifier')
        detail_url = f"{self.base_url}/web-api/web/notice/patch/get"

        response = self.anti_crawl.request_with_retry(
            'get', detail_url, self.session,
            params={'identifier': identifier},
            headers=self.session.headers.copy(),
            timeout=30
        )

        result = None
        if response:
            try:
                detail_data = response.json()
                detail = detail_data.get('data', {}) if detail_data.get('code') == 0 else {}

                patch_list = []
                for p in detail.get('patchRespVOS', []):
                    patch_list.append({
                        'patch_name': p.get('patchName', ''),
                        'patch_encoding': p.get('patchEncoding', ''),
                        'file_name': p.get('fileName', ''),
                        'file_url': p.get('fileUrl', ''),
                    })

                result = {
                    'patch_name': patch.get('patchName', ''),
                    'product_line': patch.get('productLineName', ''),
                    'risk_level': patch.get('riskLevelName', ''),
                    'publish_time': self.timestamp_to_date(detail.get('publishTime', '')),
                    'affected_versions': self.parse_html(detail.get('versions', '')),
                    'solution': self.parse_html(detail.get('solution', '')),
                    'patch_list': patch_list,
                    'vulnerability_description': self.parse_html(detail.get('description', '')),
                }
            except:
                pass

        with self.progress_lock:
            pbar.update(1)

        return result

    def process_patches(self):
        """多线程处理安全补丁"""
        url = f"{self.base_url}/web-api/web/notice/patch/page"
        payload = {
            "pageNo": 1, "pageSize": 99999,
            "patchName": "", "versionsNumber": "",
            "strTime": self.start_date,
            "endTime": self.end_date,
            "riskLevel": "", "productLine": ""
        }

        response = self.anti_crawl.request_with_retry(
            'post', url, self.session,
            json=payload,
            headers=self.session.headers.copy(),
            timeout=30
        )

        if not response:
            print("❌ 获取补丁列表失败")
            return []

        try:
            data = response.json()
            if data.get('code') != 0:
                return []

            records = data.get('data', {}).get('list', [])
            total = len(records)
            if total == 0:
                return []

            all_patches = []

            with tqdm(total=total, desc="🔧 采集安全补丁", unit="条",
                      bar_format='{l_bar}{bar:40}{r_bar}',
                      colour='cyan', ncols=100) as pbar:

                with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
                    futures = [executor.submit(self.fetch_patch_detail, patch, pbar) for patch in records]

                    for future in as_completed(futures):
                        result = future.result()
                        if result:
                            with self.data_lock:
                                all_patches.append(result)

            return all_patches

        except Exception as e:
            print(f"❌ 处理补丁失败: {e}")
            return []

    # ==================== 安全通告 ====================

    def fetch_notice_detail(self, notice, pbar):
        """获取单个通告详情"""
        notice_id = notice.get('id')
        detail_url = f"{self.base_url}/web-api/web/notice/get"

        response = self.anti_crawl.request_with_retry(
            'get', detail_url, self.session,
            params={'id': notice_id},
            headers=self.session.headers.copy(),
            timeout=30
        )

        result = None
        if response:
            try:
                detail_data = response.json()
                detail = detail_data.get('data', {}) if detail_data.get('code') == 0 else {}

                update_records = []
                for record in detail.get('updateRelRespVOS', []):
                    update_records.append({
                        'version': record.get('versionNumber', ''),
                        'description': record.get('description', ''),
                        'status': record.get('status', ''),
                        'publish_time': self.timestamp_to_date(record.get('publishTime', ''))
                    })

                statement = '本文件按"原样"提供，不承诺任何明示、默示和法定的担保，包括（但不限于）对适销性、适用性及不侵权的担保。在任何情况下，用友网络科技股份有限公司，或其直接或间接控制的子公司，或其供应商，对任何损失，包括直接，间接，偶然，必然的商业利润损失或特殊损失均不承担责任。您以任何方式使用本文件所产生的一切法律责任由您自行承担。用友可以随时对本文件所载的内容和信息进行修改或更新。'

                # 获取途径 - 需要传入productLine来判断是否显示云巡检表格
                acquisition = self.format_acquisition_method(
                    detail.get('pathUrl'),
                    notice.get('identifier', ''),
                    detail.get('productLine', '')
                )

                notice_title = notice.get('notice', '')
                product_line_name = notice.get('productLineName', '')

                result = {
                    'notice_title': notice_title,
                    'publish_time': self.timestamp_to_date(notice.get('publishTime', '')),
                    'product_line': product_line_name,
                    'risk_level': notice.get('riskLevelName', ''),
                    'is_zero_day': notice.get('isZeroDay', ''),
                    'identifier': notice.get('identifier', ''),
                    'vulnerability_description': self.parse_html(detail.get('description', '')),
                    'affected_versions': self.parse_html(detail.get('versions', '')),
                    'fix_solution': self.parse_html(detail.get('solution', '')),
                    'update_records': update_records,
                    'acquisition_method': acquisition,
                    'cvss_score': detail.get('cvssScore', ''),
                    'vulnerability_source': detail.get('loopholeSources', ''),
                    'statement': statement,
                    'acknowledgement': self.parse_html(detail.get('thanksInfo', '')),
                }
            except:
                pass

        with self.progress_lock:
            pbar.update(1)

        return result

    def filter_by_date(self, records, date_field='publishTime'):
        """按日期筛选记录"""
        if not self.start_date and not self.end_date:
            return records

        filtered = []
        for record in records:
            pub_time = record.get(date_field)
            if not pub_time:
                continue

            # 转换时间戳为日期字符串
            if isinstance(pub_time, (int, float)):
                if pub_time > 10000000000:
                    pub_time = pub_time / 1000
                pub_date = datetime.fromtimestamp(pub_time).strftime('%Y-%m-%d')
            else:
                pub_date = str(pub_time)[:10]

            # 检查是否在范围内
            if self.start_date and pub_date < self.start_date:
                continue
            if self.end_date and pub_date > self.end_date:
                continue

            filtered.append(record)

        return filtered

    def process_notices(self):
        """多线程处理安全通告"""
        url = f"{self.base_url}/web-api/web/notice/page"
        payload = {
            "pageNo": 1, "pageSize": 99999,
            "productLine": "", "notice": ""
        }

        response = self.anti_crawl.request_with_retry(
            'post', url, self.session,
            json=payload,
            headers=self.session.headers.copy(),
            timeout=30
        )

        if not response:
            print("❌ 获取通告列表失败")
            return []

        try:
            data = response.json()
            if data.get('code') != 0:
                return []

            records = data.get('data', {}).get('list', [])

            # 按日期筛选
            records = self.filter_by_date(records, 'publishTime')

            total = len(records)
            if total == 0:
                return []

            all_notices = []

            with tqdm(total=total, desc="📢 采集安全通告", unit="条",
                      bar_format='{l_bar}{bar:40}{r_bar}',
                      colour='green', ncols=100) as pbar:

                with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
                    futures = [executor.submit(self.fetch_notice_detail, notice, pbar) for notice in records]

                    for future in as_completed(futures):
                        result = future.result()
                        if result:
                            with self.data_lock:
                                all_notices.append(result)

            return all_notices

        except Exception as e:
            print(f"❌ 处理通告失败: {e}")
            return []

    # ==================== 数据保存 ====================

    def save_to_json(self, data, filename):
        filepath = os.path.join(self.output_dir, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"  ✅ JSON: {filepath}")

    def save_patches_to_excel(self, patches, filename):
        filepath = os.path.join(self.output_dir, filename)
        flattened_data = []
        for patch in patches:
            flat_item = {
                '补丁名称': patch.get('patch_name', ''),
                '产品线': patch.get('product_line', ''),
                '风险等级': patch.get('risk_level', ''),
                '发布时间': patch.get('publish_time', ''),
                '影响版本': patch.get('affected_versions', ''),
                '解决方案': patch.get('solution', ''),
                '补丁包列表': json.dumps(patch.get('patch_list', []), ensure_ascii=False),
                '漏洞描述': patch.get('vulnerability_description', ''),
            }
            flattened_data.append(flat_item)
        df = pd.DataFrame(flattened_data)
        df.to_excel(filepath, index=False, sheet_name='安全补丁')
        print(f"  ✅ Excel: {filepath}")

    def save_notices_to_excel(self, notices, filename):
        filepath = os.path.join(self.output_dir, filename)
        flattened_data = []
        for notice in notices:
            flat_item = {
                '通告标题': notice.get('notice_title', ''),
                '发布时间': notice.get('publish_time', ''),
                '产品线': notice.get('product_line', ''),
                '风险等级': notice.get('risk_level', ''),
                '是否0day': notice.get('is_zero_day', ''),
                '漏洞描述': notice.get('vulnerability_description', ''),
                '影响版本': notice.get('affected_versions', ''),
                '修复方案': notice.get('fix_solution', ''),
                '更新记录': json.dumps(notice.get('update_records', []), ensure_ascii=False),
                '获取途径': notice.get('acquisition_method', ''),
                '漏洞得分': notice.get('cvss_score', ''),
                '漏洞来源': notice.get('vulnerability_source', ''),
                '声明': notice.get('statement', ''),
                '致谢': notice.get('acknowledgement', ''),
            }
            flattened_data.append(flat_item)
        df = pd.DataFrame(flattened_data)
        df.to_excel(filepath, index=False, sheet_name='安全通告')
        print(f"  ✅ Excel: {filepath}")

    def print_banner(self):
        banner = """
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║      🛡️  用友安全中心数据采集工具 V2.0                        ║
║                                                              ║
║      ⚡ 多线程加速  |  🎯 智能反爬  |  📊 单一进度条          ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝"""
        print(banner)

    def run(self):
        """运行爬虫"""
        start_time = time.time()
        self.print_banner()

        # 显示配置信息
        time_range = ""
        if self.start_date or self.end_date:
            start_str = self.start_date or "最早"
            end_str = self.end_date or "最新"
            time_range = f", 时间范围={start_str} ~ {end_str}"

        print(f"\n📋 配置: 并发线程={self.max_workers}, 输出目录={self.output_dir}/{time_range}")
        print("━" * 60)

        # 处理补丁
        patches = self.process_patches()
        if patches:
            print(f"\n📦 保存补丁数据 ({len(patches)}条):")
            self.save_to_json(patches, 'security_patches.json')
            self.save_patches_to_excel(patches, 'security_patches.xlsx')

        print()

        # 处理通告
        notices = self.process_notices()
        if notices:
            print(f"\n📦 保存通告数据 ({len(notices)}条):")
            self.save_to_json(notices, 'security_notices.json')
            self.save_notices_to_excel(notices, 'security_notices.xlsx')

        # 统计
        elapsed = time.time() - start_time
        print("\n" + "━" * 60)
        print(f"✨ 采集完成!")
        print(f"   • 安全补丁: {len(patches)} 条")
        print(f"   • 安全通告: {len(notices)} 条")
        print(f"   • 总耗时: {elapsed:.1f} 秒")
        print("━" * 60)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='用友安全中心数据采集工具')
    parser.add_argument('-w', '--workers', type=int, default=5, help='并发线程数 (默认: 5)')
    parser.add_argument('-s', '--start', type=str, default=None, help='开始日期 (格式: YYYY-MM-DD)')
    parser.add_argument('-e', '--end', type=str, default=None, help='结束日期 (格式: YYYY-MM-DD)')
    args = parser.parse_args()

    scraper = YonyouSecurityScraperV2(
        max_workers=args.workers,
        start_date=args.start,
        end_date=args.end
    )
    scraper.run()
