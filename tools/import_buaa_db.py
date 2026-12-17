#!/usr/bin/env python3
"""把本地 BUAA_DB 仓库的课程笔记、总复习与 2026 期末回忆转换为 Hexo 博客文章。

用法：
    python3 tools/import_buaa_db.py [BUAA_DB仓库路径，默认 /Users/wv/BUAA_DB]

功能：
    - 将 Note/1~10、Note/review/{复习知识点,速通}.md、往年题解答/2026年期末回忆.md 导入 source/_posts/
    - 将各章配图转为 WebP（显著减小体积）并放入文章同名资源目录（post_asset_folder）
    - 将 Obsidian/GitHub Alerts（> [!NOTE]/[TIP]/[IMPORTANT]/[ERROR]）转换为 Fluid 主题 {% note %} 标签
    - 自动重写总复习页中的跨章相对链接，清理本地课件 PDF 死链
    - 为每篇文章末尾附上 BUAA DB 导航、GitHub 仓库、作业解答与往年题 PDF 链接
"""

import re
import shutil
import sys
from datetime import date, timedelta
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    Image = None

IMG_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg"}
CONVERTIBLE_EXTS = {".png", ".jpg", ".jpeg"}
POSTS_DIR = Path("source/_posts")

REPO_URL = "https://github.com/wv-ce/BUAA_DB"
HW_URL = "https://github.com/wv-ce/BUAA_DB/tree/main/%E4%BD%9C%E4%B8%9A"
PAST_PDF_URL = (
    "https://github.com/wv-ce/BUAA_DB/blob/main/"
    "%E5%BE%80%E5%B9%B4%E9%A2%98%E8%A7%A3%E7%AD%94/2022-2023%E6%9C%9F%E6%9C%AB%E8%A7%A3%E7%AD%94.pdf"
)

# (章号, slug, 文章标题, 话题标签, 简介)
CHAPTERS = [
    (
        1,
        "buaa-db-ch1",
        "BUAA DB 第一章：概述",
        "概述",
        "北航数据库系统原理第一章笔记：数据管理发展阶段、数据模型、三级模式与两级映像、数据库系统组成。",
    ),
    (
        2,
        "buaa-db-ch2",
        "BUAA DB 第二章：关系数据库",
        "关系数据库",
        "北航数据库系统原理第二章笔记：关系数据结构、关系完整性约束与关系代数运算。",
    ),
    (
        3,
        "buaa-db-ch3",
        "BUAA DB 第三章：关系数据库标准语言 SQL",
        "SQL",
        "北航数据库系统原理第三章笔记：SQL 数据定义、单表/连接/嵌套/集合查询、数据更新与视图。",
    ),
    (
        4,
        "buaa-db-ch4",
        "BUAA DB 第四章：数据库保护",
        "数据库保护",
        "北航数据库系统原理第四章笔记：数据库安全性控制（DAC/MAC）、完整性约束、触发器与审计。",
    ),
    (
        5,
        "buaa-db-ch5",
        "BUAA DB 第五章：关系数据理论",
        "关系数据理论",
        "北航数据库系统原理第五章笔记：函数依赖、Armstrong 公理、闭包与极小依赖集、1NF～BCNF/4NF、无损连接与模式分解。",
    ),
    (
        6,
        "buaa-db-ch6",
        "BUAA DB 第六章：数据库设计",
        "数据库设计",
        "北航数据库系统原理第六章笔记：需求分析、E-R 概念模型设计、逻辑结构转换与物理设计。",
    ),
    (
        7,
        "buaa-db-ch7",
        "BUAA DB 第七章：存储管理和索引",
        "存储与索引",
        "北航数据库系统原理第七章笔记：磁盘存储与缓冲区管理、文件组织、B+ 树索引与散列索引。",
    ),
    (
        8,
        "buaa-db-ch8",
        "BUAA DB 第八章：查询处理与查询优化",
        "查询优化",
        "北航数据库系统原理第八章笔记：查询处理步骤、选择与连接算子实现、关系代数等价变换与代数/物理优化。",
    ),
    (
        9,
        "buaa-db-ch9",
        "BUAA DB 第九章：事务处理技术",
        "事务处理",
        "北航数据库系统原理第九章笔记：事务 ACID 特性、故障恢复（日志与检查点）、并发控制（封锁、两段锁协议与死锁）。",
    ),
    (
        10,
        "buaa-db-ch10",
        "BUAA DB 第十章：数据库技术新发展",
        "数据库新技术",
        "北航数据库系统原理第十章笔记：大数据与新型数据库技术、分布式数据库基础。",
    ),
]

