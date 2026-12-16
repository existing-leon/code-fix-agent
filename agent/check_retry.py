import shutil
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from agent.demo import main

BUGGY = """def average(numbers: list[float]) -> float:
    return sum(numbers) / len(numbers)
"""

WRONG = """def average(numbers: list[float]) -> float:
    return 999.0
"""

CORRECT = """def average(numbers: list[float]) -> float:
    if not numbers:
        return 0.0
    return sum(numbers) / len(numbers)
"""


def check_case(
        responses: list[str | Exception],
        expected_code: str,
        expected_calls: int,
        max_attempts: int = 3,
):
    source_dir = Path(__file__).resolve().parent.parent / "sandbox"

    with TemporaryDirectory() as temp_dir:
        workdir = Path(temp_dir) / "sandbox"

        shutil.copytree(
            source_dir,
            workdir,
            ignore=shutil.ignore_patterns("__pycache__"),
        )

        target = workdir / "calculator.py"
        target.write_text(BUGGY, encoding="utf-8")

        # 临时替代 demo 中的 generate_fix，按顺序返回预设代码
        with patch(
                "agent.demo.generate_fix",
                side_effect=responses,
        ) as fake_generate:
            main(
                workdir=workdir,
                max_attempts=max_attempts,
            )

            assert fake_generate.call_count == expected_calls, (
                "修复调用次数不符合预期"
            )

        assert target.read_text(encoding="utf-8") == expected_code, (
            "最终文件内容不符合预期"
        )


if __name__ == '__main__':
    check_case(
        responses=[WRONG, CORRECT],
        expected_code=CORRECT,
        expected_calls=2,
    )
    print("验证通过：第二轮修复成功！")
    check_case(
        responses=[WRONG, WRONG, WRONG],
        expected_code=BUGGY,
        expected_calls=3,
    )
    print("验证通过：三轮失败后恢复原代码！")

    check_case(
        responses=[WRONG, CORRECT],
        expected_code=BUGGY,
        expected_calls=1,
        max_attempts=1,
    )
    print("验证通过：限制一轮时停止并恢复原代码")

    check_case(
        responses=[
            SyntaxError("模拟模型生成代码时漏写冒号"),
            CORRECT,
        ],
        expected_code=CORRECT,
        expected_calls=2,
    )
    print("验证通过：语法错误后重试成功")

    check_case(
        responses=[
            SyntaxError("第一次语法错误"),
            SyntaxError("第二次语法错误"),
            SyntaxError("第三次语法错误"),
        ],
        expected_code=BUGGY,
        expected_calls=3,
    )
    print("验证通过：连续语法错误后恢复原代码")
