#!/usr/bin/env python3
"""
filter_videos.py — Parse yt-dlp search outputs, filter ≥10K views, dedupe, sort, balance by quota.

Usage:
  python3 filter_videos.py <workdir> [--quota platform1=N1,platform2=N2,...]

Reads all `q*.txt` files in <workdir> (each = one yt-dlp ytsearch output).
Writes <workdir>/candidates.json with the filtered, sorted, balanced video list.

Parses with rsplit('|', 3) from right because titles often contain '|'.

Example:
  python3 filter_videos.py /tmp/nova_ca \\
    --quota swiggy=3,zomato=3,blinkit=3,zepto=2,meesho=3,flipkart=2,porter=2,shadowfax=1,amazon=1,general=3
"""
import argparse
import glob
import json
import os
import re
import sys
from pathlib import Path


def parse_line(line: str):
    """rsplit-based parser robust to '|' in titles."""
    line = line.rstrip('\n')
    if not line:
        return None
    rev = line.rsplit('|', 3)
    if len(rev) != 4:
        return None
    head, vid, ch, churl = rev
    if not (churl.startswith('http') and re.match(r'^[A-Za-z0-9_-]{11}$', vid)):
        return None
    head_parts = head.split('|', 2)
    if len(head_parts) < 3:
        return None
    vc, ud, title = head_parts
    try:
        vc = int(vc)
    except ValueError:
        return None
    return {
        'view_count': vc,
        'upload_date': ud,
        'title': title,
        'id': vid,
        'channel': ch,
        'channel_url': churl,
        'url': f'https://www.youtube.com/watch?v={vid}',
    }


def is_relevant(v, exclude_keywords):
    t = v['title'].lower()
    return not any(b in t for b in exclude_keywords)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('workdir', help='Directory with q*.txt files')
    ap.add_argument('--min-views', type=int, default=10000)
    ap.add_argument('--quota', default='', help='Comma-separated platform=N quotas, e.g. swiggy=3,zomato=2')
    ap.add_argument('--exclude', default='dubai,philippines,tagalog,usa,london,australia',
                    help='Comma-separated title keywords to exclude (case-insensitive)')
    ap.add_argument('--platforms', default='',
                    help='Comma-separated platform keywords used to bucket videos. If unset, no quota balancing — top N by date+views.')
    ap.add_argument('--top', type=int, default=25, help='Max videos to keep when no quota set')
    ap.add_argument('--out', default=None, help='Output JSON path (default: <workdir>/candidates.json)')
    args = ap.parse_args()

    workdir = Path(args.workdir)
    out = Path(args.out) if args.out else workdir / 'candidates.json'

    # Parse all q*.txt
    clean = {}
    for f in sorted(glob.glob(str(workdir / 'q*.txt'))):
        for line in open(f, encoding='utf-8'):
            v = parse_line(line)
            if v is None:
                continue
            if v['view_count'] < args.min_views:
                continue
            # Keep highest view count if dup id
            if v['id'] in clean and clean[v['id']]['view_count'] >= v['view_count']:
                continue
            clean[v['id']] = v

    exclude_kws = [k.strip().lower() for k in args.exclude.split(',') if k.strip()]
    videos = [v for v in clean.values() if is_relevant(v, exclude_kws)]

    # Apply quota if specified
    if args.quota:
        quota = {}
        for pair in args.quota.split(','):
            if '=' in pair:
                k, n = pair.split('=', 1)
                quota[k.strip().lower()] = int(n)

        def platform_of(title):
            t = title.lower()
            for p in quota:
                if p in t:
                    return p
            return None

        by_p = {}
        for v in videos:
            p = platform_of(v['title']) or '_other'
            by_p.setdefault(p, []).append(v)
        for p in by_p:
            by_p[p].sort(key=lambda r: (r['upload_date'], r['view_count']), reverse=True)

        selected = []
        seen = set()
        for p, n in quota.items():
            for v in by_p.get(p, [])[:n]:
                if v['id'] not in seen:
                    selected.append(v)
                    seen.add(v['id'])
    else:
        videos.sort(key=lambda r: (r['upload_date'], r['view_count']), reverse=True)
        selected = videos[:args.top]

    selected.sort(key=lambda r: (r['upload_date'], r['view_count']), reverse=True)

    # Channels dedupe
    channels = {}
    for v in selected:
        if v['channel_url'] not in channels:
            channels[v['channel_url']] = v['channel']

    result = {
        'videos': selected,
        'channels': [{'name': n, 'url': u} for u, n in channels.items()],
        'meta': {
            'total_candidates_above_threshold': len(videos),
            'selected': len(selected),
            'unique_channels': len(channels),
        },
    }

    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, 'w', encoding='utf-8') as fp:
        json.dump(result, fp, ensure_ascii=False, indent=2)

    print(f"Total ≥{args.min_views} views: {len(videos)}")
    print(f"Selected: {len(selected)} videos / {len(channels)} channels")
    print(f"\nTop 5 by date+views:")
    for v in selected[:5]:
        print(f"  {v['view_count']:>9} | {v['upload_date']} | {v['title'][:60]}")
    print(f"\nWrote {out}")


if __name__ == '__main__':
    main()
