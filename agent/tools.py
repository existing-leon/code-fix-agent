import subprocess
import sys
from pathlib import Path


def run_tests(workdir: Path, timeout: int = 30) -> dict:
    # 1、检查 workdir 是否存在且为目录
    if not workdir.exists():
        raise FileNotFoundError(f"目录不存在：{workdir}")

    if not workdir.is_dir():
        raise NotADirectoryError(f"路径不是目录：{workdir}")

    # 2、构造测试命令
    command = [
        sys.executable,
        "-m",
        "unittest",
        "discover",
        "-s",
        ".",
        "-v",
    ]

    # 3、执行命令，捕获输出
    try:
        result = subprocess.run(
            command,
            cwd=workdir,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return {
            "exit_code": None,
            "stdout": "",
            "stderr": f"执行测试超过 {timeout} 秒, 已停止",
            "timed_out": True,
        }

    # 4、返回结构化结果
    return {
        "exit_code": result.returncode,
        "stdout": result.stdout,
        "stderr": result.stderr,
        "timed_out": False,
    }


def read_file(workdir: Path, relative_path: str) -> str:
    """读取工作目录内的 UTF-8 文本文件。"""
    # 1、将工作目录转换为绝对路径
    root = workdir.resolve()

    if not root.exists():
        raise FileNotFoundError(f"工作目录不存在：{root}")

    if not root.is_dir():
        raise NotADirectoryError(f"工作路径不是目录：{root}")

    # 2、拼接文件路径，并解析为绝对路径
    requested_path = Path(relative_path)

    if requested_path.is_absolute():
        raise ValueError("请提供相对于工作目录的路径")

    # 3、确认文件仍在工作目录内
    file_path = (root / requested_path).resolve()

    # 4、检查文件是否存在且为普通文件
    if not file_path.is_relative_to(root):
        raise ValueError(f"不允许读取工作目录之外的文件：{relative_path}")

    # 5、检查目录是否为普通文件
    if not file_path.exists():
        raise FileNotFoundError(f"文件不存在：{file_path}")

    if not file_path.is_file():
        raise ValueError(f"路径不是普通文件：{file_path}")

    # 6、读取文本
    return file_path.read_text(encoding="utf-8")


def write_file(
        workdir: Path,
        relative_path: str,
        content: str,
) -> str:
    """覆盖已有文件, 并返回修改前的内容"""
    # 1、检查工作目录和目标路径
    # 1.1 将工作目录转换为绝对路径
    root = workdir.resolve()

    if not root.exists():
        raise FileNotFoundError(f"工作目录不存在：{root}")

    if not root.is_dir():
        raise NotADirectoryError(f"工作路径不是目录：{root}")

    # 1.2 拼接文件路径, 并解析为绝对路径
    requested_path = Path(relative_path)

    if requested_path.is_absolute():
        raise ValueError("请提供相对于工作目录的路径")

    # 1.3 确认文件仍在工作目录内
    file_path = (root / requested_path).resolve()

    # 1.4 检查文件是否存在且为普通文件
    if not file_path.is_relative_to(root):
        raise ValueError(f"不允许修改工作目录之外的文件：{relative_path}")

    # 1.5 检查目录是否为普通文件
    if not file_path.exists():
        raise FileNotFoundError(f"文件不存在：{file_path}")

    if not file_path.is_file():
        raise ValueError(f"路径不是普通文件：{file_path}")

    # 2、读取旧内容
    old_content = file_path.read_text(encoding="utf-8")

    # 3、写入新内容
    file_path.write_text(content, encoding="utf-8")

    # 4、返回旧内容
    return old_content


if __name__ == '__main__':

    sandbox_dir = Path(__file__).resolve().parent.parent / "sandbox"
    # report = run_tests(sandbox_dir, timeout=1)
    # report = run_tests(sandbox_dir)
    # print(report)

    # content = read_file(sandbox_dir, "test_sample.py")
    # print(content)

    # old_content = write_file(
    #     sandbox_dir,
    #     "example.txt",
    #     "hello agent\n"
    # )
    #
    # print("修改前：", repr(old_content))
    # print("修改后：", repr(read_file(sandbox_dir, "example.txt")))

    original = read_file(sandbox_dir, "example.txt")

    try:
        old_content = write_file(
            sandbox_dir,
            "example.txt",
            "hello agent\n"
        )

        assert old_content == original
        assert read_file(sandbox_dir, "example.txt") == "hello agent\n"
        print("写入和返回内容验证通过")
    finally:
        write_file(sandbox_dir, "example.txt", original)

    assert read_file(sandbox_dir, "example.txt") == original
    print("恢复原内容验证通过")
