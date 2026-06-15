# Xiaohongshu Publisher Skill

Agent Skill for drafting, asset-generating, publishing, and verifying Xiaohongshu notes, especially for GitHub/project promotion and technical AI content.

It captures a repeatable workflow:

- inspect a GitHub/project source for factual claims
- create Xiaohongshu-ready titles, captions, and hashtags
- generate 3:4 image cards from a JSON spec
- publish through a logged-in browser session when the agent host has browser automation
- fall back to Xiaohongshu long-article one-click layout if local image upload is blocked
- verify the post on the profile or creator dashboard

## Install

### Codex

```bash
mkdir -p ~/.codex/skills
git clone https://github.com/niuchatang/xiaohongshu-publisher-skill.git ~/.codex/skills/xiaohongshu-publisher
```

### Cursor

Cursor can discover skills from `~/.codex/skills/`, `~/.cursor/skills/`, `.codex/skills/`, and `.cursor/skills/`.

Global install:

```bash
mkdir -p ~/.cursor/skills
git clone https://github.com/niuchatang/xiaohongshu-publisher-skill.git ~/.cursor/skills/xiaohongshu-publisher
```

Project install:

```bash
mkdir -p .cursor/skills
git clone https://github.com/niuchatang/xiaohongshu-publisher-skill.git .cursor/skills/xiaohongshu-publisher
```

## Use

In Agent chat:

```text
Use $xiaohongshu-publisher to publish a Xiaohongshu note promoting this GitHub project.
```

The skill only clicks the final publish button when the user has explicitly authorized publishing. Otherwise it prepares the post and stops at preview/settings.

## Generate Cards

Create a spec:

```json
{
  "footer": "GitHub: owner/repo",
  "slides": [
    {
      "kicker": "PROJECT",
      "title": "我做了一个高速出行客服 AI Agent",
      "body": "不是聊天壳子：能查路线、天气、路况，还能展示地图。",
      "bullets": ["LangGraph", "FastAPI", "Vue 3", "RAG"],
      "note": "仅供学习研究，商用请先确认授权。",
      "usage_note": "测试卡片",
      "accent": "#e64048"
    }
  ]
}
```

Run:

```bash
python scripts/make_xhs_cards.py --spec examples/project-post.json --out out/cards
```

## Files

- `SKILL.md` - main Agent Skill instructions
- `scripts/make_xhs_cards.py` - simple 3:4 PNG card generator
- `agents/openai.yaml` - UI metadata for hosts that read it
- `examples/project-post.json` - example card-generation spec

## Safety Notes

The workflow prohibits spam, fake engagement, credential inspection, cookie/local-storage inspection, false claims, rights-violating reposts, and unsupported commercial claims.

Browser publishing requires a logged-in Xiaohongshu account and a host with browser automation or a suitable MCP browser tool.
