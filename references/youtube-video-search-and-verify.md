# YouTube 视频搜索与验证（yt-dlp 工作流）

## 核心命令

```bash
# 搜 N 个视频，输出结构化字段
yt-dlp "ytsearch{N}:{query}" \
  --skip-download --no-warnings --quiet \
  --print "%(view_count)s|%(upload_date)s|%(title)s|%(id)s|%(channel)s|%(channel_url)s"
```

输出格式（每行一个视频）：
```
123456|20251023|Video Title Here|abc123XYZ_d|Channel Name|https://www.youtube.com/channel/UC...
```

> **不要用 WebSearch 找视频** — 慢、看不到 view count、没法过滤 ≥10K。yt-dlp 直接对接 YouTube 数据，是唯一正确选择。

## 并行搜索 helper

```bash
# scripts/search_videos.sh
#!/bin/bash
query="$1"
n="${2:-15}"
yt-dlp "ytsearch${n}:${query}" \
  --skip-download --no-warnings --quiet \
  --print "%(view_count)s|%(upload_date)s|%(title)s|%(id)s|%(channel)s|%(channel_url)s" 2>/dev/null
```

并行用法（5–10 query 同时跑）：

```bash
cd /tmp/your_workspace && (
  ./search_videos.sh "swiggy delivery boy income india" 12 > q1.txt &
  ./search_videos.sh "zomato delivery partner salary 2025" 12 > q2.txt &
  ./search_videos.sh "blinkit rider job india" 12 > q3.txt &
  ./search_videos.sh "flipkart wishmaster delivery job" 12 > q4.txt &
  ./search_videos.sh "meesho reseller income india" 12 > q5.txt &
  wait
)
```

## Query 设计（每 sub-theme 5–10 个）

按角度组合：

1. **平台/品牌 + 关键行为词**：`swiggy delivery boy income india`、`blinkit rider job india`
2. **场景 + 市场**：`food delivery boy day in life india`、`best free ott app india 2025`
3. **比较词**：`zomato vs swiggy delivery boy`、`netflix vs amazon prime video`
4. **价位段 + 品类**：`best phone under 15000 india`、`best phone under 20000 india 2026`
5. **本地语言**（选）：印度市场 query 加 `hindi` 找 Hindi 频道

## 解析坑：title 里有 `|`

yt-dlp 输出用 `|` 当字段分隔，但 **title 经常包含 `|`**（媒体常用副标题分隔符）。普通 `split('|')` 会把字段串错位。

**正确做法**：`rsplit('|', 3)` 从右往左切——最后 3 个字段（id, channel, channel_url）位置固定，title 中的 `|` 全部留在第一段。

```python
import re

for line in open('q1.txt', encoding='utf-8'):
    rev = line.rstrip('\n').rsplit('|', 3)
    if len(rev) != 4:
        continue
    head, vid, ch, churl = rev
    # head = "vc|date|title"，title 内可能含 |，但前 2 个字段固定
    head_parts = head.split('|', 2)
    if len(head_parts) < 3:
        continue
    vc, ud, title = head_parts
    # 校验 vid 是 11 字符的 YouTube ID（防 channel 串到 id 上）
    if not re.match(r'^[A-Za-z0-9_-]{11}$', vid):
        continue
    if not churl.startswith('http'):
        continue
    # ... 处理
```

## 过滤 + 排序 + Quota 平衡

```python
# 1. 过滤 view_count >= 10000
# 2. 去重 by video id
# 3. 按 (upload_date desc, view_count desc) 排序
# 4. 按平台 quota 分配（避免某一品牌占满）
quota = {'swiggy':3, 'zomato':3, 'blinkit':3, 'zepto':2, 'meesho':3, ...}
```

完整脚本：`scripts/filter_videos.py`

## 反爬 / 代理 / 限流

实战遇到过：
- **本地代理掉线**（127.0.0.1:6518 类型）→ yt-dlp 报 `Unable to connect to proxy`
  - 检查 `nc -z 127.0.0.1 6518` 是否通；等代理恢复或换 query 重试
- **并行过猛被 IP 限流**（罕见，国内代理一般稳）
  - 拆成 2 批，每批 5 个并行 + `wait` + 间隔 5s
- **首次报 `Requested format is not available`** 但单次重试就好——常见瞬时错，自动重试 1 次即可

## 视频 metadata 二次验证（refetch 单个视频）

如果 search 结果里某条数据可疑（标题串台、view count 异常），用 `--dump-json` 单条复查：

```bash
yt-dlp --skip-download --no-warnings --quiet \
  --dump-json "https://www.youtube.com/watch?v=VIDEO_ID" 2>/dev/null \
  | jq -r '"\(.view_count)|\(.upload_date)|\(.title)|\(.channel)|\(.channel_url)"'
```

`--dump-json` 比 `--print` 慢但更准（直接拿 video page 的完整 metadata，不用解析 search results）。

## 数量基线

每 sub-theme：
- 5–10 个 query 并行搜
- 每 query 12 个候选 → 共 60–120 个原始候选
- 过滤 ≥10K 后通常剩 50–100 个
- Quota 平衡后挑 18–25 个进 final 候选
