import subprocess
import json
import time
import re
from typing import Dict, Any, Optional



def parse_llm_response(raw_text: str) -> Optional[Dict[str, Any]]:
    """
    解析大模型返回的 JSON 字符串，包含自动清洗和基础校验功能。
    
    参数:
        raw_text (str): 大模型返回的原始字符串
        
    返回:
        dict: 解析成功后的字典；如果解析彻底失败，则返回 None
    """
    if not raw_text or not raw_text.strip():
        print("❌ [錯誤] LLM 返回了空字串")
        return None

    # 1. 文本清洗：使用正則表達式暴力剝離可能存在的 Markdown 標籤和多餘空白
    # 這個正則會去掉開頭的 ```json, ``` 以及結尾的 ```
    cleaned_text = re.sub(r"^```json\s*|```$", "", raw_text.strip(), flags=re.IGNORECASE)
    
    cleaned_text = re.sub(r"\s*```$", "", cleaned_text)
    
    try:
        # 2. 核心解析
        parsed_data = json.loads(cleaned_text)
        
        # 3. 基礎字段校驗 (防禦性編程)
        expected_keys = ["topic", "sub_questions"]
        missing_keys = [key for key in expected_keys if key not in parsed_data]
        
        if missing_keys:
            print(f"⚠️ [警告] JSON 格式缺失預期字段: {missing_keys}")
            # 視乎你的業務邏輯，這裡可以選擇 return None 觸發重試，或者勉強返回
            
        # 確保 context_entities 是一個列表
        if "topic" in parsed_data and "context_entities" not in parsed_data["topic"]:
            parsed_data["topic"]["context_entities"] = []
            
        return parsed_data
    

    except json.JSONDecodeError as e:
        # 4. 終極報錯攔截
        print(f"❌ [致命錯誤] JSON 解析失敗！原因: {e}")
        print(f"--- 導致失敗的原始文本 ---\n{raw_text}\n---------------------------")
        # 這裡建議在生產環境中寫入 Error Log，方便後續人工排查或將此條目丟回隊列重試
        return None

def get_ai_response(model_name: str, query: str) -> str:
    """
    透過原生 curl 呼叫 API 並獲取 AI 模型的回答
    
    :param model_name: 模型代碼 (例如: "QWEN_CHAT", "DEEPSEEK_CHAT")
    :param query: 使用者的提問內容
    :return: AI 的回覆字串 (msg)，若發生錯誤則返回錯誤資訊
    """
    # 1. 準備請求數據 (將入參替換進 payload)
    payload = {
        "configCode": model_name,
        "messages": [
            {"role": "user", "content": query}
        ],
        "stream": False,
        "temperature": 0.01
    }

    # 2. 構造 curl 命令
    curl_command = [
        "curl", "--insecure", "-g", "-s", 
        "-X", "POST",
        "https://maas-dev.sgcis.hksarg/aigc/v1/open/chat/common",
        "-H", "Authorization: Bearer sk-56a1a27e1e07780bf25de764289f46c6",
        "-H", "Content-Type: application/json",
        "-d", json.dumps(payload)
    ]

    try:
        # 3. 執行系統命令，並捕獲它的輸出結果
        result = subprocess.run(
            curl_command, 
            capture_output=True, 
            text=True, 
            encoding='utf-8' # 確保能夠正確解析繁體中文
        )

        # 4. 檢查是否執行成功並提取 msg
        if result.returncode == 0:
            try:
                # 將 curl 抓回來的文本轉換為 Python 字典
                response_data = json.loads(result.stdout)
                msg = response_data.get("message", "")
                return msg
                
            except json.JSONDecodeError:
                error_msg = f"⚠️ 成功收到數據，但無法解析為 JSON，原始返回內容：\n{result.stdout}"
                return error_msg
        else:
            error_msg = f"❌ 請求失敗！curl 返回碼：{result.returncode}\n錯誤詳情：{result.stderr}"
            return error_msg

    except Exception as e:
        return f"⚠️ 發生致命異常: {e}"

"""
# --- 測試調用範例 ---
if __name__ == "__main__":
    # 設定入參
    test_model = "QWEN_CHAT"
    #test_model = "DEEPSEEK_CHAT"
    test_query = "Chat in zh-HK. Tell me what is AGI, within 30 words."
    test_query = "在入境時管制方面，可否告知本會：1）以表列出過去5年（2021-22至2025-26年）與各個口岸管理及科技相關工作的開支預算及所涉及的人手編制；及2）在綱領（2）二零二六至二七年度需要特別留意的事項，入境處將會為延長深圳灣管制站的客運通關時間及香園圍邊境管制站的貨運通關時間至24小時作準備，相關工作的時間表及所涉及的開支預算與人手編制。"
    #test_query = "綱領提到2026-27 年度繼續推行私人興建資助出售房屋先導計劃（「樂建居 」），惟其中柴灣用地2024年流標後仍未重啟，另一幅東涌用地去年則交由房協發展資助出售房屋，就此，請問當局：1. 如何繼續推動「樂建居」計劃，會否向發展商提供誘因，鼓勵他們參建資助出售房屋？如有，詳情為何；如否，原因為何？2. 有否計劃於未來兩個財政年度，再度推出住宅用地予「樂建居」計劃，如有，詳情為何？"


    with open('topic_generation_prompt.md', 'r', encoding='utf-8') as f:
        topic_prompt = f.read()
    
    print("正在呼叫 API...")
    # 執行函數並獲取返回的 msg
    start = time.time()
    print(topic_prompt + test_query)
    result_msg = get_ai_response(test_model, topic_prompt + test_query)
    parsed_data = parse_llm_response(result_msg)
    end = time.time()
    
    print("\n✅ 最終回傳結果：")
    print(result_msg)
    print(parsed_data)
    print(f"API 呼叫完成，耗時 {end - start:.2f} 秒")
"""