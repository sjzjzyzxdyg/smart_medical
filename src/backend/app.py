import uvicorn
# 异步运行Fast API
import asyncio
from fastapi import FastAPI,Request
from fastapi.responses import StreamingResponse
from starlette.staticfiles import StaticFiles
# starlette fastAPI底层框架
# 导入静态文件服务中间件，用于提供 HTML、CSS、JS 等静态资源
from starlette.responses import RedirectResponse
# 导入重定向响应类，用于将用户重定向到其他 URL
from starlette.middleware.sessions import SessionMiddleware
# 导入会话管理中间件，用于处理用户会话
from configuration import config
from chat_service import ChatService
from backend.schemas import Question,Answer

import logging
logging.basicConfig(format="%(asctime)s %(filename)s %(message)s",level=logging.INFO)

############
# 启动一个 Web 服务器（监听 http://0.0.0.0:8000）；
# 提供一个网页界面（通过 /static/index.html）；
# 接收用户在网页上输入的问题（通过 POST 请求到 /chat）；
# 调用一个 ChatService 来处理问题，并以“流式”方式返回回答（就像 ChatGPT 那样逐字输出）；
# 使用 会话（Session） 来记住同一个用户的多次对话历史
##########

# 创建 FastAPI 应用实例
app = FastAPI()

# 添加中间件
# 中间件是在请求到达路由处理函数之前、以及响应返回客户端之前执行的代码
# 会话管理中间件SessionMiddleware, 用于在请求之间通过加密签名的 Cookie 来维护会话（session）状态
app.add_middleware(
    SessionMiddleware,
    secret_key="test_key",  # 用于签名 Cookie
    max_age=3600,  # session 过期时间（秒）
    https_only=False,  # 开发时设为 False，生产建议 True
    same_site="lax"    # 安全策略
)

# 将静态文件目录挂载到 /static 路径下，使用配置中的 WEB_STATIC_DIR 目录
app.mount("/static", StaticFiles(directory=str(config.WEB_STATIC_DIR)), name="static")

# 创建 ChatService 类的实例，用于处理聊天逻辑
service = ChatService()


@app.get("/")
# 定义根路径的 GET 请求处理函数，将用户重定向到静态目录下的 index.html 文件
def read_root():
    return RedirectResponse("/static/index.html")

@app.post("/chat")
# 定义 /chat 路径的 POST 请求处理函数，接收 Question 类型的请求体和 Request 对象
def read_item(question: Question,request:Request):

    # 维护Session，使用Session来唯一标记维护，通过langchain agent来保存对话历史记录
    session = request.session
    # 获取当前请求的会话对象，用于维护对话历史

    # 用户首次输入时，没有session_id，需要生成session_id
    if "session_id" not in session:
        import uuid
        session["session_id"] = str(uuid.uuid4())
        # 检查会话中是否有 session_id，如果没有则生成一个新的 UID 作为会话标识
    current_session_id = session["session_id"]
    # print("当前 Session ID:", current_session_id)

    return StreamingResponse(service.chat(question.message,session_id=current_session_id), media_type="text/plain")
    # 调用聊天服务的 chat 方法，并将结果包装为流式响应返回给客户端，媒体类型设置为纯文本

if __name__ == '__main__':
    uvicorn.run(
        # reload=True 时不能直接传 app 对象，必须传字符串
        "app:app",  
        # app, #要运行的 ASGI 应用对象
        host='0.0.0.0', #绑定的主机地址，默认为 "127.0.0.1"；若设为 "0.0.0.0" 则允许外部访问
        port=8000, #绑定的端口号，默认为 8000
        reload=True, #是否启用自动重载（开发模式），修改代码后自动重启服务器
        )
