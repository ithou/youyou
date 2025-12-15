# 用友安全网站数据爬虫 V2

爬取用友安全网站（https://security.yonyou.com）的安全补丁和安全通告数据。

## 🎯 V2版本更新

### 主要改进
- ✅ **优化数据结构**：按照标准格式重新设计字段
- ✅ **英文字段名**：JSON使用英文字段，便于程序处理
- ✅ **中文表头**：Excel使用中文表头，便于阅读
- ✅ **完整字段说明**：提供详细的字段说明文档
- ✅ **HTML解析优化**：自动解析HTML内容为纯文本

### 数据格式对比
| 版本 | JSON字段 | Excel表头 | 特点 |
|-----|---------|----------|-----|
| V1 | 中文 | 中文 | 基础版本 |
| V2 | 英文 | 中文 | 标准化、易于集成 |

---

## 📊 数据字段

### 安全补丁字段
| Excel表头（中文） | JSON字段（英文） | 说明 |
|-----------------|----------------|------|
| 补丁名称 | patch_name | 补丁的完整名称 |
| 产品线 | product_line | 所属产品线 |
| 风险等级 | risk_level | 严重/高危/中危/低危 |
| 发布时间 | publish_time | 发布时间戳 |
| 影响版本 | affected_versions | 受影响版本列表 |
| 解决方案 | solution | 修复步骤 |
| 补丁包列表 | patch_list | 补丁文件信息（JSON数组） |
| 操作说明 | operation_instructions | 操作详细说明 |

### 安全通告字段
| Excel表头（中文） | JSON字段（英文） | 说明 |
|-----------------|----------------|------|
| 通告标题 | notice_title | 通告的完整标题 |
| 产品线 | product_line | 所属产品线 |
| 风险等级 | risk_level | 严重/高危/中危/低危 |
| 是否0day | is_zero_day | 是/否 |
| 漏洞描述 | vulnerability_description | 漏洞详细描述 |
| 影响版本 | affected_versions | 受影响版本 |
| 修复方案 | fix_solution | 修复方案 |
| 更新记录 | update_records | 版本更新记录（JSON数组） |
| 获取途径 | acquisition_method | 补丁获取方式 |
| 漏洞得分 | cvss_score | CVSS评分 |
| 漏洞来源 | vulnerability_source | 漏洞来源 |
| 声明 | statement | 免责声明 |
| 致谢 | acknowledgement | 致谢信息 |

📖 详细字段说明请查看：[FIELDS_DOCUMENTATION.md](FIELDS_DOCUMENTATION.md)

---

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

依赖包：
- `requests` - HTTP请求
- `pandas` - 数据处理
- `beautifulsoup4` - HTML解析
- `openpyxl` - Excel文件操作

### 2. 生成样本数据（推荐）

快速生成10条样本数据验证功能：

```bash
python generate_samples_v2.py
```

输出文件：
- `data/sample_patches_v2.json` - 补丁样本JSON
- `data/sample_patches_v2.xlsx` - 补丁样本Excel
- `data/sample_notices_v2.json` - 通告样本JSON
- `data/sample_notices_v2.xlsx` - 通告样本Excel

### 3. 爬取完整数据

爬取所有数据（需10-15分钟）：

```bash
python yonyou_security_scraper_v2.py
```

输出文件：
- `data/security_patches.json` - 所有补丁JSON
- `data/security_patches.xlsx` - 所有补丁Excel
- `data/security_notices.json` - 所有通告JSON
- `data/security_notices.xlsx` - 所有通告Excel

---

## 📖 使用示例

### Python读取JSON数据

```python
import json

# 读取安全补丁
with open('data/sample_patches_v2.json', 'r', encoding='utf-8') as f:
    patches = json.load(f)

for patch in patches:
    print(f"补丁名称: {patch['patch_name']}")
    print(f"风险等级: {patch['risk_level']}")
    print(f"影响版本: {patch['affected_versions']}")
    print(f"补丁包数量: {len(patch['patch_list'])}")
    print("---")
```

### Python读取Excel数据

```python
import pandas as pd

# 读取安全通告
df = pd.read_excel('data/sample_notices_v2.xlsx')

# 筛选高危漏洞
high_risk = df[df['风险等级'] == '高危']
print(f"高危漏洞数量: {len(high_risk)}")

# 按产品线分组
by_product = df.groupby('产品线').size()
print("各产品线通告数量:")
print(by_product)
```

---

## 📁 项目文件说明

### 核心程序
- `yonyou_security_scraper_v2.py` - 主爬虫程序（V2版本）
- `generate_samples_v2.py` - 样本数据生成器（V2版本）

