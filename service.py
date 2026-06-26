from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn

# 从你上传的 main_test 文件中导入核心函数
from main_test import similrity_check

app = FastAPI(title="Similarity Check API")

# 配置跨域资源共享 (CORS)
# 这非常重要，因为你的本地 HTML 文件和后端运行在不同的端口上
# 加上这段跨域配置，允许所有来源访问你的接口
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 允许所有人访问
    allow_credentials=True,
    allow_methods=["*"],  # 允许所有方法 (POST, GET 等)
    allow_headers=["*"],  # 允许所有请求头
)

# 定义前端传过来的数据格式
class SimilarityRequest(BaseModel):
    query_a: str
    query_b: str

@app.post("/api/check_similarity")
async def api_similarity_check(request: SimilarityRequest):
    try:
        # 调用你写好的函数
        result = similrity_check(request.query_a, request.query_b)
        
        # ⚠️ 注意：根据你的 main_test.py 打印日志，topic_similarity 似乎是一个字典
        # 例如：topic_similarity.get('score', 0.0)
        # 如果你想让前端接收到一个 float（如你之前所要求），我们需要在这里处理一下
        if isinstance(result.get("topic_similarity"), dict):
             result["topic_similarity"] = result["topic_similarity"].get("score", 0.0)
             
        return result
        
    except Exception as e:
        # 如果你的内部函数报错，返回 500 错误和具体信息给前端
        print(f"Error executing similarity check: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    # 启动服务器，运行在本地的 8000 端口
    print("Starting backend server at http://localhost:8000")
    uvicorn.run(app, host="192.168.12.116", port=8000)