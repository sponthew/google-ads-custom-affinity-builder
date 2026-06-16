#!/bin/bash
# search_videos.sh — yt-dlp ytsearchN wrapper for CA candidate search
#
# Usage:
#   ./search_videos.sh "query string" [N=15]
#   ./search_videos.sh "swiggy delivery boy income india" 12 > q1.txt
#
# Output (one video per line, pipe-separated):
#   view_count|upload_date|title|video_id|channel|channel_url
#
# Note: title may contain '|' — parse with rsplit('|', 3) from right.
# See references/youtube-video-search-and-verify.md for the parsing pattern.

set -e

query="$1"
n="${2:-15}"

if [ -z "$query" ]; then
  echo "Usage: $0 <query> [N=15]" >&2
  exit 1
fi

yt-dlp "ytsearch${n}:${query}" \
  --skip-download --no-warnings --quiet \
  --print "%(view_count)s|%(upload_date)s|%(title)s|%(id)s|%(channel)s|%(channel_url)s" \
  2>/dev/null