ALERT_MAP = {
    "NOTE": ("info", ""),
    "TIP": ("success", ""),
    "IMPORTANT": ("primary", ""),
    "WARNING": ("warning", ""),
    "CAUTION": ("danger", ""),
    "ERROR": ("danger", "**课件勘误**："),
}

BASE_DATE = date(2026, 12, 1)


def chapter_permalink(ch_num: int) -> str:
    d = BASE_DATE + timedelta(days=ch_num - 1)
    return f"/{d.year:04d}/{d.month:02d}/{d.day:02d}/buaa-db-ch{ch_num}/"


def strip_leading_h1(text: str) -> str:
    return re.sub(r"^#\s+[^\n]+\n+", "", text.lstrip(), count=1)


def fix_nunjucks_conflicts(text: str) -> str:
    """避免 LaTeX 中的 \\#} 末尾 `#}` 被 Hexo Nunjucks 当作注释结束符报错。"""
    return text.replace(r"\#}", r"\#\relax}")


def convert_alerts_to_fluid_notes(text: str) -> str:
    """将 GitHub/Obsidian Alert 语法（含列表内缩进情况）转换为 Fluid {% note %} 标签。"""
    lines = text.splitlines()
    out = []
    i = 0
    in_fence = False

    while i < len(lines):
        line = lines[i]
        if re.match(r"^\s*```", line):
            in_fence = not in_fence
            out.append(line)
            i += 1
            continue

        if not in_fence:
            m = re.match(r"^([ \t]*)>[ \t]*\[!([A-Za-z]+)\][ \t]*(.*)$", line)
            if m:
                indent, kind, trailing = m.group(1), m.group(2).upper(), m.group(3).strip()
                note_class, prefix = ALERT_MAP.get(kind, ("info", ""))
                body_lines = []
                if trailing:
                    body_lines.append(trailing)
                i += 1
                while i < len(lines):
                    qm = re.match(r"^" + re.escape(indent) + r">(?:[ \t]?(.*))?$", lines[i])
                    if qm:
                        body_lines.append(qm.group(1) or "")
                        i += 1
                    else:
                        break

                # 去掉首尾多余空行
                while body_lines and not body_lines[0].strip():
                    body_lines.pop(0)
                while body_lines and not body_lines[-1].strip():
                    body_lines.pop()

                if prefix and body_lines:
                    body_lines[0] = prefix + body_lines[0]

                # 缩进块前如果紧接列表内容且没有空行，不破坏列表续行；Fluid note 会输出 HTML <div> 块
                if out and out[-1].strip():
                    out.append("")
                out.append(f"{indent}{{% note {note_class} %}}")
                for bl in body_lines:
                    out.append(bl)
                out.append(f"{indent}{{% endnote %}}")
                if i < len(lines) and lines[i].strip():
                    out.append("")
                continue

        out.append(line)
        i += 1

    return "\n".join(out)


def convert_and_copy_images(src_dir: Path, asset_dir: Path, body: str, slug: str) -> tuple[str, int, int, int]:
    """将图片转为 WebP（若可用）并复制到同名资源目录，返回 (新正文, 图片数, 原始字节, 新字节)。"""
    if asset_dir.exists():
        shutil.rmtree(asset_dir)

    imgs = sorted(
        [f for f in src_dir.iterdir() if f.is_file() and f.suffix.lower() in IMG_EXTS]
    ) if src_dir and src_dir.is_dir() else []

    orig_bytes = 0
    new_bytes = 0
    replacements = []

    for img_path in imgs:
        asset_dir.mkdir(parents=True, exist_ok=True)
        orig_bytes += img_path.stat().st_size

        if Image is not None and img_path.suffix.lower() in CONVERTIBLE_EXTS:
            new_name = img_path.stem + ".webp"
            dst = asset_dir / new_name
            with Image.open(img_path) as im:
                if im.mode not in ("RGB", "RGBA"):
                    im = im.convert("RGBA" if "transparency" in im.info else "RGB")
                im.save(dst, format="WEBP", quality=85, method=4)
            new_bytes += dst.stat().st_size
            replacements.append((img_path.name, new_name))
        else:
            dst = asset_dir / img_path.name
            shutil.copy2(img_path, dst)
            new_bytes += dst.stat().st_size

    for orig_name, new_name in replacements:
        body = re.sub(
            r"(!\[[^\]]*\]\()(?:\./)?" + re.escape(orig_name) + r'((?:\s+"[^"]*")?\))',
            rf"\g<1>{new_name}\g<2>",
            body,
        )

    # 校验所有图片引用是否存在
    for _, ref in re.findall(r"!\[([^\]]*)\]\(([^)\s]+)\)", body):
        if ref.startswith(("http://", "https://", "/")):
            continue
        name = Path(ref).name
        if name and not (asset_dir / name).exists():
            print(f"[警告] {slug} 缺少图片：{ref}")

    return body, len(imgs), orig_bytes, new_bytes


