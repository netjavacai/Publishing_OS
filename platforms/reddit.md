# Reddit — 平台适配器

> Publishing_OS v0.1 · Reddit 平台发布规范

---

## 平台信息

| 属性 | 值 |
|------|-----|
| 平台名称 | Reddit |
| 平台类型 | 长文 / 国际社区 |
| 输出格式 | Markdown (`.md`) |
| 是否支持长文 | ✅ |
| 是否支持图片 | ❌（需外部图床链接） |

## 标题规范

| 参数 | 值 |
|------|-----|
| 最大长度 | 300 字符 |
| 建议长度 | 100 字符 |
| 格式要求 | 英文为主，准确描述内容 |

### 标题策略

- **直述型**："BYD's God's Eye system — real-world testing shows it outperforms China's new L2 standard"
- **问题型**："How does BYD's God's Eye ADAS compare to Tesla's Autopilot in real-world tests?"
- **注意**：标题即帖子，不可修改，需慎重

## 正文规范

| 参数 | 值 |
|------|-----|
| 最大长度 | 40,000 字符 |
| 建议长度 | 2,000 字符 |
| 最大图片数 | 0（需外链） |
| 最大标签数 | 0（Reddit 无标签系统） |

### 正文结构建议

1. **开头**：直接进入主题
2. **主体**：数据 + 观点
3. **TL;DR**：文末 2-3 句总结
4. **讨论**：开放式问题

### Reddit 特色

- 英文为主，中文内容受众有限
- 建议发到相关 subreddit（如 r/electricvehicles, r/China, r/cars）
- 使用标准 Markdown 排版
- 图片需先上传到 Imgur 等图床，插入链接

## Subreddit 建议

| Subreddit | 受众 | 适合内容 |
|-----------|------|----------|
| r/electricvehicles | EV 爱好者 | 新能源汽车技术 |
| r/cars | 汽车爱好者 | 车型测评 |
| r/China | 中国相关 | 中文/中国车企动态 |
| r/SelfDrivingCars | 自动驾驶 | 智驾技术讨论 |
| r/BYD | 比亚迪 | BYD 专属讨论 |

## 图片处理

- ❌ 不支持直接上传图片
- ✅ 提示使用 Imgur 等图床
- 📝 格式：`![图注](https://i.imgur.com/xxxxx.jpg)`

## 互动引导

```
---
**TL;DR:** BYD's God's Eye ADAS system outperforms the latest Chinese L2 autonomous driving standard in multiple real-world test scenarios, including highway NOA and urban road performance.

What do you think? Is BYD's ADAS tech ready to compete globally? Drop your thoughts below.
```

## 输出文件

`runtime/run_xxx/platform_drafts/reddit.md`
