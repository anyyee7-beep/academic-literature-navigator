# manifest.json 字段说明
UTF-8 JSON；顶层 title 为研究题目，papers 为按用户指定顺序排列的文献数组。目录按中英文分组，卡片与全文依原数组顺序排列。

| 字段 | 类型 / 值 | 含义 |
|---|---|---|
| id | 字符串，唯一，例 C01/E01 | 文献稳定编号 |
| title, authors, journal, year | 非空字符串 | 经核实的书目信息，年份用字符串 |
| language | zh / en | 语种 |
| priority | core / reference / supplement | 精读等级 |
| status | fulltext / online / unavailable | 已取得全文 / 仅在线 / 暂未取得 |
| evidence | fulltext / abstract / metadata | 阅读卡片依据；没有全文不可填 fulltext |
| reading_focus, research_use | 非空字符串 | 阅读要点和本研究用途 |
| pdf_path | 相对 manifest 路径（推荐） | fulltext 必填；其他状态禁止 |
| source_url | HTTP(S) URL | online 必填，其他状态尽量提供期刊官网或 DOI 页面 |
| citation | 字符串，可选 | 卷期、页码或文章号 |
| doi | 字符串，可选 | DOI，仅核验存在时填写 |
| method, findings, limitations | 字符串，可选 | 方法/变量、主要发现、局限 |
| verification_note | 字符串，可选 | 核验日期、来源、证据范围、原文定位等 |

阅读卡片一页，必须人工复核长题名和长段落；脚本遇到超长会报错，不自动丢弃内容。可将详细精读笔记另存文档。所有书目信息真实性由检索流程核验，不是 JSON 校验的功能。仅使用有权收录和分发的全文。
