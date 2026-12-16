import ast
from pathlib import Path

from agent.llm import chat
from agent.tools import read_file, run_tests, write_file
from difflib import unified_diff


def generate_fix(
        source: str,
        test_code: str,
        test_output: str,
        filename: str,
        task: str,
) -> str:
    """
    :param source:
    :param test_code:
    :param test_output:
    :param filename: 要修复的文件名
    :param task: 预期行为或缺陷描述
    :return:
    """
    prompt = f"""
    你是一名 Python 开发者，请修复 {filename} 中的缺陷。

    任务要求：
    {task}

    约束：
    1. 保留对外使用的函数名称和参数，不修改测试。
    2. 只返回 {filename} 修复后的完整 Python 源码。
    3. 不要解释，不要使用 Markdown 代码块。

    当前源码：
    <source>
    {source}
    </source>

    测试代码：
    <tests>
    {test_code}
    </tests>

    测试或语法检查结果：：
    <test_output>
    {test_output}
    </test_output>
    """

    print("正在请求模型生成修复代码……")
    fixed_code = chat(prompt).strip()

    # 兼容模型仍然返回 Markdown 代码块的情况
    lines = fixed_code.splitlines()
    if (
            len(lines) >= 2
            and lines[0].strip() in ("```python", "```")
            and lines[-1].strip() == "```"
    ):
        fixed_code = "\n".join(lines[1:-1])

    if not fixed_code.strip():
        raise ValueError("模型返回的代码为空")

    # 检查语法；失败时抛出 SyntaxError，由调用方决定是否重试
    ast.parse(fixed_code, filename=filename)

    print("模型生成的代码：")
    print(fixed_code)

    return fixed_code


def main(
        workdir: Path | None = None,
        source_file: str = "calculator.py",
        test_file: str = "test_calculator.py",
        task: str = "average 计算平均值, 空列表返回 0.0。",
        max_attempts: int = 3,
):
    if max_attempts < 1:
        raise ValueError("max_attempts 必须大于等于 1")

    if workdir is None:
        sandbox_dir = Path(__file__).resolve().parent.parent / "sandbox"
    else:
        sandbox_dir = workdir

    report = run_tests(sandbox_dir)
    print("初始测试结果")
    print(report["stderr"])

    if report["timed_out"]:
        print("测试超时, 停止修复")
        return {
            "status": "timed_out",
            "attempts": 0,
            "source_file": source_file,
            "history": [],
        }

    if report["exit_code"] == 0:
        print("测试已全部通过, 无需修复")
        return {
            "status": "already_passed",
            "attempts": 0,
            "source_file": source_file,
            "history": [],
        }

    original = read_file(sandbox_dir, source_file)
    test_code = read_file(sandbox_dir, test_file)

    current_source = original
    keep_changes = False
    attempts = 0
    history = []
    feedback = report["stdout"] + "\n" + report["stderr"]

    try:
        for attempt in range(1, max_attempts + 1):
            attempts = attempt
            print(f"\n===== 第 {attempt} 轮修复 =====")
            try:
                fixed_code = generate_fix(
                    source=current_source,
                    test_code=test_code,
                    test_output=feedback,
                    filename=source_file,
                    task=task,
                )
            except SyntaxError as error:
                feedback = (
                    "上一轮生成的代码未通过 Python 语法检查。\n"
                    f"错误：{error}\n"
                    f"出错行：{error.text or ''}\n"
                    "代码尚未写入, 请重新生成完整、语法正确的源码。"
                )

                history.append(
                    {
                        "attempt": attempt,
                        "exit_code": None,
                        "timed_out": False,
                        "diff": "",
                        "error": {
                            "type": "SyntaxError",
                            "message": str(error),
                        },
                    }
                )

                print(feedback)

                if attempt < max_attempts:
                    print("准备下一轮修复")
                else:
                    print("已达到最大修复次数")

                continue

            changes = unified_diff(
                current_source.splitlines(),
                fixed_code.splitlines(),
                fromfile=f"修改前/{source_file}",
                tofile=f"修改后/{source_file}",
                lineterm="",
            )

            diff_text = "\n".join(changes)

            print("本轮代码差异：")
            print(diff_text)

            write_file(sandbox_dir, source_file, fixed_code)

            report = run_tests(sandbox_dir)
            print(report["stderr"])

            history.append(
                {
                    "attempt": attempt,
                    "exit_code": report["exit_code"],
                    "timed_out": report["timed_out"],
                    "diff": diff_text,
                }
            )

            if report["timed_out"]:
                print("测试超时，停止重试")
                break

            if report["exit_code"] == 0:
                keep_changes = True
                print("测试全部通过，保留修改")
                break

            # 下一轮使用本轮代码，以及对应的新测试结果
            current_source = fixed_code

            feedback = report["stdout"] + "\n" + report["stderr"]

            if attempt < max_attempts:
                print("测试未通过，准备下一轮修复")
            else:
                print("已达到最大修复次数")

    finally:
        if not keep_changes:
            write_file(sandbox_dir, source_file, original)
            print("修复未成功，已恢复最初代码")

    if keep_changes:
        status = "repaired"
    elif report["timed_out"]:
        status = "timed_out"
    else:
        status = "failed"

    return {
        "status": status,
        "attempts": attempts,
        "source_file": source_file,
        "history": history,
    }


if __name__ == '__main__':
    main()
