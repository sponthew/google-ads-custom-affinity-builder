# 5 列信号方法论（每列怎么写）

每个 sub-theme 5 列并列竖排：`kws | websites | video | channel | APP`。
**列与列之间不按行对齐**——独立竖向 list，长度可以不一样。

---

## 1. kws（关键词）— 8–15

**写什么**：与 sub-theme 主题相关的 Google 搜索关键词。

**质量门槛**：**不需要精准**。比 Custom Intent 关键词宽松得多——不是要捕捉"准备买"，而是建立主题概念覆盖。

**4 个角度**（按 sub-theme 调用）：
- **平台/品牌词** + 行为：`swiggy delivery partner sign up`、`netflix mobile plan india`
- **场景**：`delivery boy income per day india`、`best free ott apps india`
- **比较/选择**：`zomato vs swiggy delivery boy`、`best phone under 15000 india`
- **本地长尾**：`gig worker app india`、`hindi web series review`

**避免**：自家品牌词（信号失效）、过宽单词（"job"、"phone"）。

---

## 2. websites — 15–25

**写什么**：persona 在做这个 sub-theme 行为时**会访问的网站**。

**4 大类**（每个 sub-theme 都要覆盖）：
1. **本地核心平台**：印度 → naukri/flipkart/jiohotstar 等本地龙头
2. **全球平台**：linkedin/amazon/netflix（按市场加 .in/.co.in/.com）
3. **垂直内容/评测站**：smartprix/91mobiles/gadgets360（competitor 必有）
4. **配套场景站**：spotify/gaana（耳机用户）、jiosaavn

**质量门槛**：
- ✅ 写到**频道页/类目页**：`linkedin.com/jobs`、`flipkart.com/wireless-earbuds` 而不是 `linkedin.com`
- ✅ **每个 URL 自己点开能打开**（HTTP 200 + 内容仍在 sub-theme 范围）
- ✅ 本地：全球 ≈ 6:4
- ❌ 主域名（信号过宽）
- ❌ 已合并/倒闭的平台（jiocinema 已并入 jiohotstar、dunzo.com 已倒闭）

**坑**：很多大站对 `curl -I` 返回 403 但实际是活的——需要 GET + browser UA 验证。

---

## 3. video（YouTube 视频 URL）— 15–25

**写什么**：与 sub-theme 主题相关的 YouTube 视频。

**硬规则**：
- **必须 ≥ 10K 播放**（用 yt-dlp 实测，不是凭感觉）
- 越新越好 + 越多播放越好（按 `(upload_date desc, view_count desc)` 排序）
- 禁止海外视频（标题含 "Dubai" / "Philippines" / "Tagalog"）

**Quota 平衡**：每个核心品牌/角度 2–3 个视频（避免某一品牌占满）。

**Shorts 也算视频**（用户参考里 Productivity 有 6 个 shorts）：用 `https://www.youtube.com/shorts/{id}` 格式。

**完整搜索 + 过滤流程** → `references/youtube-video-search-and-verify.md`

---

## 4. channel（YouTube 频道 URL）— 8–18

**写什么**：YouTube 频道首页 URL。

**两种 URL 格式**（任一都行，Google Ads 都识别）：
- `https://www.youtube.com/@HandleName`（推荐，最稳定）
- `https://www.youtube.com/channel/UCxxxxxxxxx`（永久 ID，难记但稳定）

**核心规则（最容易错的列）**：
- Channel 整体内容**必须 ≥ 70% persona-aligned**
- **一个频道有 1 个 viral on-topic 视频但其他全是 lifestyle/gaming/news → 不要**
- 近 60 天有更新（除非全 evergreen 内容）

**为什么这么严**：Google Ads CA 把 channel 当 audience proxy——把"订阅这个频道的人"标记为目标受众。频道整体偏，受众就偏。

实战教训（demo 案例）：
- ❌ JokerKiHaveli — 1 个 24h Blinkit 骑手 viral，主业是健身/biceps 内容
- ❌ Counting Unique — 1 个 instant grocery delivery 视频，主业是 amazon return 测评
- ❌ News Tak — 1 个 Wishmaster 短片，本质是综合 Hindi 新闻
- ✅ Sumit Rider Vlogs — 每天上 gig 骑手 income 内容
- ✅ BADKA CHETAN — 每天 Zomato/Porter/Rapido 骑手收入
- ✅ Indian Rider Azaad — 纯 Swiggy/Blinkit 骑手 vlog

**频道挖掘起点**：从已选视频去重抽频道，再 WebFetch 各频道首页验证整体主题。

---

## 5. APP — 5–10（Competitor sub-theme = 0）

**写什么**：品牌名（**不是 Android package name**）。

| ✅ 对 | ❌ 错（不要用） |
|---|---|
| `Swiggy Delivery` | `com.swiggy.deliveryapp` |
| `JioHotstar` | `com.disney.jiohotstar.app` |
| `PhonePe` | `com.phonepe.app` |
| `Google Pay` | `com.google.android.apps.nbu.paisa.user` |

为什么？广告后台粘贴品牌名比包名直观；包名也容易过时（一些 app 改包名）。

**数量少**：5–10 就够（user 反馈"加 app 在广告后台比较难操作"）。

**Competitor sub-theme 不写 APP 列**：竞品手机品牌不是 app（例外：要写 app 用 mi store / poco store 这种官方 app store 也行，但通常省略）。

---

## 列与列的关系

行不对齐：`row 2 的 video` 和 `row 2 的 website` 没有任何关系。每列是**独立信号**。

xlsx 实际样子：

```
| kws                  | websites              | video                        | channel                     | APP            |
|----------------------|-----------------------|------------------------------|------------------------------|----------------|
| swiggy partner...    | swiggy.com            | youtube.com/watch?v=Y4M1...  | youtube.com/channel/UC6L...  | Swiggy Delivery|
| zomato rider...      | partner.swiggy.com    | youtube.com/watch?v=8K3p...  | youtube.com/channel/UC4o...  | Zomato Partner |
| blinkit boy...       | zomato.com            | youtube.com/watch?v=517O...  | ...                          | Blinkit        |
| ...                  | ...                   | ...                          |                              | ...            |
| (kws 用完，留空)      | (websites 还有)        | ...                          |                              | (APP 用完)     |
| (空)                 | flipkart.com          | youtube.com/watch?v=mJ9J...  |                              |                |
```

**关键**：长度短的列后面是空白单元格，不要插行分隔符 / category 标签。
