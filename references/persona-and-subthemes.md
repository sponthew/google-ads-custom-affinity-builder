# Persona 与 Sub-themes

## Persona 是先决条件

**没有具体 persona 就没有 CA**——同一组品牌（Swiggy/Zomato/Flipkart...）从不同 persona 视角看，信号完全不同：

| 同一组品牌 | 消费者视角 CA | Gig 工人视角 CA |
|---|---|---|
| Swiggy / Zomato | 在 swiggy.com 搜餐厅、点外卖 | 在 partner.swiggy.com 注册骑手、领订单赚钱 |
| Meesho | 浏览爆款商品、买便宜衣服 | 注册 supplier、reselling 赚佣金 |
| Flipkart | 大促囤货、开箱评测 | Wishmaster 配送员，按单结算 |

**一个 persona = 一个独立的 CA xlsx**。多 persona 一起跑会信号互相稀释。

## Persona 描述格式

xlsx 文件名 + 给客户对齐用的 1 行描述：

```
{Product}_{Market}_{PersonaSlug}_CA.xlsx
```

- Product / PersonaSlug：PascalCase 英文（避免空格、避免中文，跨平台稳）
- Market：ISO 2 字母代码（IN / US / CA / GB / AE）

例：`NovaPhoneX3_IN_GigDeliveryPartner_CA.xlsx`、`NovaPhoneT3_IN_FirstTimeJobbers_CA.xlsx`

Persona 一句话描述（写在 xlsx 用户聊天里对齐用）：

```
{年龄段}, {身份/职业}, {城市层级}, {收入}, {关键场景/卖点关联}
```

例："Gig delivery partner — Swiggy/Zomato/Zepto/Blinkit/Amazon Flex/Flipkart Wishmaster + Uber/Ola 司机 + Meesho 代售；用智能机长时间在外，重 GPS / UPI / 续航"

## Sub-themes 由用户给

**永远不要自己脑补 sub-theme 列表**。用户在工作流上游已经定好（通常带 emoji + 中英对照名 + 简介 + 例子品牌），照着做就好。

如果用户没给完，问：

> "把所有 sub-theme 列出来吧，每个带：① 主题名 ② 简介（这个 sub-theme 想捕捉什么微行为）③ 2–5 个例子品牌"

### Sub-theme 典型结构（参考 NovaPhone X3 Gig Delivery Partner demo）

| # | Sub-theme | 简介 | 例子品牌 |
|---|---|---|---|
| 1 | Online Shopping + Quick Commerce | 在电商/即时零售平台**接单赚钱**（不是购物） | Flipkart Wishmaster, Amazon Flex, Swiggy 骑手, Zomato 骑手, Meesho 代售, Zepto 骑手, Blinkit 骑手 |
| 2 | Productivity: Utility + Payments | 日常用车/支付/优惠工具 | Uber, Ola, Rapido, Indrive, GPay, PhonePe, Paytm, RedBus, MakeMyTrip |
| 3 | OTT | 闲时看的视频流媒体 | Jiohotstar, Netflix, Zee5, Sonyliv, MX Player |
| 4 | Competitor | 同价位竞品手机 | Redmi Note, Poco, Moto G, Samsung M, Vivo T, iQOO Z, Infinix GT, Tecno Pova |

### Sub-theme 之间不应该重叠

- ✅ 同一个品牌可以出现在不同 sub-theme（如 Swiggy 出现在 Online Shopping 当 partner，OTT 不出现）
- ❌ 信号不应在多个 sub-theme 重复——会稀释 Google Ads CA 信号强度
- ❌ Sub-theme 太碎太重叠（"Resume Writing" + "Interview Prep" + "Salary Negotiation" 各 1 个）→ 合并成 "Career Advice"

## 6 维 Persona 拆解模板（用户没给清晰 persona 时引导）

```yaml
1. 人口（demographics）:
   - 年龄段（5 年区间，例 22–27）
   - 性别倾向（M/F/Mixed）
   - 城市层级（Tier 1/2/3 + 国家）
   - 收入/消费层（low/mid/high）

2. 职业身份（identity）:
   - 在做什么（学生/求职者/全职/创业/gig 工人）
   - 自我标签（fresher / young pro / new mom / gig partner）

3. 日常场景（daily behavior）:
   - 一天高频做什么 3 件事
   - 使用产品的具体场景（包括"为什么需要这个产品"）

4. 核心关切（concern）:
   - 此刻最焦虑的 2 件事
   - 想达成的 2 件事

5. 内容消费（content）:
   - 看什么 YouTube 频道
   - 用什么 app
   - 关注谁

6. 购物行为（commerce）:
   - 在哪买（电商平台）
   - 买之前查什么（评测/比价/朋友推荐）
   - 价格敏感度
```

## 好 persona 自检（调研前）

- [ ] 念出来下一秒能想到他用什么 app、看什么 YT、搜什么词
- [ ] 不是"年轻人""学生""上班族"等泛词
- [ ] 包含具体场景或痛点
- [ ] Sub-theme 列表已经齐了（不是边做边补）
