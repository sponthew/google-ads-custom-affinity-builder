# Adversarial Verify Pattern — 调研员 + 检查员

## 为什么要分两个 context

单 context 调研有"凑数"压力：
- 已经搜了 60 个候选，下意识想"凑齐 20 个交差"
- 看到 view count 8K 会自我说服"差不多 10K 了"
- 看到 channel 有 1 个 viral on-topic 视频，懒得验证整个频道是不是 persona-aligned

派一个**独立 context 的 sub-agent 检查员**就没有这些情绪：
- 不知道你已经做了多少工作
- 没有"凑数"的沉没成本
- 严格按规则判 pass / fail

实战收益（demo 案例 4 个 sub-theme）：
- 6 个失效/错位视频被抓出（dead link / 标题串台 / Rapido 误标 Swiggy）
- 1 个倒闭网站（dunzo.com）+ 2 个 typo 域名（mi.com/in/poco/、infinixmobile.in）
- 18 个 channel 误判（lifestyle 创作者只有 1 个 viral 但整个频道偏离 persona）

如果没有检查员，这些都会进 xlsx，进 Google Ads 后台后大量信号失效。

## 派检查员（一个 sub-theme 一个）

```python
Agent(
    description="Adversarial verify {sub-theme} candidates",
    subagent_type="general-purpose",
    run_in_background=True,  # 多个 sub-theme 并行验证
    prompt=open("scripts/checker_prompt_template.md").read().format(
        sub_theme="OTT",
        persona_lens="Gig delivery partner downtime ...",
        candidates_path="/tmp/nova_ca/subtheme3_candidates.json",
        report_path="/tmp/nova_ca/subtheme3_check_report.json",
    )
)
```

完整 prompt → `scripts/checker_prompt_template.md`

## 检查员的判断规则（写进 prompt）

### Videos

| 规则 | 通过 | 失败 |
|---|---|---|
| view_count ≥ 10000 | ≥10K | < 10K |
| URL 可达 | yt-dlp 拿得到 metadata | "Video unavailable" |
| 标题/频道与候选 JSON 一致 | 一致 | 串台（候选里写 "Swiggy 视频"，实际是 Rapido） |
| Persona 视角匹配 | 视频内容 = persona 关心 | 消费者视角混进 gig 视角的 sub-theme |
| 市场匹配 | India 内容 | 海外（Dubai / Philippines / Tagalog 等） |

### Channels（最关键，错误率最高）

**核心规则**：channel 的**整体内容**必须 persona-aligned，不是"有 1 个 viral on-topic 视频就算"。

为什么？Google Ads CA 把 channel 当 audience proxy：
- 用户**长期订阅**这个频道 = 标记为该频道的潜在受众
- 一个 lifestyle YouTuber 偶尔做了个 "I worked as Zomato rider for 24 hours" → 订阅者大多数是 lifestyle 内容消费者，**不是** gig 工人

判断方式：
1. WebFetch 频道首页 / Videos tab，看最近 5–10 个视频
2. 如果 ≥ 70% 是 persona 主题 → pass
3. 如果只 1 个 viral 主题视频 + 其它都是 lifestyle/gaming/news → fail

**频道近 60 天没更新 → fail**（除非内容是 evergreen + 很大量级）

### Websites

| 规则 | 通过 | 失败 |
|---|---|---|
| HTTP 状态 | 200 / 301 / 302 | 404 / DNS error |
| 域名拼写 | `infinixmobiles.in` | `infinixmobile.in`（typo） |
| 主题匹配 | 当前内容仍是 sub-theme 相关 | 域名被收购改用途、redirect 到 404 |
| 不重复 | 每个 URL 独立信号 | 同站点的子域 / 已合并平台（jiocinema → jiohotstar） |

注意：很多大站对 `curl -I` HEAD 请求返回 403（bot block）但**实际站点是活的**——检查员需要用 GET 请求 + browser User-Agent 重试一次：

```bash
curl -sL -o /dev/null -w "%{http_code}" --max-time 15 \
  -A "Mozilla/5.0 (Macintosh) AppleWebKit/605 Safari/605" "$url"
```

如果 GET 仍然 4xx/5xx → 真的 fail。

### Apps / Kws

- Apps：确认品牌存在 + 在目标市场 Play Store 找得到
- Kws：sanity check 不要求严格——主要看是否清楚跑题

## 检查员报告格式

```json
{
  "videos": [
    {"url": "...", "verdict": "pass|fail", "reason": "..."}
  ],
  "websites": [
    {"url": "...", "verdict": "pass|fail", "http_status": 200, "reason": "..."}
  ],
  "channels": [
    {"url": "...", "verdict": "pass|fail", "last_upload_date": "yyyymmdd", "reason": "..."}
  ],
  "kws": "general note",
  "apps": "general note",
  "summary": {
    "videos_pass": N, "videos_fail": N,
    "websites_pass": N, "websites_fail": N,
    "channels_pass": N, "channels_fail": N,
    "overall_quality": "high | medium | low",
    "recommendations": "1-2 sentences"
  }
}
```

## 修订（调研员收到报告后）

- ✗ fail 视频 / 网站 / 频道 → **直接删**，不试图救
- 如果删完导致某 column 数量过低（< 基线下限），再补一轮搜（不是回去翻原候选）
- **不需要替换数 = 失败数**——总数动态调整，质量优先

## 边界：什么时候不派检查员

- **用户给的 ground truth 数据**（比如 demo 案例 Productivity sub-theme 是已有的参考）→ 直接转录，不验证
- **极小工作量**（一个 sub-theme < 10 项）→ 检查员开销 > 收益，调研员自查即可（但需明确意识）
