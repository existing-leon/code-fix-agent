import json
import os
from urllib.error import HTTPError
from urllib.request import Request, urlopen


def chat(message: str) -> str:
    """尝试通过 Anthropic Messages 格式调用本地桥接。"""
    url = "http://127.0.0.1:8230/v1/messages"

    payload = {
        "model": "deepseek-v4-flash",
        "max_tokens": 1024,
        "messages": [
            {"role": "user", "content": message},
        ],
        "stream": False,
    }

    headers = {
        "Content-Type": "application/json",
        "anthropic-version": "2023-06-01",
    }

    # 认证方式最终以桥接配置为准
    api_key = os.environ.get("LLM_API_KEY")
    if api_key:
        headers["x-api-key"] = api_key

    request = Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST",
    )

    try:
        with urlopen(request, timeout=60) as response:
            result = json.loads(response.read().decode("utf-8"))
    except HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace")
        raise RuntimeError(
            f"请求地址：{url}\n"
            f"HTTP 状态码：{error.code}\n"
            f"响应内容：{detail[:2000]}"
        ) from error

    # Messages 接口的回答由多个内容块组成，只提取文本块
    blocks = result.get("content")

    if not isinstance(blocks, list):
        raise ValueError(
            f"响应中缺少 content 列表，返回字段：{list(result)}"
        )

    answer = "\n".join(
        block["text"]
        for block in blocks
        if block.get("type") == "text"
        and isinstance(block.get("text"), str)
    )

    if not answer.strip():
        raise ValueError("模型响应中没有有效文本")

    return answer


if __name__ == "__main__":
    answer = chat("请用一句中文介绍你能如何帮助修复 Python 代码。")
    print(answer)
