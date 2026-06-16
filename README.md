# Google Ads Custom Affinity Builder

A Claude Code skill that turns **product + market + persona** into a multi-tab xlsx ready to paste into Google Ads Custom Affinity audiences.

Each Custom Affinity = one persona = N sub-themes. Each sub-theme = one xlsx tab with 5 parallel signal columns:

```
| kws | websites | video | channel | APP |
```

## Why this skill

Manually researching Custom Affinity signals for emerging-market personas is slow and noisy:

- View counts can't be filtered without leaving the browser
- A "viral on-topic video" can come from a totally off-topic channel — Google Ads reads channels as audience proxies, so a diluted channel weakens targeting
- Single-context research has a "fill the quota" pull — you'll round 8K views up to 10K and call it close enough

This skill bakes in the discipline:

- **yt-dlp `ytsearchN`** for view-count-aware search (no WebSearch guessing)
- **≥ 10K views** as a hard floor, enforced in code
- **Adversarial verify** via an independent sub-agent checker — checker can't see how much work the researcher already did, so it has no incentive to pass borderline candidates
- **Channel-overall topic check**, not single-video — fail any channel where < 70% of recent uploads are on-theme

## What's in the box

```
SKILL.md                              # Top-level workflow + decision rules
references/
  persona-and-subthemes.md            # How to define a persona, when sub-themes overlap, anti-patterns
  signal-types.md                     # Column-by-column methodology (kws / websites / video / channel / APP)
  youtube-video-search-and-verify.md  # yt-dlp pipeline: search → parse → filter → balance
  adversarial-verify-pattern.md       # Researcher + Checker pattern, judgment rules, report format
scripts/
  search_videos.sh                    # yt-dlp ytsearchN wrapper
  filter_videos.py                    # rsplit('|', 3) parser, 10K floor, dedupe, quota balance
  build_xlsx.py                       # Multi-tab 5-column xlsx generator
  checker_prompt_template.md          # Sub-agent prompt template
examples/
  NovaPhoneX3_IN_GigDeliveryPartner/  # Demo case: fictional phone targeting India gig workers
    01_OnlineShopping_QuickCommerce.json
    02_Productivity_Utility_Payments.json
    03_OTT.json
    04_Competitor.json
    NovaPhoneX3_IN_GigDeliveryPartner_CA.xlsx  # Final output
```

## Requirements

- [Claude Code](https://docs.claude.com/en/docs/claude-code/overview) (this is a Claude Code skill)
- `yt-dlp` (`brew install yt-dlp` or `pip install yt-dlp`)
- Python 3.9+ with `openpyxl` (`pip install openpyxl`)

## Install

Clone into your Claude Code skills directory:

```bash
git clone https://github.com/sponthew/google-ads-custom-affinity-builder.git \
  ~/.claude/skills/google-ads-custom-affinity-builder
```

Restart Claude Code. The skill will appear in the skill picker.

## Usage

In Claude Code:

> "Build a Custom Affinity for NovaPhone X3, India market, gig delivery partner persona. Sub-themes: (1) Online Shopping + Quick Commerce, (2) Productivity Utility + Payments, (3) OTT, (4) Competitor."

Claude will:
1. Confirm the four mandatory inputs (product, market, persona, sub-themes)
2. For each sub-theme: run parallel yt-dlp searches, filter ≥ 10K views, dedupe, balance by platform quota
3. Pad with curated websites / apps / kws using the column methodology
4. Dispatch an independent checker sub-agent per sub-theme to verify videos / channels / websites
5. Apply checker verdicts and write the multi-tab xlsx to `~/Downloads/`

See `examples/NovaPhoneX3_IN_GigDeliveryPartner/` for a complete demo of the output format.

## How it was validated

The demo case (NovaPhone X3, India gig delivery partner persona) was used to validate the workflow end-to-end across 4 sub-themes. The checker pass found:

- 6 dead/mislabeled videos (broken links, title cross-contamination, brand misattribution)
- 1 defunct site + 2 typo domains
- 18 mis-categorized channels (lifestyle creators with one viral on-theme video but otherwise off-topic)

All caught before the xlsx shipped — exactly the failures a single-context researcher would miss.

## Design notes (the non-obvious bits)

**Persona perspective matters.** Same brand list (Swiggy, Zomato, Flipkart) reads completely differently from a consumer perspective vs. a gig-worker perspective. One persona = one Custom Affinity xlsx; mixing perspectives dilutes signals.

**Sub-themes come from the user, not the model.** The skill explicitly refuses to invent sub-themes. The upstream workflow (briefing) defines them with emoji + description + 2–5 example brands per theme.

**APP column = brand name, not Android package.** `Swiggy Delivery`, not `com.swiggy.deliveryapp`. Easier to manage in the Google Ads UI; package names also change when apps re-publish.

**Channels are audience proxies, not video carousels.** A subscribed user is the targeting unit. One viral video on a lifestyle channel means lifestyle subscribers — not gig workers. Failing this check is the single biggest quality lever.

**Tab name max 31 characters** (Excel hard limit). The `build_xlsx.py` script silently shortens, but you should plan for it.

## License

MIT — see [LICENSE](LICENSE).

## Acknowledgments

Built as part of digital media planning workflow for emerging-market smartphone brands. The example case (NovaPhone X3 / India gig delivery partner) is fictional but mirrors the structure of real campaigns the methodology was developed against.
