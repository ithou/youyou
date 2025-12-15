# 时间格式更新说明

## 更新内容

### 1. 发布时间格式优化
- **修改前**：使用Unix时间戳（如 `1763626174000`）
- **修改后**：使用可读日期时间格式（如 `2025-11-20 16:09:34`）

### 2. 安全通告新增发布时间列
- 在Excel和JSON中都新增了 `publish_time` / "发布时间" 字段
- 位置：通告标题之后

## 数据格式示例

### 安全补丁
```json
{
  "patch_name": "U8CRM存在SQL注入漏洞的安全补丁251120",
  "publish_time": "2025-11-20 16:09:34",
  ...
}
```

### 安全通告
```json
{
  "notice_title": "关于U9 cloudERP报表接口...",
  "publish_time": "2025-12-09",
  "update_records": [
    {
      "version": "1.0",
      "publish_time": "2025-12-09 17:10:31",
      ...
    }
  ],
  ...
}
```

## Excel表头更新

### 安全补丁（8列）
| 列序 | 表头 |
|-----|------|
| 1 | 补丁名称 |
| 2 | 产品线 |
| 3 | 风险等级 |
| 4 | **发布时间** ✅ |
| 5 | 影响版本 |
| 6 | 解决方案 |
| 7 | 补丁包列表 |
| 8 | 操作说明 |

### 安全通告（14列）
| 列序 | 表头 |
|-----|------|
| 1 | 通告标题 |
| 2 | **发布时间** ⭐新增 |
| 3 | 产品线 |
| 4 | 风险等级 |
| 5 | 是否0day |
| 6 | 漏洞描述 |
| 7 | 影响版本 |
| 8 | 修复方案 |
| 9 | 更新记录 |
| 10 | 获取途径 |
| 11 | 漏洞得分 |
| 12 | 漏洞来源 |
| 13 | 声明 |
| 14 | 致谢 |

## JSON字段更新

### 安全补丁
```javascript
{
  "patch_name": "String",          // 补丁名称
  "product_line": "String",        // 产品线
  "risk_level": "String",          // 风险等级
  "publish_time": "String",        // ✅ 发布时间（格式：YYYY-MM-DD HH:MM:SS）
  "affected_versions": "String",   // 影响版本
  "solution": "String",            // 解决方案
  "patch_list": Array,             // 补丁包列表
  "operation_instructions": "String" // 操作说明
}
```

### 安全通告
```javascript
{
  "notice_title": "String",           // 通告标题
  "publish_time": "String",           // ⭐ 发布时间（新增，格式：YYYY-MM-DD）
  "product_line": "String",           // 产品线
  "risk_level": "String",             // 风险等级
  "is_zero_day": "String",            // 是否0day
  "identifier": "String",             // 标识符
  "vulnerability_description": "String", // 漏洞描述
  "affected_versions": "String",      // 影响版本
  "fix_solution": "String",           // 修复方案
  "update_records": Array,            // 更新记录（内含publish_time字段）
  "acquisition_method": "String",     // 获取途径
  "cvss_score": "String",             // 漏洞得分
  "vulnerability_source": "String",   // 漏洞来源
  "statement": "String",              // 声明
  "acknowledgement": "String"         // 致谢
}
```

## 时间格式说明

### 不同字段的时间格式

1. **安全补丁的发布时间**：`YYYY-MM-DD HH:MM:SS`
   - 示例：`2025-11-20 16:09:34`
   - 包含具体时分秒

2. **安全通告的发布时间**：`YYYY-MM-DD`
   - 示例：`2025-12-09`
   - 仅包含日期（API只返回日期）

3. **更新记录的发布时间**：`YYYY-MM-DD HH:MM:SS`
   - 示例：`2025-12-09 17:10:31`
   - 包含具体时分秒

### 格式差异原因
- **安全补丁**：API返回毫秒时间戳，程序转换为完整日期时间
- **安全通告**：API返回日期字符串，保持原格式
- **更新记录**：API返回毫秒时间戳，程序转换为完整日期时间

## 代码更新文件

### 主程序
- `yonyou_security_scraper_v2.py` ✅
  - 添加 `timestamp_to_date()` 函数
  - 修改补丁和通告的时间处理
  - Excel导出添加发布时间列

### 样本生成器
- `generate_samples_v2.py` ✅
  - 添加 `timestamp_to_date()` 方法
  - 修改时间格式转换
  - Excel导出添加发布时间列

### 样本数据
- `data/sample_patches_v2.json` ✅ 已更新
- `data/sample_patches_v2.xlsx` ✅ 已更新
- `data/sample_notices_v2.json` ✅ 已更新
- `data/sample_notices_v2.xlsx` ✅ 已更新

## 验证结果

### 安全补丁
```
补丁名称: U8CRM存在SQL注入漏洞的安全补丁251120
发布时间: 2025-11-20 16:09:34 ✅
影响版本: V18, V16.5, V16.1, V16.0, V15.1, V13
```

### 安全通告
```
通告标题: 关于U9 cloudERP报表接口存在BinaryFormatter反序列化漏洞的安全通告
发布时间: 2025-12-09 ✅
更新记录:
  版本 1.0: 2025-12-09 17:10:31 ✅ - 初始发布;
```

## 兼容性说明

- ✅ 所有时间字段现在都是字符串格式
- ✅ 可以直接在Excel中查看和排序
- ✅ JSON格式便于程序处理
- ✅ 时间格式符合ISO标准

## 使用建议

### Python读取时间
```python
from datetime import datetime

# 读取完整日期时间
time_str = "2025-11-20 16:09:34"
dt = datetime.strptime(time_str, '%Y-%m-%d %H:%M:%S')

# 读取仅日期
date_str = "2025-12-09"
dt = datetime.strptime(date_str, '%Y-%m-%d')
```

### Excel筛选
- 发布时间列可以直接按日期排序
- 可以使用Excel的日期筛选功能
- 建议设置单元格格式为"日期"类型

## 下一步使用

运行以下命令即可爬取完整数据（时间格式已自动更新）：

```bash
# 生成样本（已验证）
python3 generate_samples_v2.py

# 爬取完整数据
python3 yonyou_security_scraper_v2.py
```

所有生成的数据都将使用新的时间格式！
