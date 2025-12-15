#!/usr/bin/env python3
"""
生成样本数据 V2 - 多线程 + 进度条 + 反爬策略
"""

import requests
import json
import pandas as pd
from bs4 import BeautifulSoup
import time
import os
import random
from concurrent.futures import ThreadPoolExecutor, as_completed
from threading import Lock, Semaphore
from tqdm import tqdm
from datetime import datetime


class AntiCrawlStrategy:
    """反爬策略类"""

    # User-Agent 池
    USER_AGENTS = [
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:121.0) Gecko/20100101 Firefox/121.0',
        'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Edge/120.0.0.0 Safari/537.36',
    ]

    def __init__(self, min_delay=0.3, max_delay=1.0, max_retries=3, max_concurrent=5):
        """
        初始化反爬策略
        :param min_delay: 最小请求间隔(秒)
        :param max_delay: 最大请求间隔(秒)
        :param max_retries: 最大重试次数
        :param max_concurrent: 最大并发数
        """
        self.min_delay = min_delay
        self.max_delay = max_delay
        self.max_retries = max_retries
        self.semaphore = Semaphore(max_concurrent)  # 控制并发数
        self.request_lock = Lock()  # 请求锁
        self.last_request_time = 0

    def get_random_ua(self):
        """获取随机 User-Agent"""
        return random.choice(self.USER_AGENTS)

    def random_delay(self):
        """随机延迟"""
        delay = random.uniform(self.min_delay, self.max_delay)
        time.sleep(delay)

    def smart_delay(self):
        """智能延迟 - 确保请求间隔"""
        with self.request_lock:
            now = time.time()
            elapsed = now - self.last_request_time
            min_interval = random.uniform(self.min_delay, self.max_delay)

            if elapsed < min_interval:
                time.sleep(min_interval - elapsed)

            self.last_request_time = time.time()

    def request_with_retry(self, method, url, session, **kwargs):
        """
        带重试的请求
        :param method: 'get' 或 'post'
        :param url: 请求URL
        :param session: requests.Session对象
        :param kwargs: 其他请求参数
        :return: Response对象或None
        """
        for attempt in range(self.max_retries):
            try:
                with self.semaphore:  # 控制并发
                    self.smart_delay()  # 智能延迟

                    # 更新 User-Agent
                    if 'headers' in kwargs:
                        kwargs['headers']['User-Agent'] = self.get_random_ua()

                    if method.lower() == 'get':
                        response = session.get(url, **kwargs)
                    else:
                        response = session.post(url, **kwargs)

                    response.raise_for_status()
                    return response

            except requests.exceptions.RequestException as e:
                if attempt < self.max_retries - 1:
                    # 指数退避
                    wait_time = (2 ** attempt) + random.uniform(0, 1)
                    time.sleep(wait_time)
                else:
                    return None
        return None