### 文档
- `README.md` - 使用说明（本文件）
- `FIELDS_DOCUMENTATION.md` - 字段详细说明
- `VALIDATION_REPORT.md` - 数据格式验证报告
- `CLAUDE.md` - 项目需求文档

### 测试脚本
- `test_api.py` - API连接测试
- `test_scraper.py` - 爬虫功能测试

### 旧版本（V1）
- `yonyou_security_scraper.py` - V1版本爬虫
- `generate_samples.py` - V1版本样本生成器

---

## 🔍 数据结构示例

### 安全补丁JSON示例

```json
{
  "patch_name": "U8CRM存在SQL注入漏洞的安全补丁251120",
  "product_line": "U8+",
  "risk_level": "高危",
  "publish_time": 1763626174000,
  "affected_versions": "V18, V16.5, V16.1, V16.0, V15.1, V13",
  "solution": "第一步：在配置文件尾部追加如下段落...",
  "patch_list": [
    {
      "patch_name": "补丁名称",
      "patch_encoding": "补丁编号",
      "file_name": "文件名.zip",
      "file_url": "https://yonyoupatch-prod-bucket..."
    }
  ],
  "operation_instructions": "U8+ CRM产品存在SQL注入漏洞..."
}
```

### 安全通告JSON示例

```json
{
  "notice_title": "关于U9 cloudERP报表接口存在BinaryFormatter反序列化漏洞的安全通告",
  "product_line": "U9_cloud",
  "risk_level": "高危",
  "is_zero_day": "是",
  "identifier": "e5c5a346696a472e9df4125f7e4dcf35",
  "vulnerability_description": "U9团队在获知报表接口存在...",
  "affected_versions": "U9C企业版、U9C标准版...",
  "fix_solution": "1、加密逻辑加固\n补丁信息：...",
  "update_records": [
    {
      "version": "1.0",
      "description": "初始发布;",
      "status": "1",
      "publish_time": 1765271431000
    }
  ],
  "cvss_score": "7.5",
  "vulnerability_source": null,
  "statement": "",
  "acknowledgement": ""
}
```

---

## 🔧 技术实现

### API端点

**安全补丁：**
- 列表：`POST https://security.yonyou.com/web-api/web/notice/patch/page`
- 详情：`GET https://security.yonyou.com/web-api/web/notice/patch/get?identifier={identifier}`

**安全通告：**
- 列表：`POST https://security.yonyou.com/web-api/web/notice/page`
- 详情：`GET https://security.yonyou.com/web-api/web/notice/get?id={id}`

### HTML解析

使用BeautifulSoup4解析HTML字段：
- 自动去除HTML标签，提取纯文本
- 保留换行和段落结构
- 提取所有超链接及链接文本

---

## ⚙️ 高级用法

### 自定义样本数量

```python
from generate_samples_v2 import YonyouSampleScraperV2

# 生成50条样本
scraper = YonyouSampleScraperV2(sample_size=50)
scraper.run()
```

### 时间戳转换

```python
from datetime import datetime

# 将时间戳转换为日期
timestamp = 1763626174000
date = datetime.fromtimestamp(timestamp / 1000)
print(date.strftime('%Y-%m-%d %H:%M:%S'))
# 输出: 2025-11-20 14:16:14
```

---

## ⚠️ 注意事项

1. **请求频率**：爬虫自动控制请求频率（每次间隔0.5秒），请勿修改
2. **网络稳定性**：如遇网络问题，请检查连接或稍后重试
3. **数据完整性**：完整爬取需要较长时间，建议先测试样本数据
4. **编码格式**：所有文件使用UTF-8编码
5. **Excel数组字段**：补丁包列表、更新记录等数组字段在Excel中以JSON字符串存储

---

## 📊 数据统计

- 安全补丁：**341条**记录
- 安全通告：**489条**记录
- 总计：**830条**安全信息

---

## 📞 技术支持

如有问题，请查看：
- 字段说明：`FIELDS_DOCUMENTATION.md`
- 验证报告：`VALIDATION_REPORT.md`
- 原始需求：`CLAUDE.md`

---

## 📝 更新日志

### V2.0 (2025-12-15)
- ✅ 重新设计数据结构
- ✅ JSON字段使用英文命名
- ✅ Excel表头使用中文
- ✅ 添加完整的字段说明文档
- ✅ 优化HTML解析逻辑
- ✅ 添加数据验证报告

### V1.0 (2025-12-15)
- ✅ 基础爬虫功能
- ✅ 支持安全补丁和安全通告
- ✅ 输出JSON和Excel格式
