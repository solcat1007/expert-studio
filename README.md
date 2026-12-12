# 🧠 Expert Studio — 专家系统可视化工作台

> 把专家系统用到极致 —— 一个可视化创建、编辑、运行、调试专家系统的完整 IDE。
> 所有推理由内置 **ExpertEngine v2.1** 内核驱动：正向链推理、反向链推理、MYCIN 置信度、冲突消解、解释追踪。

[![CI](https://github.com/solcat1007/expert-studio/actions/workflows/ci.yml/badge.svg)](https://github.com/solcat1007/expert-studio/actions/workflows/ci.yml) ![version](https://img.shields.io/badge/version-2.1-blue) ![engine](https://img.shields.io/badge/engine-ExpertEngine%20v2.1-purple) ![license](https://img.shields.io/badge/license-MIT-green)

## ✨ 这是什么

这不是一个"专家系统演示页面"，而是一个**专家系统开发工作台**。你可以在浏览器里：

- 📝 **可视化编辑规则** —— 图形化定义 IF-THEN 产生式规则，无需写代码
- 🧪 **实时推理沙盒** —— 勾选事实，立即看到结论、置信度和完整推理轨迹
- 📚 **多知识库管理** —— 创建、切换、删除多个知识库，本地持久化
- { } **JSON 双向导入导出** —— 与 Python 内核无缝共享知识库
- 🔍 **推理可视化** —— 每一步规则触发、每一次置信度合并都清晰可见
- ⚙️ **四种冲突消解策略** —— 优先级 / 特异度 / 新鲜度 / 随机

同时提供 **Python IDE 命令行工具**（`studio_cli.py`）：生成知识库、校验（环检测/死规则）、推理、解释、生成 Mermaid 规则依赖图。

## 🚀 快速开始

### 网页版
直接双击 `index.html` 即可使用（无需服务器、零外部依赖），或部署到 GitHub Pages。
1. 点顶部「➕ 新建知识库」
2. 在「规则编辑器」新建规则：定义 IF 条件和 THEN 结论
3. 切到「推理沙盒」，勾选事实 → 点「▶ 开始推理」
4. 观察结论置信度、建议和推理轨迹

也可以点左侧「✨ 加载示例库」直接体验。

### 命令行版
```bash
# 生成示例知识库
python3 studio_cli.py demo -o demo.kb.json

# 运行推理
python3 studio_cli.py run demo.kb.json 电源指示灯=灭 风扇转动=否 插座有电=是

# 带完整解释的推理
python3 studio_cli.py explain demo.kb.json 网络连接=已连接 能ping通IP=是 能打开网页=否

# 知识库校验（重复ID/空规则/置信度越界/无用结论）
python3 studio_cli.py validate demo.kb.json

# 统计信息
python3 studio_cli.py stats demo.kb.json

# 生成 Mermaid 规则依赖图
python3 studio_cli.py graph demo.kb.json
```

## 📁 文件结构

| 文件 | 说明 |
|------|------|
| `index.html` | 主界面（规则编辑器 + 推理沙盒 + JSON + 帮助） |
| `engine.js` | ExpertEngine v2.1 浏览器推理内核（正向链/CF/解释） |
| `core.py` | SOLCAT Python 推理内核（供 `studio_cli.py` 独立运行） |
| `studio_cli.py` | Python 命令行工作台（demo/run/explain/validate/graph/stats） |
| `manifest.webmanifest` / `icon.svg` | PWA 配置 |
| `sw.js` | Service Worker 离线缓存 |

## 🧠 推理内核能力（ExpertEngine v2.1）

| 能力 | 说明 |
|------|------|
| 正向链 | 数据驱动，逐轮扫描，冲突消解后触发规则 |
| 反向链 | 目标驱动，深度优先 + 循环检测 |
| MYCIN CF | 多证据合取取最小、同结论证据按 `cf1+cf2-cf1·cf2` 组合 |
| 冲突消解 | priority / specificity / recency / random 四策略 |
| 解释追踪 | 记录 fire / assert / merge / override / stop 全轨迹 |
| 去重收敛 | 规则签名防止同一事实组合无限强化 |

## ⚙️ 规则语法

```
IF  事实键 操作符 值  [AND ...]
THEN 结论键 值  (assert / recommend)
CF = 0~1，PRIORITY = 整数
```

操作符：`==` `!=` `>` `>=` `<` `<=` `in` `contains` `match`

## 🥚 彩蛋秘籍

| 触发 | 效果 |
|------|------|
| `↑↑↓↓←→←→BA`（Konami 秘籍） | 解锁开发者模式隐藏面板 |
| `Ctrl + Shift + T` | 切换赛博朋克主题 |
| 打开浏览器控制台 | 查看 SOLCAT 团队 ASCII 署名 |

## 📄 许可

MIT © SOLCAT Expert Systems Lab — "推理，是一件很酷的事。"
