from pathlib import Path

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
    fixed_code = '''def average(numbers: list[float]) -> float:
        """计算平均值；空列表返回 0.0。"""
        if not numbers:
            return 0.0

        return sum(numbers) / len(numbers)
    '''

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
