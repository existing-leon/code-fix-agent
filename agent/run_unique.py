from pathlib import Path

from agent.demo import main

if __name__ == '__main__':
    workdir = (
            Path(__file__).resolve().parent.parent / "sandbox_unique"
    )

    main(
        workdir=workdir,
        source_file="unique.py",
        test_file="test_unique.py",
        task=(
            "unique 对字符串列表去重, "
            "保留元素第一次出现的顺序, "
            "不能修改输入列表, 空列表返回空列表。"
        ),
        max_attempts=3,
    )
