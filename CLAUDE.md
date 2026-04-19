# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

**书斋** — 个人本地电子书管理系统，用于管理 1000+ 电子书库，支持多维度搜索、分类和筛选。

## 技术栈

| 层级 | 技术 | 说明 |
|------|------|------|
| 前端 | HTML/CSS/JavaScript | 单页应用，响应式界面 |
| 后端 | Python | 本地 HTTP 服务（待实现） |
| 数据库 | SQLite | 本地数据库 `book.db`（待实现） |
| 数据源 | 豆瓣 | 爬虫/公开接口获取评分分类（待实现） |

## 项目结构

```
code/
├── index.html      # 前端页面（已实现）
├── styles.css      # 样式文件（待实现）
├── app.js          # 前端逻辑（待实现）
├── server.py       # 后端服务（待实现）
├── scanner.py      # 书籍扫描模块（待实现）
├── douban.py       # 豆瓣数据抓取（待实现）
├── database.py     # 数据库操作（待实现）
├── book.db         # SQLite 数据库文件（待实现）
└── requirements.txt # Python 依赖（待实现）
```

## 当前状态

项目处于初始阶段，前端 HTML 已部分实现，后端服务尚未创建。

**待实现模块**（按优先级）:
- `server.py` — Python HTTP 服务，提供 REST API
- `database.py` — SQLite 数据库操作
- `scanner.py` — 扫描 D:\book 目录，发现并解析电子书
- `douban.py` — 豆瓣数据抓取
- `styles.css` / `app.js` — 完善前端交互

## 核心数据结构

**书籍信息表 (books)**
- `id`, `file_path`, `file_name`, `file_format`, `file_size`
- `title`, `author`, `douban_id`, `douban_score`, `douban分类`
- `subject_tags`, `quality_tags`, `added_date`, `scan_date`, `folder_path`

**分类字典 (categories)**
- `id`, `name`, `parent_id`, `book_count`

## 启动方式

```bash
# 后端服务（实现后）
python server.py
```

浏览器打开 `index.html` 即可访问。

## 界面设计

- 中式书房风格，暖米色调配朱红点缀
- 思源字体 + Noto Serif SC
- 侧边栏主题分类导航 + 主区域书架/列表视图切换
