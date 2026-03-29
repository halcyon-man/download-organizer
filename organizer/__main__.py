"""
当你运行「python -m organizer」时，Python 会执行本文件。

这里的做法是：把真正的入口放在 cli.main()，本文件只负责调用并
把返回值交给系统（0 表示正常结束，非 0 表示出错）。
"""

from .cli import main

if __name__ == "__main__":
    # SystemExit 会结束进程，并把括号里的数字作为退出码交给操作系统
    raise SystemExit(main())