class YonyouSampleScraperV2:
    def __init__(self, sample_size=10, max_workers=5):
        """
        初始化爬虫
        :param sample_size: 样本数量
        :param max_workers: 最大线程数
        """
        self.base_url = "https://security.yonyou.com"
        self.output_dir = "data"
        self.sample_size = sample_size
        self.max_workers = max_workers
        self.yunxunjian_data = None

        # 初始化反爬策略
        self.anti_crawl = AntiCrawlStrategy(
            min_delay=0.2,
            max_delay=0.8,
            max_retries=3,
            max_concurrent=max_workers
        )

        # 创建 Session 复用连接
        self.session = requests.Session()
        self.session.headers.update({
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'zh-CN,zh;q=0.9',
            'Content-Type': 'application/json;charset=UTF-8',
            'Referer': 'https://security.yonyou.com/',
            'Origin': 'https://security.yonyou.com'
        })

        # 线程安全的数据存储
        self.data_lock = Lock()

        os.makedirs(self.output_dir, exist_ok=True)

    def parse_html(self, html_content):
        """解析HTML内容为纯文本"""
        if not html_content:
            return ''
        soup = BeautifulSoup(html_content, 'html.parser')
        return soup.get_text(separator='\n', strip=True)

    def timestamp_to_date(self, timestamp):
        """时间戳转换为日期字符串"""
        if not timestamp:
            return ''
        try:
            if timestamp > 10000000000:
                timestamp = timestamp / 1000
            dt = datetime.fromtimestamp(timestamp)
            return dt.strftime('%Y-%m-%d %H:%M:%S')
        except:
            return str(timestamp)

    def format_acquisition_method(self, path_url, identifier):
        """格式化获取途径"""
        if not path_url:
            return '请查看漏洞概述'

        if path_url.startswith('http://') or path_url.startswith('https://'):
            patch_page_url = f"https://security.yonyou.com/#/patchInfo?identifier={identifier}"
            return f"补丁页面: {patch_page_url}\n下载链接: {path_url}"

        return path_url

    def fetch_patch_detail(self, patch):
        """获取单个补丁详情（线程安全）"""
        identifier = patch.get('identifier')
        detail_url = f"{self.base_url}/web-api/web/notice/patch/get"

        response = self.anti_crawl.request_with_retry(
            'get', detail_url,
            self.session,
            params={'identifier': identifier},
            headers=self.session.headers.copy(),
            timeout=30
        )

        if not response:
            return None

        try:
            detail_data = response.json()
            detail = detail_data.get('data', {}) if detail_data.get('code') == 0 else {}

            # 解析补丁包列表
            patch_list = []
            for p in detail.get('patchRespVOS', []):
                patch_list.append({
                    'patch_name': p.get('patchName', ''),
                    'patch_encoding': p.get('patchEncoding', ''),
                    'file_name': p.get('fileName', ''),
                    'file_url': p.get('fileUrl', ''),
                })

            return {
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
            return None

    def fetch_notice_detail(self, notice):
        """获取单个通告详情（线程安全）"""
        notice_id = notice.get('id')
        detail_url = f"{self.base_url}/web-api/web/notice/get"

        response = self.anti_crawl.request_with_retry(
            'get', detail_url,
            self.session,
            params={'id': notice_id},
            headers=self.session.headers.copy(),
            timeout=30
        )

        if not response:
            return None

        try:
            detail_data = response.json()
            detail = detail_data.get('data', {}) if detail_data.get('code') == 0 else {}

            # 提取更新记录
            update_records = []
            for record in detail.get('updateRelRespVOS', []):
                update_records.append({
                    'version': record.get('versionNumber', ''),
                    'description': record.get('description', ''),
                    'status': record.get('status', ''),
                    'publish_time': self.timestamp_to_date(record.get('publishTime', ''))
                })

            statement = '本文件按"原样"提供，不承诺任何明示、默示和法定的担保，包括（但不限于）对适销性、适用性及不侵权的担保。在任何情况下，用友网络科技股份有限公司，或其直接或间接控制的子公司，或其供应商，对任何损失，包括直接，间接，偶然，必然的商业利润损失或特殊损失均不承担责任。您以任何方式使用本文件所产生的一切法律责任由您自行承担。用友可以随时对本文件所载的内容和信息进行修改或更新。'

            return {
                'notice_title': notice.get('notice', ''),
                'publish_time': self.timestamp_to_date(notice.get('publishTime', '')),
                'product_line': notice.get('productLineName', ''),
                'risk_level': notice.get('riskLevelName', ''),
                'is_zero_day': notice.get('isZeroDay', ''),
                'identifier': notice.get('identifier', ''),
                'vulnerability_description': self.parse_html(detail.get('description', '')),
                'affected_versions': self.parse_html(detail.get('versions', '')),
                'fix_solution': self.parse_html(detail.get('solution', '')),
                'update_records': update_records,
                'acquisition_method': self.format_acquisition_method(detail.get('pathUrl'), notice.get('identifier', '')),
                'cvss_score': detail.get('cvssScore', ''),
                'vulnerability_source': detail.get('loopholeSources', ''),
                'statement': statement,
                'acknowledgement': self.parse_html(detail.get('thanksInfo', '')),
            }
        except:
            return None

    def fetch_patch_sample(self):
        """多线程获取安全补丁样本"""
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

        # 获取列表
        response = self.anti_crawl.request_with_retry(
            'post', url,
            self.session,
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

            # 多线程获取详情
            all_patches = []

            with tqdm(total=total, desc="🔧 安全补丁", unit="条",
                      bar_format='{l_bar}{bar:30}{r_bar}{bar:-10b}',
                      colour='cyan') as pbar:

                with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
                    futures = {executor.submit(self.fetch_patch_detail, patch): patch for patch in records}

                    for future in as_completed(futures):
                        result = future.result()
                        if result:
                            with self.data_lock:
                                all_patches.append(result)
                        pbar.update(1)

            return all_patches

        except Exception as e:
            print(f"❌ 解析失败: {e}")
            return []

    def fetch_notice_sample(self):
        """多线程获取安全通告样本"""
        url = f"{self.base_url}/web-api/web/notice/page"
        payload = {
            "pageNo": 1,
            "pageSize": self.sample_size,
            "productLine": "",
            "notice": ""
        }

        # 获取列表
        response = self.anti_crawl.request_with_retry(
            'post', url,
            self.session,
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
            total = len(records)

            if total == 0:
                return []

            # 多线程获取详情
            all_notices = []

            with tqdm(total=total, desc="📢 安全通告", unit="条",
                      bar_format='{l_bar}{bar:30}{r_bar}{bar:-10b}',
                      colour='green') as pbar:

                with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
                    futures = {executor.submit(self.fetch_notice_detail, notice): notice for notice in records}

                    for future in as_completed(futures):
                        result = future.result()
                        if result:
                            with self.data_lock:
                                all_notices.append(result)
                        pbar.update(1)

            return all_notices

        except Exception as e:
            print(f"❌ 解析失败: {e}")
            return []

    def save_to_json(self, data, filename):
        """保存为JSON文件"""
        filepath = os.path.join(self.output_dir, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"  ✅ JSON: {filepath}")

    def save_patches_to_excel(self, patches, filename):
        """保存安全补丁到Excel"""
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
        """保存安全通告到Excel"""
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
        """打印横幅"""
        banner = """
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║     🛡️  用友安全中心数据采集工具 V2.0                         ║
║                                                              ║
║     ⚡ 多线程加速  |  🎯 智能反爬  |  📊 进度可视化           ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
        """
        print(banner)

    def print_config(self):
        """打印配置信息"""
        print(f"📋 配置信息:")
        print(f"   • 样本数量: {self.sample_size} 条")
        print(f"   • 并发线程: {self.max_workers} 个")
        print(f"   • 请求延迟: {self.anti_crawl.min_delay}~{self.anti_crawl.max_delay} 秒")
        print(f"   • 输出目录: {self.output_dir}/")
        print()

    def run(self):
        """运行样本数据采集"""
        start_time = time.time()

        self.print_banner()
        self.print_config()

        # 采集补丁样本
        print("━" * 50)
        patches = self.fetch_patch_sample()
        if patches:
            print(f"\n📦 保存补丁数据 ({len(patches)}条):")
            self.save_to_json(patches, 'sample_patches_v2.json')
            self.save_patches_to_excel(patches, 'sample_patches_v2.xlsx')
        print()

        # 采集通告样本
        print("━" * 50)
        notices = self.fetch_notice_sample()
        if notices:
            print(f"\n📦 保存通告数据 ({len(notices)}条):")
            self.save_to_json(notices, 'sample_notices_v2.json')
            self.save_notices_to_excel(notices, 'sample_notices_v2.xlsx')

        # 统计信息
        elapsed = time.time() - start_time
        print()
        print("━" * 50)
        print(f"✨ 采集完成!")
        print(f"   • 补丁: {len(patches)} 条")
        print(f"   • 通告: {len(notices)} 条")
        print(f"   • 耗时: {elapsed:.2f} 秒")
        print("━" * 50)


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description='用友安全中心数据采集工具')
    parser.add_argument('-n', '--num', type=int, default=10, help='样本数量 (默认: 10)')
    parser.add_argument('-w', '--workers', type=int, default=5, help='并发线程数 (默认: 5)')

    args = parser.parse_args()

    scraper = YonyouSampleScraperV2(sample_size=args.num, max_workers=args.workers)
    scraper.run()
