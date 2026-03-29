"""
命令行界面（CLI）：解析用户在终端输入的参数，再调用 core 里的业务逻辑。

拆分原因：cli 只管「用户怎么说」，core 只管「文件怎么动」，以后改规则时互不纠缠。
"""

import argparse
import sys
from pathlib import Path

from .core import execute_moves, plan_moves


def main(argv: list[str] | None = None) -> int:
    """
    程序总入口。返回整数退出码：0 成功，1 一般错误（例如路径无效）。

    argv：一般不用传；传列表时方便单元测试里模拟命令行参数。
    """
    # ArgumentParser 负责把「--root D:\xxx」这类字符串解析成结构化数据
    parser = argparse.ArgumentParser(
        description="将指定文件夹根目录下的文件按扩展名移动到子文件夹（默认仅预览）。",
    )
    parser.add_argument(
        "--root",
        required=True,
        type=Path,
        help="要整理的文件夹路径（仅处理该目录下一层的文件，不递归子目录）",
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        # store_true：只要命令行里出现了 --apply，这里就是 True；没写就是 False
        help="真正移动文件；不加此参数则只打印将要执行的移动（dry-run）",
    )
    args = parser.parse_args(argv)

    # expanduser：把 ~/xxx 展开成用户主目录；resolve：变成绝对路径并解析掉 .、..
    root = args.root.expanduser().resolve()

    try:
        # 先「计划」要移动哪些文件，不在这里真正动磁盘（除非后面 execute_moves）
        moves = plan_moves(root)
    except NotADirectoryError:
        # 错误信息打到 stderr，和正常输出区分开（管道、日志里更好处理）
        print(f"错误：不是有效目录：{root}", file=sys.stderr)
        return 1

    if not moves:
        print("根目录下没有可移动的文件。")
        return 0

    # 无论是否 --apply，都先打印计划，方便你肉眼核对
    for src, dst in moves:
        print(f"{src} -> {dst}")

    if not args.apply:
        print("\n（以上为预览）若要执行移动，请加上参数 --apply。")
        return 0

    # 用户明确带了 --apply，才真正创建子目录并移动文件
    execute_moves(moves)
    print(f"\n已移动 {len(moves)} 个文件。")
    return 0
