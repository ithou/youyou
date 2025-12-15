# 获取途径字段修复说明

## 问题描述

之前的实现错误地将"获取途径"字段在没有pathUrl时默认填充云巡检工具表格（`/web-api/web/notice/yunxunjian/list`），导致所有没有直接下载链接的安全通告都显示相同的云巡检工具内容。

实际上，当没有pathUrl时，网页前端显示的是"请查看漏洞概述"，表示补丁信息在漏洞描述或修复方案中说明。

## 修复内容

### 1. 数据处理逻辑

`format_acquisition_method` 函数现在处理三种情况：

1. **pathUrl是URL**：格式化为补丁页面链接 + 下载链接
2. **pathUrl是文本**：直接返回文本内容
3. **pathUrl为空/null**：返回"请查看漏洞概述"（与网页前端行为一致）

### 2. 代码实现

```python
def format_acquisition_method(self, path_url, identifier):
    """
    格式化获取途径
    - 如果pathUrl是URL，格式化为: 补丁页面 + 下载链接
    - 如果pathUrl是文本，直接返回文本
    - 如果没有pathUrl，返回"请查看漏洞概述"（与网页前端行为一致）
    """
    if not path_url:
        # 前端默认显示"请查看漏洞概述"，表示补丁信息在漏洞描述/修复方案中
        return '请查看漏洞概述'

    # 检查是否是URL（以http://或https://开头）
    if path_url.startswith('http://') or path_url.startswith('https://'):
        # 是下载链接，格式化输出
        patch_page_url = f"https://security.yonyou.com/#/patchInfo?identifier={identifier}"
        return f"补丁页面: {patch_page_url}\n下载链接: {path_url}"

    # 不是URL，直接返回文本内容
    return path_url
```

### 3. 数据示例

**有下载链接的通告**：
```json
{
  "notice_title": "关于U8+ CRM产品存在SQL注入漏洞的公告",
  "acquisition_method": "补丁页面: https://security.yonyou.com/#/patchInfo?identifier=f7d0d5f748b343e68bbcac4600a7c36a\n下载链接: https://yonyoupatch-prod-bucket.oss-cn-beijing.aliyuncs.com/U8CRM存在SQL注入漏洞的安全补丁251120(20251120T142407).zip"
}
```

**无下载链接的通告**：
```json
{
  "notice_title": "关于U8cloud所有版本NCXXXServlet接口存在外部实体注入漏洞的安全公告",
  "acquisition_method": "请查看漏洞概述"
}
```

## 验证结果

在10条样本通告中：
- ✅ 3条有获取途径（补丁下载链接）
- ✅ 7条显示"请查看漏洞概述"

这与网页前端显示的内容一致。

## 更新的文件

1. `yonyou_security_scraper_v2.py` - 主爬虫
2. `generate_samples_v2.py` - 样本生成器
3. `data/sample_notices_v2.json` - 已重新生成
4. `data/sample_notices_v2.xlsx` - 已重新生成

## 技术细节

### API字段映射
```
GET /web-api/web/notice/get?id={id}

Response:
{
  "data": {
    "pathUrl": "https://..." | null,  // 获取途径下载链接
    ...
  }
}
```

### 注意事项
- `pathUrl` 可能为空字符串或null，此时显示"请查看漏洞概述"
- 有些通告在"修复方案"中说明补丁获取方式，而不提供直接下载链接
- 只有部分通告会在 `pathUrl` 中提供直接的补丁下载链接
