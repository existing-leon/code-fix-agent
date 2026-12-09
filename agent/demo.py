import ast
from pathlib import Path

from agent.llm import chat
from agent.tools import read_file, run_tests, write_file


def main():
    sandbox_dir = Path(__file__).resolve().parent.parent / "sandbox"

    # report = run_tests(sandbox_dir)
    # print("测试退出码：", report["exit_code"])
    # print(report["stderr"])
    #
    # print("待修复的代码")
    # print(read_file(sandbox_dir, "calculator.py"))

    # 1、运行测试, 确认当前存在的问题
    before = run_tests(sandbox_dir)
    print("修复前退出码：", before["exit_code"])
    print(before["stderr"])

    if before["timed_out"]:
        print("测试超时, 停止修复")
        return

    # 2、读取原始代码
    original = read_file(sandbox_dir, "calculator.py")
    print("原始代码：")
    print(original)

    # 3、准备修复后的代码
    # 读取测试，向模型提供预期行为
    test_code = read_file(sandbox_dir, "test_calculator.py")

    prompt = f"""
    你是一名 Python 开发者，请修复 calculator.py 中的缺陷。

    要求：
    1. average 计算平均值，空列表返回 0.0。
    2. 保留函数名称和参数，不修改测试。
    3. 只返回 calculator.py 修复后的完整 Python 源码。
    4. 不要解释，不要使用 Markdown 代码块。

    当前源码：
    <source>
    {original}
    </source>

    测试代码：
    <tests>
    {test_code}
    </tests>

    测试运行结果：
    <test_output>
    {before["stdout"]}
    {before["stderr"]}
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
    ast.parse(fixed_code, filename="calculator.py")

    print("模型生成的代码：")
    print(fixed_code)

    # 4、写入修复, 并运行测试
    keep_changes = False

    try:
        write_file(sandbox_dir, "calculator.py", fixed_code)

        after = run_tests(sandbox_dir)
        print("修复后退出码：", after["exit_code"])
        print(after["stderr"])

        keep_changes = (
                not after["timed_out"]
                and after["exit_code"] == 0
        )

    finally:
        if not keep_changes:
            write_file(sandbox_dir, "calculator.py", original)
            print("修复未通过验证, 已恢复原代码")

    if keep_changes:
        print("修复通过, 保留修改")


if __name__ == '__main__':
    main()