def make_footer(prev_link=None, next_link=None) -> str:
    nav = []
    if prev_link:
        nav.append(f"上一章：[{prev_link[0]}]({prev_link[1]})")
    nav.append("[BUAA DB 专栏导航](/db/)")
    if next_link:
        nav.append(f"下一章：[{next_link[0]}]({next_link[1]})")
    nav_line = " ｜ ".join(nav)
    return (
        "\n\n---\n\n"
        f"> {nav_line}\n>\n"
        f"> 配套资料：[BUAA_DB GitHub 仓库]({REPO_URL}) ｜ "
        f"[平时作业解答]({HW_URL}) ｜ "
        f"[2022–2023 期末解答 PDF]({PAST_PDF_URL})"
    )


def build_front_matter(title: str, post_date: date, categories: list[str], tags: list[str], desc: str) -> str:
    cats_str = ", ".join(categories)
    tags_str = ", ".join(tags)
    return (
        "---\n"
        f"title: {title}\n"
        f"date: {post_date.isoformat()} 10:00:00\n"
        f"categories: [{cats_str}]\n"
        f"tags: [{tags_str}]\n"
        f"description: {desc}\n"
        "---\n\n"
    )


def main():
    repo = Path(sys.argv[1] if len(sys.argv) > 1 else "/Users/wv/BUAA_DB").expanduser().resolve()
    note_dir = repo / "Note"
    if not note_dir.is_dir():
        print(f"未找到 Note 目录：{note_dir}")
        sys.exit(1)

    POSTS_DIR.mkdir(parents=True, exist_ok=True)
    created = []
    total_orig = 0
    total_new = 0
    total_imgs = 0

    # 1. 导入第 1～10 章理论笔记
    for idx, (ch_num, slug, title, topic_tag, desc) in enumerate(CHAPTERS):
        src_dir = note_dir / str(ch_num)
        src_md = src_dir / f"{ch_num}.md"
        raw = src_md.read_text(encoding="utf-8")
        body = strip_leading_h1(raw)
        body = fix_nunjucks_conflicts(body)
        body = convert_alerts_to_fluid_notes(body)

        asset_dir = POSTS_DIR / slug
        body, n_imgs, ob, nb = convert_and_copy_images(src_dir, asset_dir, body, slug)
        total_orig += ob
        total_new += nb
        total_imgs += n_imgs

        prev_link = (CHAPTERS[idx - 1][2], chapter_permalink(CHAPTERS[idx - 1][0])) if idx > 0 else None
        next_link = (CHAPTERS[idx + 1][2], chapter_permalink(CHAPTERS[idx + 1][0])) if idx + 1 < len(CHAPTERS) else (
            "BUAA DB 课程总复习知识点", "/2026/12/11/buaa-db-review/"
        )
        body += make_footer(prev_link, next_link)

        post_date = BASE_DATE + timedelta(days=ch_num - 1)
        fm = build_front_matter(title, post_date, ["BUAA DB", "理论笔记"], ["BUAA DB", topic_tag], desc)
        out = POSTS_DIR / f"{slug}.md"
        out.write_text(fm + body.strip() + "\n", encoding="utf-8")
        created.append(f"{out}  ({n_imgs} 张图片)")

    # 2. 导入总复习知识点（重写跨章链接 & 去掉本地课件死链）
    review_src = note_dir / "review" / "复习知识点.md"
    review_body = strip_leading_h1(review_src.read_text(encoding="utf-8"))
    review_body = fix_nunjucks_conflicts(review_body)
    review_body = review_body.replace(
        "[`db_b_复习-核心知识要点.pdf`](../../课件/db_b_复习-核心知识要点.pdf)",
        "`db_b_复习-核心知识要点.pdf`",
    )
    for ch_num, *_ in CHAPTERS:
        review_body = review_body.replace(f"(../{ch_num}/{ch_num}.md)", f"({chapter_permalink(ch_num)})")
    review_body = convert_alerts_to_fluid_notes(review_body)
    review_body += make_footer(
        ("BUAA DB 第十章：数据库技术新发展", chapter_permalink(10)),
        ("BUAA DB 考前速通背诵笔记", "/2026/12/12/buaa-db-quick-review/"),
    )
    review_fm = build_front_matter(
        "BUAA DB 课程总复习知识点",
        date(2026, 12, 11),
        ["BUAA DB", "知识梳理"],
        ["BUAA DB"],
        "北航数据库系统原理课程总复习知识点：按四大部分十章框架梳理红字核心要点，并附各章笔记直达链接。",
    )
    review_out = POSTS_DIR / "buaa-db-review.md"
    review_out.write_text(review_fm + review_body.strip() + "\n", encoding="utf-8")
    created.append(f"{review_out}  (0 张图片)")

    # 3. 导入考前速通背诵笔记
    quick_src = note_dir / "review" / "速通.md"
    quick_body = strip_leading_h1(quick_src.read_text(encoding="utf-8"))
    quick_body = fix_nunjucks_conflicts(quick_body)
    quick_body = convert_alerts_to_fluid_notes(quick_body)
    quick_body += make_footer(
        ("BUAA DB 课程总复习知识点", "/2026/12/11/buaa-db-review/"),
        ("BUAA DB 2026 年期末考试题目回忆", "/2026/12/17/buaa-db-2026-final/"),
    )
    quick_fm = build_front_matter(
        "BUAA DB 考前速通背诵笔记",
        date(2026, 12, 12),
        ["BUAA DB", "知识梳理"],
        ["BUAA DB"],
        "北航数据库系统原理考前速记与默写自测版，标注易错点与关键补充要点。",
    )
    quick_out = POSTS_DIR / "buaa-db-quick-review.md"
    quick_out.write_text(quick_fm + quick_body.strip() + "\n", encoding="utf-8")
    created.append(f"{quick_out}  (0 张图片)")

    # 4. 导入 2026 年期末题目回忆（升级标题层级 + 关联知识点传送门）
    final_src = repo / "往年题解答" / "2026年期末回忆.md"
    final_body = fix_nunjucks_conflicts(final_src.read_text(encoding="utf-8").strip())
    final_body = re.sub(r"^###\s+", "## ", final_body, flags=re.M)
    final_body += (
        "\n\n## 对应知识点传送门\n\n"
        f"- **数据结构化 / 三级模式与数据独立性**：见 [第一章：概述]({chapter_permalink(1)})\n"
        f"- **关系模式与关系 / 实体与参照完整性 / 关系代数除法**：见 [第二章：关系数据库]({chapter_permalink(2)})\n"
        f"- **建表、双重 `NOT EXISTS`、`GROUP BY` / 聚集函数、`UPDATE`**：见 [第三章：SQL]({chapter_permalink(3)})\n"
        f"- **属性闭包、候选码、无损连接、BCNF 判断、保持双特性的 3NF 分解**：见 [第五章：关系数据理论]({chapter_permalink(5)})\n"
        f"- **数据库设计各阶段 / 物业小区 E-R 图与关系模式转换**：见 [第六章：数据库设计]({chapter_permalink(6)})\n"
        f"- **查询处理与查询优化步骤**：见 [第八章：查询处理与查询优化]({chapter_permalink(8)})\n"
        f"- **死锁定义与预防方法**：见 [第九章：事务处理技术]({chapter_permalink(9)})\n"
        "- **考前速查**：[课程总复习知识点](/2026/12/11/buaa-db-review/) ｜ [考前速通背诵笔记](/2026/12/12/buaa-db-quick-review/)"
    )
    final_body += make_footer(
        ("BUAA DB 考前速通背诵笔记", "/2026/12/12/buaa-db-quick-review/"),
        None,
    )
    final_fm = build_front_matter(
        "BUAA DB 2026 年期末考试题目回忆",
        date(2026, 12, 17),
        ["BUAA DB", "期末回忆"],
        ["BUAA DB"],
        "北航 2026 年《数据库系统原理》期末考试题型与考点回忆，涵盖简答、规范化、SQL、关系代数与物业小区 E-R 设计题。",
    )
    final_out = POSTS_DIR / "buaa-db-2026-final.md"
    final_out.write_text(final_fm + final_body.strip() + "\n", encoding="utf-8")
    created.append(f"{final_out}  (0 张图片)")

    print(f"共生成 {len(created)} 篇文章：")
    for c in created:
        print("  " + c)
    if total_imgs:
        print(
            f"图片处理完成：共 {total_imgs} 张，"
            f"{total_orig / 1024 / 1024:.2f} MB -> {total_new / 1024 / 1024:.2f} MB"
            f"（压缩率 {(1 - total_new / total_orig) * 100:.1f}%）"
        )


if __name__ == "__main__":
    main()
