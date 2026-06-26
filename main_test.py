import time
from sgcis_utils import get_ai_response, parse_llm_response
from reranker_utils import cross_similarity, cross_similarity_matrix
from similarity_utils import calculate_keywords_similarity, calculate_subquestions_similarity, find_max_similarity

test_model = "QWEN_CHAT"
#test_model = "DEEPSEEK_CHAT"


def get_structured_data(query: str) -> dict:
    with open('topic_generation_prompt.md', 'r', encoding='utf-8') as f:
        topic_prompt = f.read()
    
    print("正在呼叫 API...")
    # 執行函數並獲取返回的 msg
    start = time.time()
    print(topic_prompt + query)
    result_msg = get_ai_response(test_model, topic_prompt + query)
    parsed_data = parse_llm_response(result_msg)
    end = time.time()

    context = parsed_data.get("topic", "").get("context_entities", "")
    question_summary = parsed_data.get("topic", "").get("question_summary", "")
    sub_questions = parsed_data.get("sub_questions", "")

    return {
        "context": context,
        "question_summary": question_summary,
        "sub_questions": sub_questions
    }    


def similrity_check(query_a, query_b):
    info_a = get_structured_data(query_a)
    info_b = get_structured_data(query_b)

    entities_A = info_a.get("context", [])
    entities_B = info_b.get("context", [])
    print(f"Context 关键词列表 A: {entities_A}")
    print(f"Context 关键词列表 B: {entities_B}")

    context_keywords_similarity, exact_matches, fuzzy_matches = calculate_keywords_similarity(entities_A, entities_B, fuzzy_threshold=0.5)
    print(f"Context 关键词相似度: {context_keywords_similarity}")
    print(f"Context 关键词精确匹配: {exact_matches}")
    print(f"Context 关键词模糊匹配: {fuzzy_matches}")

    topic_a = info_a.get("question_summary", "")
    topic_b = info_b.get("question_summary", "")
    topic_similarity = cross_similarity(topic_a, [topic_b])
    print(f"Topic A: {topic_a}")
    print(f"Topic B: {topic_b}")
    print(f"Topic 相似度: {topic_similarity.get('score', 0.0)}")

    sub_questions_a = info_a.get("sub_questions", [])
    sub_questions_b = info_b.get("sub_questions", [])   
    print(f"Sub-questions A: {sub_questions_a}")
    print(f"Sub-questions B: {sub_questions_b}")    
    sub_questions_a_rewritten = [q.get("rewritten", "") for q in sub_questions_a]
    sub_questions_b_rewritten = [q.get("rewritten", "") for q in sub_questions_b]
    sub_questions_a_original = [q.get("original_quote", "") for q in sub_questions_a]
    sub_questions_b_original = [q.get("original_quote", "") for q in sub_questions_b]


    subquestion_similarity_matrix = cross_similarity_matrix(sub_questions_a_rewritten, sub_questions_b_rewritten)
    print(f"Sub-questions 相似度矩阵: {subquestion_similarity_matrix}")
    subquestion_similarity = calculate_subquestions_similarity(subquestion_similarity_matrix)
    print(f"Sub-questions 平均相似度: {subquestion_similarity}")
    max_similarity, similarity_pairs, similarity_pairs_index = find_max_similarity(subquestion_similarity_matrix, sub_questions_a_rewritten, sub_questions_b_rewritten)
    print(f"Sub-questions 最大相似度: {max_similarity}")
    print(f"Sub-questions 最相似对子: {similarity_pairs}")
    print(f"Sub-questions 最相似对子索引: {similarity_pairs_index}")
    similarity_pairs_original = [(sub_questions_a_original[i], sub_questions_b_original[j]) for i, j in similarity_pairs_index]
    print(f"Sub-questions 最相似对子 (原始问题): {similarity_pairs_original}")

    return {
        "entities_A": entities_A,
        "entities_B": entities_B,
        "context_keywords_similarity": context_keywords_similarity,
        "exact_matches": exact_matches,
        "fuzzy_matches": fuzzy_matches,
        "topic_similarity": topic_similarity,
        "subquestion_similarity": subquestion_similarity,
        "max_subquestion_similarity": max_similarity,
        "similarity_pairs": similarity_pairs_original
    }    

if __name__ == "__main__":
    a = "針對私人興建資助出售房屋先導計劃（下稱「樂建居」）的推行情況，政府可否告知本會：（一）當局今年有否計劃再次推出「樂建居」用地招標；相關選址及預計招標日期為何；（二）鑑於市場反應，當局會否考慮修訂「樂建居」的招標條款，以提高對私人發展商的吸引力？"
    a = "二零二六至二七年度內，房屋局將會透過推行住宅樓宇現存分間單位的登記制度和認證分間單位為簡樸房的認證制度，落實簡樸房規管制度。就此，當局可否告知本會，因應部分受影響的分間單位住戶未必能夠在短時間內尋覓其他合適的居所，當局所提供「過渡性房屋」或「簡約公屋」等支援的相關單位數量為何。"
    b = "為改善住宅樓宇分間單位惡劣的居住環境和安全隱患問題，政府制定了「簡樸房」規管制度，相關法例已於2026年3月1日正式生效。對此，請告知本委員會：1. 2026-2027財政年度，當局宣傳推廣「簡樸房」規管制度的人手編配、工作計劃及開支預算為何？較2025-2026財政年度，有何變化？2. 自2026年3月1日起，首個月內當局分別接獲多少宗「寬限期登記」及「簡樸房認證」的申請個案，上述數字與當局預期的市場反應及申請數額是否相符？若否，當局有何具體計劃以鼓勵業主積極參與登記，並預計將涉及多少額外人手及開支？3. 請以表格形式列明，2026-2027財政年度當局在落實「簡樸房」規管制度四個關鍵環節，即政策完善及制定、宣傳及公眾教育、登記認證和巡查執法上，預計投放的人力資源、財政預算以及具體工作內容。"

    result = similrity_check(a, b)