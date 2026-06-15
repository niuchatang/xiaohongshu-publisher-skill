---
name: xiaohongshu-publisher
description: Publish and operate Xiaohongshu notes through the logged-in Chrome browser for GitHub/project promotion, AI/technical content, account content planning, note drafting, image-card generation, long-article fallback publishing, post verification, and repeatable Xiaohongshu creator workflows. Use when the user asks Codex to post to Xiaohongshu, operate a Xiaohongshu account, promote a GitHub repository/project on Xiaohongshu, create Xiaohongshu notes from technical content, or repeat the previously used Xiaohongshu publishing process.
---

# Xiaohongshu Publisher

## Operating Rules

Use the logged-in browser session for Xiaohongshu publishing. In Codex, load and follow `chrome:control-chrome` before browser actions that depend on the user's existing login. In Cursor or another Agent Skills host, use the host's available browser automation or MCP browser tool; if no browser tool is available, prepare the post assets/copy and leave publishing as a manual handoff.

Only click the final publish button when the user has explicitly authorized publishing for this account/project in the current request or standing instruction. Otherwise prepare the post, stop at preview/settings, and ask for approval.

Never do spam, fake engagement, mass unsolicited DMs, credential inspection, cookie/local-storage inspection, hidden tracking, fake personal experience, false commercial claims, medical/financial/legal guarantees, or rights-violating reposts. Keep GitHub/project promotion factual and preserve license or usage restrictions.

## Workflow

1. **Gather source facts**
   - For a GitHub project, inspect the README, license/usage statement, screenshots, tech stack, install path, and latest visible repository facts.
   - Convert facts into a simple positioning line: project, audience, core value, proof.
   - If a repo says learning-only or noncommercial, include that clearly in the post.

2. **Choose post format**
   - Prefer image note when local upload works and visuals matter.
   - Use long article when the content is explanatory, or when image upload fails.
   - Keep title within Xiaohongshu's title limit; aim for 18-40 Chinese characters.
   - Keep caption under 1000 characters and avoid dense hashtag stuffing.

3. **Create assets when useful**
   - For image notes, generate 3-6 vertical cards at 3:4 ratio.
   - Use the bundled card helper when a quick project-card set is enough:

```bash
python ~/.codex/skills/xiaohongshu-publisher/scripts/make_xhs_cards.py \
  --spec work/xhs_post_spec.json \
  --out work/xhs_cards
```

   - Put the strongest hook on card 1, not just a logo or vague title.
   - Add the project URL and any usage restriction on the final card.

4. **Publish in Xiaohongshu Creator**
   - Open `https://creator.xiaohongshu.com/publish/publish?source=official`.
   - If needed, switch tabs:
     - `上传图文` for image notes.
     - `写长文` then `新的创作` for text-to-card long articles.
   - Fill title and body/caption from the prepared copy.
   - Mark `原创声明` only if the note text and generated cards are original and rights-safe.
   - Verify `公开可见` and that `定时发布` is not checked unless the user asked to schedule.

5. **Image upload path**
   - Click the visible `上传图片` button or the supported file input.
   - Use the Chrome file chooser flow with absolute file paths.
   - If upload fails with `Not allowed` or file access is blocked, do not use OS scripts to bypass Chrome. Either:
     - fall back to `写长文` + `一键排版`, if the user authorized autonomous publishing, or
     - tell the user exactly: `To enable file upload, go to chrome://extensions in Chrome, click Details under the Codex extension, and enable "Allow access to file URLs." See [here](https://developers.openai.com/codex/app/chrome-extension#upload-files) for details.`

6. **Long article fallback path**
   - Click `写长文` -> `新的创作`.
   - Fill the long article title and body.
   - Click `一键排版`, inspect the generated cards, then click `下一步`.
   - Fill the final title/caption/settings, then publish if authorized.

7. **Verify and report**
   - After publishing, confirm a visible `发布成功` state or find the note on the profile/note-management page.
   - Capture the note title and URL when available.
   - Final response should include the title, URL, format used, and any fallback or limitation encountered.

## Copy Pattern

Use this compact structure for technical project posts:

```text
Title: 我做了一个{specific project category} AI Agent 项目

Caption:
这篇先做项目展示：{Project} 是一个面向{audience/scenario}的{project type}。
它不是单纯{weak comparison}，里面有 {3-6 concrete capabilities/tech pieces}。

GitHub：{repo-url}

{license_or_usage_note_if_any}

#{topic1} #{topic2} #{topic3} #{topic4}
```

Prefer concrete claims:
- "有 LangGraph 编排、RAG、路线/天气/路况工具、Vue 地图前端"
- "支持本地运行/Docker 部署/测试命令"

Avoid vague or unsafe claims:
- "全网最强"
- "保证涨粉"
- "可直接商用" unless the license explicitly allows it.
- "我亲身用了很久" unless supplied by the user.

## Card Spec

The helper script accepts JSON like:

```json
{
  "footer": "GitHub: owner/repo",
  "slides": [
    {
      "kicker": "PROJECT",
      "title": "我做了一个高速出行客服 AI Agent",
      "body": "不是聊天壳子：能查路线、天气、路况。",
      "bullets": ["LangGraph", "FastAPI", "Vue 3", "RAG"],
      "accent": "#e64048"
    }
  ]
}
```

The script writes numbered PNG files suitable for Xiaohongshu image upload.
