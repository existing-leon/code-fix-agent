import argparse
import json
from datetime import datetime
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

    try:
        result = main(
            workdir=args.workdir.resolve(),
            source_file=args.source,
            test_file=args.test,
            task=args.task,
            max_attempts=args.max_attempts,
        )
    except Exception as error:
        print(f"执行异常：{type(error).__name__}: {error}")

        result = {
            "status": "error",
            "attempts": None,
            "source_file": args.source,
            "history": None,
            "error": {
                "type": type(error).__name__,
                "message": str(error),
            }
        }

    report_dir = Path(__file__).resolve().parent.parent / "reports"
    report_dir.mkdir(parents=True, exist_ok=True)

    # 记录保存时间, 包含电脑本地时区
    saved_at = datetime.now().astimezone()
    result["saved_at"] = saved_at.isoformat()

    # 用时间生成报告文件名, 精确到微秒
    report_name = saved_at.strftime(
        "report_%Y%m%d_%H%M%S_%f.json"
    )
    report_path = report_dir / report_name

    # 转成 JSON 字符串, 两份文件使用相同内容
    report_json = json.dumps(
        result,
        ensure_ascii=False,
        indent=2,
    )

    # 保存本次独立报告
    report_path.write_text(report_json, encoding="utf-8")

    # 更新最新报告
    latest_path = report_dir / "last_report.json"
    latest_path.write_text(report_json, encoding="utf-8")

    print(f"结果已保存：{report_path}")

    if result["status"] in ("already_passed", "repaired"):
        exit_code = 0
    else:
        exit_code = 1

    raise SystemExit(exit_code)


if __name__ == '__main__':
    cli()
