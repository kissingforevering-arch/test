import traceback
from flask import Flask, request, jsonify
from main_test import similrity_check

app = Flask(__name__)

# 解决跨域问题
@app.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
    response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
    return response

def safe_float(value, default=0.0):
    """安全地将各种类型转换为浮点数"""
    if value is None:
        return default
    if isinstance(value, dict):
        # 如果返回的是字典，尝试提取 score
        return safe_float(value.get('score', default), default)
    if isinstance(value, str):
        try:
            return float(value)
        except ValueError:
            return default
    try:
        return float(value)
    except (TypeError, ValueError):
        return default

@app.route('/api/check', methods=['POST', 'OPTIONS'])
def check_similarity():
    if request.method == 'OPTIONS':
        return '', 200

    data = request.get_json()
    text_a = data.get('textA', '')
    text_b = data.get('textB', '')

    if not text_a or not text_b:
        return jsonify({'error': '两段文本都不能为空'}), 400

    try:
        raw_result = similrity_check(text_a, text_b)
        
        # 【关键修复】对所有相似度字段进行安全的浮点转换
        raw_result['topic_similarity'] = safe_float(raw_result.get('topic_similarity'), 0.0)
        raw_result['subquestion_similarity'] = safe_float(raw_result.get('subquestion_similarity'), 0.0)
        raw_result['max_subquestion_similarity'] = safe_float(raw_result.get('max_subquestion_similarity'), 0.0)
        raw_result['context_keywords_similarity'] = safe_float(raw_result.get('context_keywords_similarity'), 0.0)

        # 确保列表字段不为空，防止前端 join 报错
        if raw_result.get('entities_A') is None:
            raw_result['entities_A'] = []
        if raw_result.get('entities_B') is None:
            raw_result['entities_B'] = []
        if raw_result.get('exact_matches') is None:
            raw_result['exact_matches'] = []
        if raw_result.get('fuzzy_matches') is None:
            raw_result['fuzzy_matches'] = []
        if raw_result.get('similarity_pairs') is None:
            raw_result['similarity_pairs'] = []

        return jsonify(raw_result)

    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': f'服务器内部错误: {str(e)}'}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)