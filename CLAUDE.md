# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Hexo static blog (v7.3.0) with Butterfly theme, deployed to GitHub Pages at `https://MzyCf.github.io`.

## Commands

```bash
npm run server      # Start local dev server (hexo server)
npm run build       # Generate static files (hexo generate)
npm run clean       # Clear cache and generated files (hexo clean)
npm run deploy      # Deploy to GitHub Pages (hexo deploy)
```

Full workflow: `npm run clean && npm run build && npm run server`

Local server runs on `http://localhost:4000` by default. If port 4000 is busy, Hexo picks another port automatically.

Two Windows batch scripts exist as convenience wrappers: `hexo-scripts.bat` (interactive menu) and `quick-hexo.bat` (command-line args).

## Architecture

```
source/
  _posts/           # All blog posts as Markdown files (*.md)
  _data/link.yml    # Friendship links data (rendered on /link/)
  css/              # Custom CSS (custom.css, universe.css)
  js/               # Custom JavaScript (right-click menu, universe background, notifications, etc.)
  img/              # All images referenced in posts and config
  link/index.md     # Links page
  tags/index.md     # Tags page
  categories/index.md # Categories page
themes/butterfly/   # Butterfly theme (customized; has its own .git)
scaffolds/          # Templates for new posts, pages, and drafts
public/             # Generated static site (output of hexo generate)
node_modules/       # Dependencies (not committed)
```

## Configuration

Two config files control the site:
- **`_config.yml`** — Hexo core settings (site info, URLs, directory structure, plugins)
- **`_config.butterfly.yml`** — Butterfly theme settings (navigation, appearance, comments, widgets, effects)

The theme config overrides defaults from `themes/butterfly/_config.yml`. The `inject` section in butterfly config inserts custom CSS and JS into the site head/footer.

Key plugins active:
- `hexo-math` with MathJax for LaTeX rendering
- `hexo-generator-search` for local search
- `hexo-deployer-git` for deployment to GitHub Pages
- `hexo-wordcount` for reading time and word count
- Various butterfly-specific plugins (swiper, wowjs, categories-card, etc.)

## Creating Content

New posts use front matter defined in `scaffolds/post.md`:
```yaml
---
title: {{ title }}
date: {{ date }}
tags:
---
```

To enable math in a post, add `mathjax: true` to its front matter.

## Git Workflow

The theme directory (`themes/butterfly/`) has its own `.git` — it is a separate git repository. Standard Hexo workflow: the main repo tracks source and config; generated `public/` files are deployed via `hexo deploy` using the git deployer to the `MzyCf.github.io` repo.
