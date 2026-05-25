# Introduction Writing Skill for Claude Code

学术论文引言写作全流程自动化 skill —— 从 Zotero 文献提取、PDF 摘要抽取、到引言撰写、引用核验、中英文定稿输出。

## 这是什么？

这是一个 Claude Code 的 **skill 文件**，封装了学术论文引言写作的完整工作流。当你使用 [Claude Code](https://claude.ai/code) 时，只需将这个 skill 放入 `.claude/skills/` 目录，即可通过 `/introduction` 命令触发全流程辅助。

## 能做什么？

```
Phase 1: 文献提取    Phase 2: 摘要汇总    Phase 3: 引言写作    Phase 4: 交叉校核    Phase 5: 定稿输出
┌──────────────┐    ┌──────────────┐    ┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│ Zotero 导出   │ -> │ 英文摘要整理  │ -> │ 英文引言撰写  │ -> │ 逐条核对引用  │ -> │ EN .docx     │
│ PDF 提取      │    │ 中文翻译      │    │ 中英双语版本  │    │ 修正错配/删改 │    │ CN .docx     │
│ API 在线获取  │    │ 编号排序      │    │ 参考文献列表  │    │ 重编号        │    │              │
└──────────────┘    └──────────────┘    └──────────────┘    └──────────────┘    └──────────────┘
```

## 快速开始

### 1. 安装

```bash
# 将此仓库克隆到你的 Claude Code 项目的 .claude/skills/ 目录
git clone https://github.com/YOUR_USERNAME/introduction-skill.git .claude/skills/introduction

# 或者直接复制 introduction.md 到 .claude/skills/
mkdir -p .claude/skills
cp introduction.md .claude/skills/
```

### 2. 使用

在 Claude Code 会话中输入：

```
/introduction
```

然后告诉 Claude 你想做什么，例如：
- "帮我整理这些参考文献的摘要"
- "根据这些摘要帮我写引言"
- "校核我的引言引用是否准确"
- "生成引言的中英文 docx 定稿"

### 3. 准备工作

使用前请确保工作目录下有以下资源：

| 资源 | 说明 |
|------|------|
| Zotero 数据库 | `zotero_copy.sqlite` 或 `zotero_export.txt` |
| 参考文献 PDF | 放在工作目录下（用于提取摘要） |
| Python 环境 | `pip install PyPDF2 python-docx` |

## 工作流详解

### Phase 1: 文献提取

从三个来源获取摘要，优先级依次递减：
1. **Zotero 数据库** — 直接读取 SQLite，获取作者/标题/DOI/摘要
2. **本地 PDF 文件** — 使用 PyPDF2 从 PDF 前 3 页提取 Abstract 段落
3. **在线学术 API** — CrossRef API → Semantic Scholar API 兜底

每条摘要标记来源（Zotero / PDF extraction / CrossRef / Semantic Scholar / NOT FOUND），输出为 `abstracts_raw.json`。

### Phase 2: 摘要汇总

- 将英文摘要按引言引用顺序 `[1]-[N]` 编号排列
- 生成 `参考文献摘要汇总.md`（英文）和 `参考文献摘要汇总_中文.md`（中文翻译）
- 中文翻译遵循"逐句忠实翻译"原则，不做概括或改写

### Phase 3: 引言写作

采用**自适应框架**而非固定模板。Claude 会先分析用户论文的研究对象、核心方法、学科领域和创新点，然后按学术引言的通用"漏斗"逻辑（宏观背景 → 机理/方法基础 → 领域关键问题 → 研究空白 → 本文工作 → 论文组织）定制段落结构。每句论述必有文献支撑，引用紧跟论断 `[1,2,3]`。

### Phase 4: 交叉校核（核心质量控制）

这是本 skill 最有价值的环节 —— 以审稿专家视角逐句逐引用核验：

| 检查项 | 说明 |
|--------|------|
| 摘要是否存在 | REFERENCES NOT FOUND 的文献需补充或删除 |
| 文献信息完整性 | 检查 DOI/期刊/卷号/页码是否齐全 |
| 摘要-论述匹配度 | 摘要是否真实支撑了正文中的论述 |
| 贡献归属正确性 | 检查是否将文献 A 的方法错误归属于文献 B |
| 文献主题相关性 | 非本领域的文献是否被误用作直接支撑 |

### Phase 5: DOCX 输出

- **中文版**: 宋体五号 (10.5pt)，单倍行距，标准中文页边距
- **英文版**: Times New Roman 12pt，单倍行距，标准页边距
- 参考文献用小五号 (9pt) 字体

## 依赖

```bash
pip install PyPDF2 python-docx
```

## 目录结构

```
.
├── .claude/skills/introduction.md   # Skill 文件（核心）
├── README.md                         # 本文件
├── .gitignore
├── fetch_abstracts.py                # 从 CrossRef/Semantic Scholar 获取摘要
├── build_final.py                    # 合并 Zotero + PDF + API 摘要
├── gen_docx.py                       # 生成中英文 DOCX
└── extract_from_zotero.py           # 从 Zotero SQLite 提取文献
```

## 适用场景

- 工程/力学领域学术论文引言写作
- 博士/硕士论文文献综述整理
- 期刊论文投稿前引用准确性检查
- 课题组文献库批量摘要提取

## License

MIT

## Author

Created for automated academic writing workflow with Claude Code.
