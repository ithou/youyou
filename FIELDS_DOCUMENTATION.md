# 数据字段说明文档

## 安全补丁（Security Patches）

### Excel表头
发布时间 | 影响版本 | 解决方案 | 补丁包列表 | 操作说明

### JSON字段说明

| JSON字段 (英文) | Excel表头 (中文) | 数据类型 | 说明 |
|----------------|----------------|---------|------|
| `patch_name` | 补丁名称 | String | 安全补丁的完整名称 |
| `product_line` | 产品线 | String | 所属产品线（如U8+、NC_cloud等） |
| `risk_level` | 风险等级 | String | 风险等级（严重、高危、中危、低危） |
| `publish_time` | 发布时间 | Number/String | 补丁发布时间（时间戳或日期字符串） |
| `affected_versions` | 影响版本 | String | 受影响的产品版本列表 |
| `solution` | 解决方案 | String | 详细的修复步骤和说明 |
| `patch_list` | 补丁包列表 | Array | 补丁文件列表（JSON数组格式） |
| `operation_instructions` | 操作说明 | String | 补丁安装和操作的详细说明 |

#### patch_list 数组结构
```json
[
  {
    "patch_name": "补丁名称",
    "patch_encoding": "补丁编号",
    "file_name": "文件名",
    "file_url": "下载地址"
  }
]
```

### JSON示例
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
      "patch_name": "U8CRM存在SQL注入漏洞的安全补丁251120",
      "patch_encoding": null,
      "file_name": "U8CRM存在SQL注入漏洞的安全补丁251120.zip",
      "file_url": "https://yonyoupatch-prod-bucket.oss-cn-beijing.aliyuncs.com/..."
    }
  ],
  "operation_instructions": "U8+ CRM产品存在SQL注入漏洞..."
}
```

---

## 安全通告（Security Notices）

### Excel表头
漏洞描述 | 影响版本 | 修复方案 | 更新记录 | 获取途径 | 漏洞得分 | 漏洞来源 | 声明 | 致谢

### JSON字段说明

| JSON字段 (英文) | Excel表头 (中文) | 数据类型 | 说明 |
|----------------|----------------|---------|------|
| `notice_title` | 通告标题 | String | 安全通告的完整标题 |
| `product_line` | 产品线 | String | 所属产品线（如U9_cloud、U8_cloud等） |
| `risk_level` | 风险等级 | String | 风险等级（严重、高危、中危、低危） |
| `is_zero_day` | 是否0day | String | 是否为0day漏洞（是/否） |
| `identifier` | 标识符 | String | 通告唯一标识符 |
| `vulnerability_description` | 漏洞描述 | String | 漏洞的详细描述 |
| `affected_versions` | 影响版本 | String | 受影响的产品版本列表 |
| `fix_solution` | 修复方案 | String | 详细的修复方案和补丁信息 |
| `update_records` | 更新记录 | Array | 通告版本更新记录（JSON数组格式） |
| `acquisition_method` | 获取途径 | String | 补丁获取途径 |
| `cvss_score` | 漏洞得分 | String | CVSS漏洞评分 |
| `vulnerability_source` | 漏洞来源 | String | 漏洞发现来源 |
| `statement` | 声明 | String | 免责声明或其他声明 |
| `acknowledgement` | 致谢 | String | 致谢信息 |

#### update_records 数组结构
```json
[
  {
    "version": "版本号",
    "description": "变更内容",
    "status": "状态",
    "publish_time": "发布时间"
  }
]
```

### JSON示例
```json
{
  "notice_title": "关于U9 cloudERP报表接口存在BinaryFormatter反序列化漏洞的安全通告",
  "product_line": "U9_cloud",
  "risk_level": "高危",
  "is_zero_day": "是",
  "identifier": "e5c5a346696a472e9df4125f7e4dcf35",
  "vulnerability_description": "U9团队在获知报表接口存在BinaryFormatter反序列化漏洞...",
  "affected_versions": "U9C企业版、U9C标准版、U9V6.6企业版、U9V6.6标准版",
  "fix_solution": "1、加密逻辑加固\n补丁信息：\nCE：...",
  "update_records": [
    {
      "version": "1.0",
      "description": "初始发布;",
      "status": "1",
      "publish_time": 1765271431000
    }
  ],
  "acquisition_method": "",
  "cvss_score": "7.5",
  "vulnerability_source": null,
  "statement": "",
  "acknowledgement": ""
}
```

---

## 数据获取API

### 安全补丁API
- **列表接口**: `POST https://security.yonyou.com/web-api/web/notice/patch/page`
- **详情接口**: `GET https://security.yonyou.com/web-api/web/notice/patch/get?identifier={identifier}`

### 安全通告API
- **列表接口**: `POST https://security.yonyou.com/web-api/web/notice/page`
- **详情接口**: `GET https://security.yonyou.com/web-api/web/notice/get?id={id}`

---

## 注意事项

1. **时间戳格式**: `publish_time` 字段为Unix时间戳（毫秒），可通过以下方式转换：
   ```python
   from datetime import datetime
   timestamp = 1763626174000
   date = datetime.fromtimestamp(timestamp / 1000).strftime('%Y-%m-%d')
   ```

2. **HTML内容处理**: 所有从API获取的HTML内容已自动解析为纯文本，去除了HTML标签。

3. **JSON数组字段**: 在Excel中，`patch_list` 和 `update_records` 等数组字段以JSON字符串形式存储。

4. **空值处理**: 如果某字段无数据，JSON中为空字符串`""`或`null`，Excel中为空单元格。

5. **字符编码**: 所有文件使用UTF-8编码，支持中文字符。
