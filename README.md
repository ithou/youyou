# 用友安全网站数据爬虫

爬取用友安全网站（https://security.yonyou.com）的安全补丁和安全通告数据。

## 功能特性

- **安全补丁数据采集**：通过API获取所有安全补丁信息和详情（共341条）
- **安全通告数据采集**：通过API获取列表并解析HTML内容，提取结构化数据（共489条）
- **多格式输出**：同时生成JSON和Excel格式的数据文件
- **HTML内容解析**：自动解析HTML字段，提取纯文本和链接信息

## 数据字段

### 安全补丁
包含以下字段：
- **基础信息**：补丁名称（patchName）、产品线（productLine）、风险等级（riskLevel）、版本号（versionsNumber）
- **详细信息**：漏洞描述（description）、解决方案（solution）、影响版本（versions）、发布时间（publishTime）
- **补丁文件**：补丁响应信息（patchRespVOS）包含下载链接等

### 安全通告
包含以下字段：
- **基础信息**：通告标题（notice）、产品线（productLine）、风险等级（riskLevel）、发布时间（publishTime）
- **漏洞信息**：CVSS评分（cvssScore）、是否0day（isZeroDay）、漏洞标识（identifier）
- **详细内容**：漏洞描述（description）、影响版本（versions）、修复方案（solution）、致谢信息（thanksInfo）
- **更新记录**：版本更新记录（updateRelRespVOS）
- **解析内容**（parsed_content）：
  - 漏洞概述（纯文本）
  - 影响版本（纯文本）
  - 修复方案（纯文本）
  - 漏洞得分
  - 更新记录
  - 致谢
  - 链接列表（提取所有URL）

## 安装依赖

```bash
pip install -r requirements.txt
```

依赖包：
- `requests` - HTTP请求
- `pandas` - 数据处理和Excel导出
- `beautifulsoup4` - HTML解析
- `openpyxl` - Excel文件操作

## 使用方法

### 1. 生成样本数据（推荐先测试）

快速生成10条样本数据用于测试：

```bash
python generate_samples.py
```

输出文件：
- `data/sample_patches.json` - 10条安全补丁样本（JSON）
- `data/sample_patches.xlsx` - 10条安全补丁样本（Excel）
- `data/sample_notices.json` - 10条安全通告样本（JSON）
- `data/sample_notices.xlsx` - 10条安全通告样本（Excel）

### 2. 爬取完整数据

爬取所有安全补丁和安全通告数据：

```bash
python yonyou_security_scraper.py
```

⚠️ **注意**：完整爬取需要较长时间（约10-15分钟），因为包含：
- 341条安全补丁 + 详情
- 489条安全通告 + 详情
- 每次请求间隔0.5秒（防止请求过快）

输出文件：
- `data/security_patches.json` - 所有安全补丁数据
- `data/security_patches.xlsx` - 所有安全补丁数据
- `data/security_notices.json` - 所有安全通告数据
- `data/security_notices.xlsx` - 所有安全通告数据

### 3. 测试脚本

测试API连接和数据解析功能：

```bash
# 测试原始API
python test_api.py

# 测试爬虫功能
python test_scraper.py
```

## 数据结构示例

### 安全通告JSON结构

```json
{
  "id": 755,
  "notice": "关于U9 cloudERP报表接口存在BinaryFormatter反序列化漏洞的安全通告",
  "productLine": "4",
  "cvssScore": "7.5",
  "isZeroDay": "是",
  "publishTime": "2025-12-09",
  "description": "<p>漏洞描述HTML...</p>",
  "solution": "<p>修复方案HTML...</p>",
  "versions": "<p>影响版本HTML...</p>",
  "parsed_content": {
    "漏洞概述": "纯文本内容...",
    "影响版本": "纯文本内容...",
    "修复方案": "纯文本内容...",
    "漏洞得分": "7.5",
    "更新记录": [...],
    "链接列表": [
      {"text": "链接文字", "url": "https://..."}
    ]
  }
}
```

## 项目文件说明

- `yonyou_security_scraper.py` - 主爬虫程序（完整版）
- `generate_samples.py` - 样本数据生成器（快速测试）
- `test_api.py` - API测试脚本
- `test_scraper.py` - 爬虫功能测试脚本
- `requirements.txt` - Python依赖包列表
- `CLAUDE.md` - 项目需求文档
- `data/` - 数据输出目录

## 技术实现

### API端点

**安全补丁：**
- 列表：`POST /web-api/web/notice/patch/page`
- 详情：`GET /web-api/web/notice/patch/get?identifier={identifier}`

**安全通告：**
- 列表：`POST /web-api/web/notice/page`
- 详情：`GET /web-api/web/notice/get?id={id}`

### HTML解析

使用BeautifulSoup4解析HTML字段：
- 提取纯文本内容（去除HTML标签）
- 提取所有超链接及链接文本
- 保留原始HTML内容供参考

## 注意事项

- 爬虫会自动控制请求频率（每次请求间隔0.5秒）
- 如遇网络问题，请检查网络连接或稍后重试
- Excel文件中的复杂数据（字典、列表）会以JSON字符串形式存储
- 建议先运行样本生成器测试功能，再爬取完整数据
- 数据量较大时，JSON文件可能达到数MB，请确保磁盘空间充足

## 数据统计

- 安全补丁：341条记录
- 安全通告：489条记录
- 总计：830条安全信息
