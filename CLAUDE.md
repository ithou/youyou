**Documentation & Script Management Rules**

1. Before creating any new document, **search for existing related documents** and update them if possible.
2. **Store all documents in a single, unified folder** for centralized management.
3. **Organize documents by module** and maintain a **documentation index** for navigation.
4. Ensure all documentation is **concise, practical, and focused on utility**.
5. Store all **test scripts** in a unified folder as well.
6. If a script is **reusable**, add or update a **script index document**. If not, **delete the script**.

Your priority is to **reuse, maintain, and organize**—not duplicate.



1. 网址：https://security.yonyou.com/#/patchInfo?identifier=e2f75161a8894a0f816583fd5e110820

2. 整体需求：

   首页，安全通告，安全补丁（其实就是安全通告和安全补丁的内容，首页和安全通告是一样的）这三个板块。
   安全通告就是每个通告里面的所有内容：
   准备输出一个表格和一个json文件，有这些（漏洞概述，更新记录，获取途径，漏洞得分，漏洞来源，声明，致谢）如果有些板块没有内容的话那就填空数据，有些有跳转链接就全部copy下来
   安全补丁：
   这里全都是文本，没有板块的内容，准备挑关键字（比如发布时间，一、漏洞描述等里面的内容的标题设置成字段）设置一个字段，把里面的内容放到字段里面，里面有些下载的跳转链接我也是copy下来。

3. 安全补丁板块，可以完全使用API获取数据：

- 获取列表API：

```
curl --location --request POST 'https://security.yonyou.com/web-api/web/notice/patch/page' \
--header 'Accept: application/json, text/plain, */*' \
--header 'Accept-Language: zh-CN,zh;q=0.9' \
--header 'Cache-Control: no-cache' \
--header 'Connection: keep-alive' \
--header 'Content-Type: application/json;charset=UTF-8' \
--header 'DNT: 1' \
--header 'Origin: https://security.yonyou.com' \
--header 'Pragma: no-cache' \
--header 'Referer: https://security.yonyou.com/' \
--header 'Sec-Fetch-Dest: empty' \
--header 'Sec-Fetch-Mode: cors' \
--header 'Sec-Fetch-Site: same-origin' \
--header 'User-Agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36' \
--header 'sec-ch-ua: "Google Chrome";v="143", "Chromium";v="143", "Not A(Brand";v="24"' \
--header 'sec-ch-ua-mobile: ?0' \
--header 'sec-ch-ua-platform: "macOS"' \
--header 'Cookie: acw_tc=ac11000117657822211974131e71998f4e02bbe7f5cdb7bbc7b546ba336ee7' \
--data '{
    "pageNo": 1,
    "pageSize": 99999,  // 一共也就314条
    "patchName": "",
    "versionsNumber": "",
    "strTime": "",
    "endTime": "",
    "riskLevel": "",
    "productLine": ""
}'
```

- 获取每个安全补丁具体的内容：

get?identifier= 这个参数的值就来自列表API里面返回的identifier字段

```
curl 'https://security.yonyou.com/web-api/web/notice/patch/get?identifier=7b948939c201404db763c5fb0955352e' \
  -H 'Accept: application/json, text/plain, */*' \
  -H 'Accept-Language: zh-CN,zh;q=0.9' \
  -H 'Cache-Control: no-cache' \
  -H 'Connection: keep-alive' \
  -b 'acw_tc=ac11000117657822211974131e71998f4e02bbe7f5cdb7bbc7b546ba336ee7' \
  -H 'DNT: 1' \
  -H 'Pragma: no-cache' \
  -H 'Referer: https://security.yonyou.com/' \
  -H 'Sec-Fetch-Dest: empty' \
  -H 'Sec-Fetch-Mode: cors' \
  -H 'Sec-Fetch-Site: same-origin' \
  -H 'User-Agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36' \
  -H 'sec-ch-ua: "Google Chrome";v="143", "Chromium";v="143", "Not A(Brand";v="24"' \
  -H 'sec-ch-ua-mobile: ?0' \
  -H 'sec-ch-ua-platform: "macOS"'
```

4. 安全通告可能需要通过HTML解析
5. 输出成果：Python代码，以及excel和json数据文件