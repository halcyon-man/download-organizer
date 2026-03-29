"""
核心业务：给定一个文件夹路径，计算「要把哪些文件移到哪」，以及真正执行移动。

这里刻意不碰 argparse，只接收 pathlib.Path，方便以后被 GUI、测试代码复用。
"""

from __future__ import annotations

from pathlib import Path


def _suffix_folder_name(path: Path) -> str:
    """
    根据单个文件路径，决定它应该被放进哪个「扩展名文件夹」里。

    例如：report.PDF -> "pdf"；readme -> "no_extension"（没有后缀）。
    名前加下划线表示「模块内部使用」，不指望外部直接调用（约定，非强制）。
    """
    suf = path.suffix  # 例如 ".txt"；没有后缀则是空字符串 ""
    if not suf:
        return "no_extension"
    # lstrip(".") 去掉前缀点；lower() 避免 pdf、PDF 分成两个文件夹
    name = suf.lstrip(".").lower()
    return name if name else "no_extension"


def _unique_destination(dest: Path) -> Path:
    """
    若目标路径已存在文件，则换一个不冲突的名字（a_1.pdf、a_2.pdf …），避免覆盖。

    说明：只在「计划移动」阶段算好最终路径；真正 rename 时按这个路径来即可。
    """
    if not dest.exists():
        return dest
    stem, suffix = dest.stem, dest.suffix  # 主文件名 + 后缀，如 a 与 .pdf
    parent = dest.parent
    n = 1
    while True:
        candidate = parent / f"{stem}_{n}{suffix}"
        if not candidate.exists():
            return candidate
        n += 1


def plan_moves(root: Path) -> list[tuple[Path, Path]]:
    """
    扫描 root 目录下「直接子项」中的文件，生成 (源路径, 目标路径) 列表。

    - 不递归子文件夹：子目录里的文件不会被拿出来整理（第一版设计如此）。
    - 排序 root.iterdir()：同样一批文件，每次运行打印顺序一致，便于对比、测试。
    """
    if not root.is_dir():
        raise NotADirectoryError(str(root))

    moves: list[tuple[Path, Path]] = []
    for path in sorted(root.iterdir()):
        if not path.is_file():
            # 跳过子文件夹、符号链接等非普通文件可按需扩展；这里只移动普通文件
            continue
        # 目标目录 = 根目录 / 扩展名对应的文件夹名，如 D:\dl\xxx.pdf -> D:\dl\pdf\xxx.pdf
        folder = root / _suffix_folder_name(path)
        dest = _unique_destination(folder / path.name)
        moves.append((path, dest))
    return moves


def execute_moves(moves: list[tuple[Path, Path]]) -> None:
    """
    按 plan_moves 给出的列表真正移动文件。

    mkdir(parents=True)：若 pdf、pdf\子目录等路径中间缺文件夹会一并创建；
    exist_ok=True：文件夹已存在也不报错。
    rename：在同一磁盘分区上一般是「移动」，跨盘行为由操作系统决定。
    """
    for src, dst in moves:
        dst.parent.mkdir(parents=True, exist_ok=True)
        src.rename(dst)
