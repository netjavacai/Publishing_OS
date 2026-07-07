# Publishing_OS

> 文章一稿多发 + 人工确认 —— 本地半自动内容发布系统

## 定位

Publishing_OS 是一个**本地内容分发助手**，不替代人工发布决策。它的核心职责是：

1. 接收一篇文章（docx / md / txt），提取结构化内容
2. 按各平台规范，自动生成适配版文案
3. 生成**人工确认清单**，逐平台审核后由人手动发布

**Publishing_OS 不是自动发稿机**——它是一份"多平台草稿 + 检查清单"，把机械劳动自动化，把决策权留在人手里。

## v0.1 能力边界

| 能力 | 状态 |
|------|------|
| 读取 docx / md / txt 输入 | ✅ |
| 提取标题、正文、图片占位、图注 | ✅ |
| 按平台规范生成适配文案 | ✅ |
| 生成 Excel 人工确认清单 | ✅ |
| 生成发布 URL 记录表 | ✅ |
| 自动登录任何平台 | ❌ |
| 自动点击发布按钮 | ❌ |
| 绕过验证码 / 风控 | ❌ |
| 保存账号密码 | ❌ |
| 访问互联网 | ❌ |

## 输入

| 格式 | 说明 |
|------|------|
| `.docx` | Microsoft Word 文档（推荐） |
| `.md` | Markdown 文档 |
| `.txt` | 纯文本文档 |

输入文件放入 `input/` 目录。

## 输出

每次运行在 `runtime/run_YYYYMMDD_HHMMSS/` 下生成：

```
runtime/run_YYYYMMDD_HHMMSS/
├── extracted_article.md        # 提取的结构化文章
├── platform_drafts/            # 各平台适配文案
│   ├── zhihu.md
│   ├── toutiao.md
│   ├── weibo.txt
│   ├── bilibili_opus.txt
│   ├── autohome.md
│   ├── hupu.md
│   ├── reddit.md
│   └── chooseauto.md
├── publish_checklist.xlsx      # 人工确认清单
├── publish_urls.xlsx           # 发布链接记录（空白模板）
└── run_report.md               # 本次运行摘要
```

## 安全声明

- **不连接互联网**：所有处理在本地完成
- **不保存密码**：系统不请求、不存储任何平台的账号密码
- **不绕过风控**：不模拟登录、不识别验证码、不绕过任何安全机制
- **不自动发布**：最终发布按钮由人手动点击
- **所有输出本地文件**：不入库、不上传、不发送到任何服务器

## 支持平台

| # | 平台 | 适配器 | 长文友好 |
|---|------|--------|----------|
| 1 | 知乎 | `platforms/zhihu.md` | ✅ |
| 2 | 今日头条 | `platforms/toutiao.md` | ✅ |
| 3 | 微博 | `platforms/weibo.md` | ❌ |
| 4 | B站动态 | `platforms/bilibili_opus.md` | ❌ |
| 5 | 汽车之家 | `platforms/autohome.md` | ✅ |
| 6 | 虎扑 | `platforms/hupu.md` | ✅ |
| 7 | Reddit | `platforms/reddit.md` | ✅ |
| 8 | 选车网 | `platforms/chooseauto.md` | ✅ |

## 运行方式

```bash
cd /Users/HMH028/Documents/个人AI中台/Publishing_OS

# 1. 放入文章到 input/

# 2. 提取文章
python3 scripts/extract_docx.py input/你的文章.docx

# 3. 生成各平台文案
python3 scripts/generate_platform_drafts.py --run-dir runtime/run_YYYYMMDD_HHMMSS

# 4. 生成发布清单
python3 scripts/build_publish_checklist.py --run-dir runtime/run_YYYYMMDD_HHMMSS

# 或一键运行全部
python3 scripts/pipeline.py input/你的文章.docx
```

## 工程规范

参考 Mail_OS 的架构模式：
- **管道架构**：提取 → 适配 → 清单，顺序处理
- **配置驱动**：`config/platforms.yaml` 定义所有平台参数
- **输出隔离**：每次运行独立 `runtime/run_xxx` 目录，不覆盖历史
- **硬边界**：禁止网络访问、禁止平台登录、禁止自动发布

## 版本

- **当前版本**：v0.1 — 半自动发布工作流
- **项目位置**：`/Users/HMH028/Documents/个人AI中台/Publishing_OS`
- **Python 基线**：3.12
