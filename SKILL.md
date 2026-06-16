---
name: Beck-如何写google ads中的Custom affinity
description: 为 Google Ads 受众定向产出 Custom Affinity 信号 xlsx。当用户说"做受众""custom affinity""自定义受众""为 [产品] 在 [市场] 找受众""找网站清单""找 app""找 YouTube 频道"时触发。一份 CA = 一个 persona = N 个 sub-theme（每个 sub-theme = 一个 xlsx tab，五列并列：kws / websites / video / channel / APP）。流程内置调研员 + 检查员（sub-agent adversarial verify），yt-dlp 验证视频 ≥10K 播放。覆盖印度等海外市场。
---

# 如何写 Google Ads 中的 Custom Affinity

把 "**产品 + 市场 + persona**" 翻译成 Google Ads 可直接录入的多 tab xlsx。

## 核心心智模型（关键，不要错）

```
1 个 Custom Affinity = 1 个 persona = N 个 sub-theme

每个 sub-theme = 一个 xlsx tab，5 列并列竖排：
┌────┬──────────┬───────┬─────────┬─────┐
│ kws│ websites │ video │ channel │ APP │
└────┴──────────┴───────┴─────────┴─────┘
   每列独立 vertical list — 不按行对齐，没有 Type 列
```

**这不是 Google 官方术语层面的"Custom Affinity"**——是用户在媒介投放工作流里的实操定义。一个 persona（如 "Gig delivery partner"）由多个**微行为主题**（sub-theme）组成，每个主题独立产出 5 类信号。

## ⚠️ 关键原则（先看再做）

1. **Persona 视角必须先对齐**——同一品牌（如 Swiggy）从消费者视角和 gig 工人视角看，信号完全不同。"在 Swiggy 买东西" vs "在 Swiggy 接单赚钱"是两个 CA。**永远先和用户确认 persona 是哪个视角**。
2. **Sub-theme 由用户给**——用户通常已经定好 sub-theme 列表（带 emoji / 简介 / 例子品牌）。**别自己脑补**，先问全。
3. **格式不能随便改**——5 列 + 列名固定（`kws | websites | video | channel | APP`）+ 每列独立列表（不是 Type 列结构）。Tab 名 ≤ 31 字符（Excel 限制）。
4. **APP 列写品牌名而不是 Android 包名**（实操经验：包名后台难管理，品牌名更直观）。
5. **APP 列要少**（5–10 个就够，多了广告后台难操作；某些 sub-theme 比如 Competitor 完全无 APP 列）。
6. **视频必须 ≥ 10K 播放**（用 yt-dlp 实测，不靠脑补），越新 + 越多播放越好。
7. **检查员模式不是可选**——单 context 调研有"凑数"压力，必须派独立 sub-agent 验证。

## 工作流（照做）

```
1. 对齐 brief                      ← AskUserQuestion，必须 4 项
   ↓
2. 用户给所有 sub-theme            ← 不要自己拍脑袋拆
   ↓
3. 对每个 sub-theme（并行/串行）：
   a. yt-dlp ytsearchN 多角度搜视频（5–10 个 query 并行）
   b. 解析 + 过滤 ≥10K + 排序 + 平台/品牌 quota 平衡
   c. 配 websites / apps / kws（产品市场知识 + 用户给的品牌例子）
   d. 派检查员 sub-agent 独立验证 → JSON 报告
   e. 按报告剔除/替换
   ↓
4. 落 4-tab xlsx                   ← scripts/build_xlsx.py
   ↓
5. 验证（抽检视频 + URL）+ 回报
```

## 第 1 步：对齐 brief

**必问 4 项**（缺哪项问哪项）：

```
1. 产品           什么品牌、什么品类、价位、卖点
2. 市场           哪个国家（用 ISO 2 字母代码：IN/US/CA/GB...）
3. Persona        持有者视角的 1 句话描述（年龄/身份/城市/收入/关键场景）
4. Sub-themes     用户已经定的所有 sub-theme（带简介+例子品牌）
```

> Persona 拆解参考 → `references/persona-and-subthemes.md`

## 第 2 步：每个 sub-theme 调研

### 2a. 用 yt-dlp 直接搜 YouTube（不要用 WebSearch）

```bash
# 单 query 搜 N 个视频，输出 view_count|date|title|id|channel|channel_url
yt-dlp "ytsearchN:你的搜索词" --skip-download --no-warnings --quiet \
  --print "%(view_count)s|%(upload_date)s|%(title)s|%(id)s|%(channel)s|%(channel_url)s"
```

5–10 个 query 并行（每 query 找 12 个候选）。query 角度：
- 平台/品牌 + 关键行为词（"swiggy delivery boy income"）
- 主题 + 市场（"best free ott app india"）
- 比较词（"zomato vs swiggy"）

> 完整流程 + 反爬注意 → `references/youtube-video-search-and-verify.md`
> 现成 helper → `scripts/search_videos.sh`

### 2b. 解析 + 过滤 + 排序 + quota 平衡

```bash
# 用 scripts/filter_videos.py：
#   - rsplit '|' 解析（titles 含 | 时正常的 split 会错位）
#   - 过滤 view_count >= 10000
#   - 去重 by video id
#   - 按 (upload_date desc, view_count desc) 排序
#   - 按 platform/brand 分配 quota（每平台 2-3 个）
python3 scripts/filter_videos.py /tmp/your_workspace
```

### 2c. 配齐 websites / apps / kws

