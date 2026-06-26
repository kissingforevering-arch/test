import subprocess
import json
from typing import List, Dict, Any

# 可在此修改默认 API 地址和 Token（也可以作为函数参数传入）
DEFAULT_URL = "https://maas-dev.sgcis.hksarg/aigc/v1/open/rerank/common"
DEFAULT_TOKEN = "sk-56a1a27e1e07780bf25de764289f46c6"


def cross_similarity(
    query: str,
    documents: List[str],
    model_name: str = "QWEN_RERANK",
    url: str = DEFAULT_URL,
    token: str = DEFAULT_TOKEN,
) -> Dict[str, Any]:
    """
    使用系统 curl 命令调用 rerank 接口，返回服务器响应的 JSON 数据。

    Args:
        query: 查询字符串
        documents: 文档列表（字符串列表）
        model_name: 配置代码，默认为 "QWEN_RERANK"
        url: API 地址
        token: Bearer Token

    Returns:
        解析后的响应字典

    Raises:
        RuntimeError: curl 执行失败或响应不是合法 JSON
    """
    # 构造请求体
    payload = {"configCode": model_name, "query": query, "documents": documents}
    data_str = json.dumps(payload)

    # 构建 curl 命令参数（列表形式，自动处理空格和引号）
    cmd = [
        "curl",
        "--insecure",  # 跳过 SSL 验证
        "-g",          # 禁用 URL 通配符扩展（此处非必需，但保留原样）
        "-X", "POST",
        url,
        "-H", f"Authorization: Bearer {token}",
        "-H", "Content-Type: application/json",
        "-d", data_str,
    ]

    try:
        # 执行 curl 命令，捕获输出
        result = subprocess.run(cmd, capture_output=True, text=True, check=False)
    except FileNotFoundError:
        raise RuntimeError("系统未找到 curl 命令，请确保 curl 已安装并位于 PATH 中")

    # 检查 curl 执行状态
    if result.returncode != 0:
        raise RuntimeError(
            f"curl 命令执行失败 (返回码 {result.returncode})\n"
            f"错误输出: {result.stderr}"
        )

    # 尝试解析响应为 JSON
    try:
        return json.loads(result.stdout)
    except json.JSONDecodeError as e:
        raise RuntimeError(
            f"响应不是合法 JSON: {e}\n原始响应: {result.stdout}"
        ) from e


def cross_similarity_matrix(suba: list[str], subb: list[str]) -> list[float]:
    """
    计算两个子问题列表之间的相似度矩阵。
    
    :param suba: 第一个子问题列表
    :param subb: 第二个子问题列表
    :return: 相似度矩阵，形状为 len(suba) x len(subb)
    """
    similarity_matrix = []
    for a in suba:
        row = []
        for b in subb:
            response = cross_similarity(a, [b])
            score = response.get("score", 0.0)
            row.extend(score)
        similarity_matrix.append(row)
    return similarity_matrix



# ========== 示例调用 ==========
if __name__ == "__main__":
    try:
        response = cross_similarity(
            query="What is AGI?",
            documents=[
                "AGI means Artificial General Intelligence.",
                "The weather is nice today."
            ],
            model_name="QWEN_RERANK"
        )
        print("调用成功，响应：")
        print(json.dumps(response, indent=2, ensure_ascii=False))
    except Exception as e:
        print(f"发生错误: {e}")