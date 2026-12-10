import argparse
from pathlib import Path

from agent.demo import main


def cli():
    parser = argparse.ArgumentParser(
        description="根据任务描述和测试结果修复 Python 文件",
    )

    parser.add_argument(
        "--workdir",
        type=Path,
        required=True,
        help="待修复项目的目录",
    )

    parser.add_argument(
        "--source",
        required=True,
        help="相对于工作目录的源码文件路径",
    )

    parser.add_argument(
        "--test",
        required=True,
        help="相对于工作目录的测试文件路径",
    )

    parser.add_argument(
        "--task",
        required=True,
        help="任务要求或缺陷描述",
    )

    parser.add_argument(
        "--max-attempts",
        type=int,
        default=3,
        help="最大修复次数, 默认 3",
    )

    args = parser.parse_args()

    if args.max_attempts < 1:
        parser.error("--max-attempts 必须大于等于 1")

    main(
        workdir=args.workdir.resolve(),
        source_file=args.source,
        test_file=args.test,
        task=args.task,
        max_attempts=args.max_attempts,
    )


if __name__ == '__main__':
    cli()