- **websites** 15–25：本地核心 + 全球 + 评测/比价 + 内容垂直站。**每个 URL 自己点开能打开**。
- **apps** 5–10（Competitor sub-theme 设为 0）：写品牌名（"Swiggy Delivery"），不写 `com.x.y` 包名。
- **kws** 8–15：与主题相关的 Google 关键词，**不要求精准**。

### 2d. 派检查员 sub-agent

```python
# 用 Agent tool, subagent_type="general-purpose", run_in_background=True
# 给检查员：候选 JSON 路径 + persona + sub-theme + 验证规则
# 检查员独立用 yt-dlp/curl/WebFetch 验证，输出 JSON 报告
```

> 完整 prompt 模板 → `scripts/checker_prompt_template.md`
> 检查员怎么思考 → `references/adversarial-verify-pattern.md`

### 2e. 修订

按检查员报告：
- ✗ fail 视频 → 删（dead link, view < 10K, 标注错误, 海外市场）
- ✗ fail 频道 → 删（频道整体不是 persona 主题，**就算有一个 viral on-topic 视频也不行**——Google Ads 把 channel 当 audience proxy）
- ✗ fail 网站 → 删/换（404 / DNS error / 域名已变更）

## 第 3 步：落 xlsx

```bash
python3 scripts/build_xlsx.py ~/Downloads/{Product}_{Market}_{Persona}_CA.xlsx \
  /path/to/subtheme1_final.json:Tab1Name \
  /path/to/subtheme2_final.json:Tab2Name \
  ...
```

- Tab 名 ≤ 31 字符（Excel 限制）
- 5 列固定列名：`kws | websites | video | channel | APP`
- 列宽自动 + header 蓝底白字 + 数据行无格式化（最大兼容性）

## 第 4 步：验证

写完 xlsx 后必做 3 项抽检：

```bash
# 1. 4 个 tab 各列非空行数对得上 final JSON
python3 -c "import openpyxl; wb=openpyxl.load_workbook('OUTPUT.xlsx'); \
  [print(s, [sum(1 for r in range(2,ws.max_row+1) if ws.cell(r,c).value) for c in range(1,6)]) \
   for s in wb.sheetnames for ws in [wb[s]]]"

# 2. yt-dlp 抽 3 个视频确认 ≥ 10K 播放
yt-dlp --skip-download --print "%(view_count)s %(title).40s" URL1 URL2 URL3

# 3. curl GET 抽 3 个 URL 确认 200/202
curl -sL -o /dev/null -w "%{http_code}\n" -A "Mozilla/5.0" URL1 URL2 URL3
```

## 数量基线（动态调整）

| 列 | 目标 | 说明 |
|---|---|---|
| kws | 8–15 | 不精准，相关即可 |
| websites | 15–25 | 主页 / 频道页 / 类目页 |
| video | 15–25 | **必须 ≥ 10K**，按 view+date 排序 |
| channel | 8–18 | 频道**整体**主题对得上 |
| APP | 5–10 | 品牌名（Competitor sub-theme 为 0） |

> 用户说"动态调整"——按 sub-theme 实际情况伸缩。比如 Productivity 主题信号特别多，可以给到 30+；Competitor 主题信号少且明确，10-15 就够。

## 红旗（看到立刻停下重做）

- "我自己拍脑袋拆 sub-theme 了" → 必须先问用户已有哪些 sub-theme
- "channel 有一个 viral on-topic 视频就保留它" → 检查员必删，channel = audience proxy
- "用 WebSearch 找视频" → 慢且看不到 view count，必须 yt-dlp ytsearchN
- "Apps 写 `com.x.y` 包名" → 不行，写品牌名
- "tab 名超过 31 字符" → Excel 截断，改短
- "视频 8K 播放凑个数" → 直接删，10K 是硬门槛
- "调研员自己审自己候选" → 必须派 sub-agent 检查员
- "Persona 是'年轻人'" → 不够具体，回去问用户
- "市场 IN 但 channel 全是英文/美国 tech YouTuber" → 重选

## 引用文件

- `references/persona-and-subthemes.md` — Persona 怎么定 + sub-theme 怎么用
- `references/youtube-video-search-and-verify.md` — yt-dlp 搜+过滤+反爬+解析坑
- `references/adversarial-verify-pattern.md` — 检查员模式 + 检查员的判断标准
- `references/signal-types.md` — 5 列每列方法论（kws / websites / video / channel / APP）
- `scripts/search_videos.sh` — yt-dlp ytsearch wrapper
- `scripts/filter_videos.py` — 解析 + 过滤 + quota
- `scripts/build_xlsx.py` — 多 tab 5 列 xlsx 生成器
- `scripts/checker_prompt_template.md` — 检查员 sub-agent prompt 模板
- `examples/NovaPhoneX3_IN_GigDeliveryPartner/` — 完整 demo 样本（4 个 sub-theme JSON + 最终 xlsx）

## 这个 skill 是怎么验证的

用 NovaPhone X3 印度 Gig Delivery Partner（demo 案例）跑完整流程：4 个 sub-theme，调研员 + 3 个独立检查员（productivity 是已有的 ground truth 不需查）。检查员发现：
- 6 个失效/错位视频（dead link / 标题串台 / Rapido 误标 Swiggy）
- 1 个倒闭网站（dunzo.com）+ 2 个 typo 域名
- 18 个 channel 误判（lifestyle 创作者只有 1 个 viral 但整个频道偏离 persona）

最终 xlsx 4 tab、视频 ≥10K 全验证通过，写进 `examples/NovaPhoneX3_IN_GigDeliveryPartner/`。
