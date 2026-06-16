# Google Ads Custom Affinity Builder

> 把"**产品 + 市场 + persona**"翻译成 Google Ads 可直接录入的多 tab xlsx 的 Claude Code skill。

🌐 [English version below](#english) ｜ [Skip to install](#-安装)

---

## 这是什么

一份 Custom Affinity = 一个 persona = N 个 sub-theme，每个 sub-theme = 一个 xlsx tab，5 列并列：

```
| kws | websites | video | channel | APP |
```

每列独立竖排，不按行对齐 —— 只是 5 类相互独立的受众信号。

## 为什么写这个 skill

手工调研新兴市场 persona 的 Custom Affinity 信号又慢又脏：

- View count 不在浏览器里直接能筛
- 一个 viral 视频可能来自完全跑题的频道 —— Google Ads 把 channel 当 audience proxy，频道整体偏一点，受众就稀释一片
- 单 context 里调研有"凑数"压力 —— 看到 8K 播放下意识凑成 10K 交差

这个 skill 把"该有的纪律"焊死在流程里：

- **yt-dlp `ytsearchN`** 直接对接 YouTube 数据，view count 实时可见
- **≥ 10K 播放硬门槛**，代码里强制过滤
- **Adversarial verify** —— 派独立 sub-agent 检查员，他不知道你已经做了多少工作，没有"放它过"的沉没成本压力
- **频道整体主题校验** —— 频道近 5–10 个视频 < 70% on-theme 直接删，不看单条 viral

## 文件结构

```
SKILL.md                              # 主流程 + 决策规则
references/
  persona-and-subthemes.md            # Persona 怎么定，sub-theme 什么时候重叠，反模式
  signal-types.md                     # 5 列每列方法论（kws / websites / video / channel / APP）
  youtube-video-search-and-verify.md  # yt-dlp 流水线：搜 → 解析 → 过滤 → 平衡
  adversarial-verify-pattern.md       # 调研员 + 检查员模式，判断规则，报告格式
scripts/
  search_videos.sh                    # yt-dlp ytsearchN 包装
  filter_videos.py                    # rsplit('|', 3) 解析、10K 门槛、去重、quota 平衡
  build_xlsx.py                       # 多 tab 5 列 xlsx 生成器
  checker_prompt_template.md          # 检查员 sub-agent prompt 模板
examples/
  NovaPhoneX3_IN_GigDeliveryPartner/  # Demo 案例（虚构手机 × 印度 gig 工人 persona）
    01_OnlineShopping_QuickCommerce.json
    02_Productivity_Utility_Payments.json
    03_OTT.json
    04_Competitor.json
    NovaPhoneX3_IN_GigDeliveryPartner_CA.xlsx  # 最终输出
```

## 依赖

- [Claude Code](https://docs.claude.com/en/docs/claude-code/overview)（这是个 Claude Code skill）
- `yt-dlp`：`brew install yt-dlp` 或 `pip install yt-dlp`
- Python 3.9+ 加 `openpyxl`：`pip install openpyxl`

## 📦 安装

把 repo clone 进 Claude Code 的 skills 目录：

```bash
git clone https://github.com/sponthew/google-ads-custom-affinity-builder.git \
  ~/.claude/skills/google-ads-custom-affinity-builder
```

重启 Claude Code，skill 就出现在 picker 里了。

## 怎么用

在 Claude Code 里这样说：

> "帮我做一份 NovaPhone X3 印度市场 Gig delivery partner 的 Custom Affinity。Sub-themes：(1) Online Shopping + Quick Commerce, (2) Productivity Utility + Payments, (3) OTT, (4) Competitor。"

Claude 会：
1. 先和你 align 4 项必填（产品、市场、persona、sub-themes）
2. 对每个 sub-theme 并行跑 yt-dlp 搜 → 过滤 ≥ 10K → 去重 → 按平台 quota 平衡
3. 配齐 websites / apps / kws（用列方法论）
4. 派独立检查员 sub-agent 验证每个 sub-theme 的 videos / channels / websites
5. 按检查员判定剔除/保留，落多 tab xlsx 到 `~/Downloads/`

完整输出格式见 `examples/NovaPhoneX3_IN_GigDeliveryPartner/`。

## 实战验证

Demo 案例（NovaPhone X3，印度 gig delivery partner persona）跑了 4 个 sub-theme 的完整流程。检查员揪出：

- 6 个失效/错位视频（dead link / 标题串台 / 品牌误标）
- 1 个倒闭网站 + 2 个 typo 域名
- 18 个频道误判（lifestyle 创作者只有 1 个 viral on-theme 但其他全跑题）

这些都是单 context 调研员**抓不到**的错 —— 全在 xlsx 出门前过滤掉。

## 设计要点（不那么显然的几条）

**Persona 视角决定一切**：同一组品牌（Swiggy / Zomato / Flipkart）从消费者视角看 vs. 从 gig 工人视角看，信号完全不同。一个 persona = 一个独立 CA xlsx，**视角不能混**。

**Sub-theme 由用户给，不是 AI 拆**：skill 明确拒绝自己脑补 sub-theme。上游 brief 应该带 emoji + 简介 + 2–5 个例子品牌。

**APP 列写品牌名而不是 Android 包名**：写 `Swiggy Delivery` 而不是 `com.swiggy.deliveryapp`。Google Ads 后台粘贴更直观，包名也容易过时。

**频道 = audience proxy，不是视频集合**：广告系统假设"订阅这个频道的人"是目标受众。一个 lifestyle YouTuber 偶尔做了一条 gig 工人 vlog，订阅者大多还是 lifestyle 内容消费者。频道整体审是质量最大的杠杆。

**Tab 名 ≤ 31 字符**（Excel 硬限制）。`build_xlsx.py` 会自动截断，但你最好提前规划。

## License

MIT — 见 [LICENSE](LICENSE)。

## 致谢

为新兴市场手机品牌做数字媒介策划工作流的副产品。Demo 案例（NovaPhone X3 / 印度 gig delivery partner）是虚构的，但镜像了真实跑过的项目结构。

---

<a id="english"></a>

# English

A Claude Code skill that turns **product + market + persona** into a multi-tab xlsx ready to paste into Google Ads Custom Affinity audiences.

Each Custom Affinity = one persona = N sub-themes. Each sub-theme = one xlsx tab with 5 parallel signal columns: `kws | websites | video | channel | APP`.

## Why

Manual Custom Affinity research for emerging-market personas is slow and noisy. View counts can't be filtered without leaving the browser; a single viral on-theme video may come from a totally off-topic channel (Google Ads reads channels as audience proxies — diluted channels weaken targeting); single-context research has a "fill the quota" pull.

This skill bakes in the discipline:

- **yt-dlp `ytsearchN`** for view-count-aware video search
- **≥ 10K views** as a hard floor enforced in code
- **Adversarial verify** via an independent sub-agent checker — checker doesn't know how much work the researcher has already done, so it has no incentive to pass borderline candidates
- **Channel-overall topic check** (not single-video) — fail any channel where < 70% of recent uploads are on-theme

## Install

```bash
git clone https://github.com/sponthew/google-ads-custom-affinity-builder.git \
  ~/.claude/skills/google-ads-custom-affinity-builder
```

Restart Claude Code.

## Usage

In Claude Code:

> "Build a Custom Affinity for NovaPhone X3, India market, gig delivery partner persona. Sub-themes: (1) Online Shopping + Quick Commerce, (2) Productivity Utility + Payments, (3) OTT, (4) Competitor."

Claude will: confirm the 4 mandatory inputs → parallel yt-dlp search per sub-theme → filter ≥ 10K → dedupe → balance by quota → curate websites/apps/kws → dispatch one checker sub-agent per sub-theme → apply verdicts → write multi-tab xlsx to `~/Downloads/`.

See `examples/NovaPhoneX3_IN_GigDeliveryPartner/` for a complete demo of the output format.

## Validation

The demo case caught 6 dead/mislabeled videos, 1 defunct site, 2 typo domains, and 18 mis-categorized channels — exactly the failures a single-context researcher would miss.

## Design notes

- **Persona perspective matters** — same brand list reads completely differently from consumer vs. gig-worker perspective
- **Sub-themes come from the user, not the model** — explicit refusal to invent
- **APP column = brand name, not Android package** — `Swiggy Delivery`, not `com.swiggy.deliveryapp`
- **Channels are audience proxies** — failing the channel-overall check is the single biggest quality lever
- **Tab names ≤ 31 chars** (Excel hard limit)

## License

MIT — see [LICENSE](LICENSE).
