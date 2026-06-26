import numpy as np

# ==========================
# 辅助函数：计算 LCS 长度 (动态规划)
# ==========================
def get_lcs_length(s1: str, s2: str) -> int:
    m, n = len(s1), len(s2)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if s1[i - 1] == s2[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
    return dp[m][n]


def calculate_keywords_similarity_old(list_a: list[str], list_b: list[str], fuzzy_threshold: float = 0.5) -> float:
    """
    计算两个实体列表的混合相似度，并返回匹配明细。
    
    :param list_a: 第一个问题的实体列表
    :param list_b: 第二个问题的实体列表
    :param fuzzy_threshold: 模糊匹配的相似度阈值，默认 0.5
    :return: (相似度分数, 完全匹配列表, 模糊匹配对列表)
    """
    # 处理空列表的边界情况
    if not list_a and not list_b:
        return 0.0, [], []
    if not list_a or not list_b:
        return 0.0, [], []

    # 为了去重，先将列表转换为集合
    set_a = set(list_a)
    set_b = set(list_b)

    # ==========================
    # 第一阶段：精确匹配 (Exact Match)
    # ==========================
    exact_matches = set_a.intersection(set_b)
    exact_match_list = list(exact_matches) # 转换为列表以便返回
    num_exact = len(exact_match_list)

    # 提取剩余不相同的实体
    a_remain = list(set_a - exact_matches)
    b_remain = list(set_b - exact_matches)



    fuzzy_match_pairs = [] # 用于存储配对成功的实体对
    used_b = set() 

    for a in a_remain:
        best_match = None
        best_score = 0.0

        for b in b_remain:
            if b in used_b:
                continue
            
            lcs_len = get_lcs_length(a, b)
            score = lcs_len / max(len(a), len(b))
            
            if score > best_score:
                best_score = score
                best_match = b

        # 满足阈值，记录配对信息
        if best_score >= fuzzy_threshold and best_match:
            fuzzy_match_pairs.append((a, best_match)) # 成对记录
            used_b.add(best_match)

    num_fuzzy = len(fuzzy_match_pairs)

    # ==========================
    # 第三阶段：计算最终相似度
    # ==========================
    union_size = len(set_a) + len(set_b) - num_exact
    denominator = union_size - num_fuzzy

    if denominator == 0:
        return 0.0, exact_match_list, fuzzy_match_pairs

    final_similarity = (num_exact + num_fuzzy) / denominator
    
    return final_similarity, exact_match_list, fuzzy_match_pairs

def calculate_keywords_similarity(
    list_a: list[str], 
    list_b: list[str], 
    fuzzy_threshold: float = 0.5
) -> tuple[float, list[str], list[dict[str, str]]]:
    """
    计算两个实体列表的混合相似度，并返回匹配明细。
    
    :param list_a: 第一个问题的实体列表
    :param list_b: 第二个问题的实体列表
    :param fuzzy_threshold: 模糊匹配的相似度阈值，默认 0.5
    :return: (相似度分数, 完全匹配列表, 模糊匹配对列表)
             模糊匹配对格式示例：[{"A": "实体1", "B": "实体2"}, ...]
    """
    # 处理空列表的边界情况
    if not list_a and not list_b:
        return 0.0, [], []
    if not list_a or not list_b:
        return 0.0, [], []

    # 为了去重，先将列表转换为集合
    set_a = set(list_a)
    set_b = set(list_b)

    # ==========================
    # 第一阶段：精确匹配 (Exact Match)
    # ==========================
    exact_matches = set_a.intersection(set_b)
    exact_match_list = list(exact_matches) # 转换为列表以便返回
    num_exact = len(exact_match_list)

    # 提取剩余不相同的实体
    a_remain = list(set_a - exact_matches)
    b_remain = list(set_b - exact_matches)

    # ==========================
    # 第二阶段：模糊匹配 (Fuzzy Match)
    # ==========================
    fuzzy_match_pairs = [] # 用于存储配对成功的实体对字典
    used_b = set() 

    for a in a_remain:
        best_match = None
        best_score = 0.0

        for b in b_remain:
            if b in used_b:
                continue
            
            # 假设 get_lcs_length 已经在外部定义
            lcs_len = get_lcs_length(a, b)
            score = lcs_len / max(len(a), len(b))
            
            if score > best_score:
                best_score = score
                best_match = b

        # 满足阈值，记录配对信息（修改为字典格式）
        if best_score >= fuzzy_threshold and best_match:
            # 【修改点】将元组 (a, best_match) 改为字典 {"A": a, "B": best_match}
            fuzzy_match_pairs.append({"A": a, "B": best_match}) 
            used_b.add(best_match)

    num_fuzzy = len(fuzzy_match_pairs)

    # ==========================
    # 第三阶段：计算最终相似度
    # ==========================
    union_size = len(set_a) + len(set_b) - num_exact
    denominator = union_size - num_fuzzy

    if denominator == 0:
        return 0.0, exact_match_list, fuzzy_match_pairs

    final_similarity = (num_exact + num_fuzzy) / denominator
    
    return final_similarity, exact_match_list, fuzzy_match_pairs


def calculate_subquestions_similarity(similarity_matrix):
    similarity_matrix = np.asarray(similarity_matrix)
    if similarity_matrix.size == 0:
        return 0.0 
    row_maxes = np.max(similarity_matrix, axis=1)  # 每行最大值
    col_maxes = np.max(similarity_matrix, axis=0)  # 每列最大值

    return (np.mean(row_maxes) + np.mean(col_maxes)) / 2


def find_max_similarity(similarity_matrix, sub_questions_a, sub_questions_b):
    similarity_matrix = np.asarray(similarity_matrix)
    if similarity_matrix.size == 0:
        return 0.0, [], []

    max_similarity = np.max(similarity_matrix)
    rows, cols = np.where(similarity_matrix == max_similarity)
    similarity_pairs = [(sub_questions_a[row], sub_questions_b[col]) for row, col in zip(rows, cols)]
    similarity_pairs_index = [(row, col) for row, col in zip(rows, cols)]
    return max_similarity, similarity_pairs, similarity_pairs_index


# ==========================
# 测试代码
# ==========================
if __name__ == "__main__":
    # 使用我们讨论过的例子
    entities_A = [
      "入境事務處",
      "深圳灣管制站",
      "香園圍邊境管制站"
    ]
    entities_B =  [
      "深圳灣管制站",
      "香園圍邊境管制站",
      "蓮塘口岸",
      "入境處"
    ]

    similarity, exact_matches, fuzzy_matches = calculate_keywords_similarity(entities_A, entities_B, fuzzy_threshold=0.5)
    
    print(f"实体列表 A: {entities_A}")
    print(f"实体列表 B: {entities_B}")
    print(f"合并后的相似度: {similarity}")
    print(f"精确匹配: {exact_matches}")
    print(f"模糊匹配: {fuzzy_matches}")
    # 预期输出: 0.5