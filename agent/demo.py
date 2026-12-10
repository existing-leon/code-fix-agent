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

    测试运行结果：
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

    # 只检查语法，不执行代码；语法错误时停止，不修改文件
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
    if workdir is None:
        sandbox_dir = Path(__file__).resolve().parent.parent / "sandbox"
    else:
        sandbox_dir = workdir

    report = run_tests(sandbox_dir)
    print("初始测试结果")
    print(report["stderr"])

    if report["timed_out"]:
        print("测试超时, 停止修复")
        return

    if report["exit_code"] == 0:
        print("测试已全部通过, 无需修复")
        return

    original = read_file(sandbox_dir, source_file)
    test_code = read_file(sandbox_dir, test_file)

    current_source = original
    keep_changes = False

    try:
        for attempt in range(1, max_attempts + 1):
            print(f"\n===== 第 {attempt} 轮修复 =====")

            fixed_code = generate_fix(
                source=current_source,
                test_code=test_code,
                test_output=report["stdout"] + "\n" + report["stderr"],
                filename=source_file,
                task=task,
            )

            changes = unified_diff(
                current_source.splitlines(),
                fixed_code.splitlines(),
                fromfile=f"修改前/{source_file}",
                tofile=f"修改后/{source_file}",
                lineterm="",
            )

            print("本轮代码差异：")
            print("\n".join(changes))

            write_file(sandbox_dir, source_file, fixed_code)

            report = run_tests(sandbox_dir)
            print(report["stderr"])

            if report["timed_out"]:
                print("测试超时，停止重试")
                break

            if report["exit_code"] == 0:
                keep_changes = True
                print("测试全部通过，保留修改")
                break

            # 下一轮使用本轮代码，以及对应的新测试结果
            current_source = fixed_code

            if attempt < max_attempts:
                print("测试未通过，准备下一轮修复")
            else:
                print("已达到最大修复次数")

    finally:
        if not keep_changes:
            write_file(sandbox_dir, source_file, original)
            print("修复未成功，已恢复最初代码")


if __name__ == '__main__':
    main()
