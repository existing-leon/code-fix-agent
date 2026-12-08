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


if __name__ == '__main__':
    from pprint import pprint

    sandbox_dir = Path(__file__).resolve().parent.parent / "sandbox"
    # report = run_tests(sandbox_dir, timeout=1)
    report = run_tests(sandbox_dir)
    pprint(report)
