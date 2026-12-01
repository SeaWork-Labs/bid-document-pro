#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
new_bid_project.py — 新建投标项目工作目录，并生成全套空白检查表。

用法:
    python new_bid_project.py "2026年XX县高标准农田土壤改良项目" --dir ./投标项目
    python new_bid_project.py "项目名称" --dir ./投标项目 --code XX-2026-001 --deadline 2026-09-30

产出:
    <dir>/<日期>_<项目名>/
    ├── 00_招标文件/
    ├── 01_解读/
    ├── 02_清单与表格/
    ├── 03_投标文件/
    ├── 04_证明材料/
    ├── 05_交付与归档/
    └── 项目档案.md
"""

import argparse
import re
import sys
from datetime import datetime, date
from pathlib import Path

TEMPLATES = {
    "01_解读/招标文件解读表.md": "招标文件解读表",
    "02_清单与表格/废标项与符合性检查表.md": "废标项与符合性检查表",
    "02_清单与表格/评分响应矩阵.md": "评分响应矩阵",
    "02_清单与表格/待补清单.md": "待补清单",
    "05_交付与归档/标书自查报告.md": "标书自查报告",
    "05_交付与归档/递交清单.md": "递交清单",
}

SAFE_PATTERN = re.compile(r'[\\/:*?"<>|\r\n\t]')


def safe_name(name: str) -> str:
    return SAFE_PATTERN.sub("_", name).strip().strip(".") or "未命名项目"


def read_template(skill_root: Path, filename: str) -> str:
    """从技能包的 templates 目录读取同名模板；找不到就返回简易骨架。"""
    path = skill_root / "templates" / filename
    if path.exists():
        return path.read_text(encoding="utf-8")
    return f"# {filename.replace('.md', '')}\n\n> 项目：{{project}}\n\n（模板缺失，请手工填写）\n"


def build_project_archive(name: str, code: str, deadline: str, today: str) -> str:
    days = ""
    if deadline:
        try:
            d = datetime.strptime(deadline, "%Y-%m-%d").date()
            days = f"（距今 {(d - date.today()).days} 天）"
        except ValueError:
            days = "（日期格式应为 YYYY-MM-DD）"
    return f"""# 项目档案

- 项目名称：{name}
- 项目编号：{code or '（待填）'}
- 投标截止：{deadline or '（待填）'} {days}
- 建档日期：{today}

## 进度看板

| 阶段 | 状态 | 完成时间 | 备注 |
|---|---|---|---|
| 项目建档 | ☑ 完成 | {today} | |
| 招标文件解读 | ☐ 未开始 | | |
| 资格与废标排查 | ☐ 未开始 | | |
| 评分办法拆解 | ☐ 未开始 | | |
| 商务标编制 | ☐ 未开始 | | |
| 技术标编制 | ☐ 未开始 | | |
| 报价测算 | ☐ 未开始 | | |
| Word 排版封装 | ☐ 未开始 | | |
| 三级自查 | ☐ 未开始 | | |
| 打印装订盖章 | ☐ 未开始 | | |
| 递交 | ☐ 未开始 | | |
| 开标与跟踪 | ☐ 未开始 | | |

## 铁律提醒

1. 招标文件高于一切经验，冲突时以文件为准。
2. 不编造业绩、证书、社保、财务数据，缺失一律列入待补清单。
3. 先保不被废标，再谈多得分。
4. 每一分都要有证据（写在哪一页 + 附什么证明）。
5. 报价先算后填，禁止拍脑袋。
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="新建投标项目工作目录")
    parser.add_argument("name", help="项目名称")
    parser.add_argument("--dir", default=".", help="父目录，默认当前目录")
    parser.add_argument("--code", default="", help="项目编号")
    parser.add_argument("--deadline", default="", help="投标截止日期 YYYY-MM-DD")
    parser.add_argument(
        "--skill-root",
        default=str(Path(__file__).resolve().parent.parent),
        help="bid-document-pro 技能包根目录",
    )
    args = parser.parse_args()

    today = date.today().isoformat()
    project_name = safe_name(args.name)
    base = Path(args.dir).expanduser().resolve()
    root = base / f"{today}_{project_name}"

    dirs = [
        "00_招标文件",
        "01_解读",
        "02_清单与表格",
        "03_投标文件",
        "04_证明材料",
        "05_交付与归档",
    ]
    for d in dirs:
        (root / d).mkdir(parents=True, exist_ok=True)

    skill_root = Path(args.skill_root).resolve()
    created = []

    (root / "项目档案.md").write_text(
        build_project_archive(args.name, args.code, args.deadline, today),
        encoding="utf-8",
    )
    created.append("项目档案.md")

    for rel, title in TEMPLATES.items():
        content = read_template(skill_root, f"{title}.md")
        content = content.replace("【项目名称】", args.name).replace(
            "【项目编号】", args.code or "（待填）"
        ).replace("【YYYY-MM-DD】", today)
        target = root / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        created.append(rel)

    (root / "04_证明材料" / "待归集.md").write_text(
        "# 证明材料归集清单\n\n"
        "| 序号 | 材料名称 | 用途 | 是否已归集 | 文件位置 |\n"
        "|---|---|---|---|---|\n"
        "| 1 | 营业执照 | 资格 | ☐ | |\n"
        "| 2 | 资质证书 | 资格 | ☐ | |\n"
        "| 3 | 财务审计报告 | 资格 | ☐ | |\n"
        "| 4 | 纳税证明 | 资格 | ☐ | |\n"
        "| 5 | 社保证明 | 资格 | ☐ | |\n"
        "| 6 | 无重大违法记录声明 | 资格 | ☐ | |\n"
        "| 7 | 信用查询截图 | 资格 | ☐ | |\n"
        "| 8 | 业绩合同 | 加分 | ☐ | |\n"
        "| 9 | 体系认证证书 | 加分 | ☐ | |\n"
        "| 10 | 人员证书与社保 | 加分 | ☐ | |\n",
        encoding="utf-8",
    )
    created.append("04_证明材料/待归集.md")

    print(f"[OK] 项目目录已创建：{root}")
    for c in created:
        print(f"     - {c}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
