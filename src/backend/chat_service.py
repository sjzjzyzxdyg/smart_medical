# 工具调用结果的消息类型
from langchain_core.messages import ToolMessage # pyright: ignore[reportMissingImports]
from langchain_huggingface import HuggingFaceEmbeddings # type: ignore
# 用于连接和操作 Neo4j 图数据库
from langchain_neo4j import Neo4jGraph # type: ignore
# 用于指定向量+关键词混合搜索
# 导入 Neo4j 图 RAG 库中的搜索类型枚举
from agent import get_agent
from configuration import config
import logging
logger = logging.getLogger(__file__)


class ChatService:
    def __init__(self):
        # CPU运行
        self.embeddings = HuggingFaceEmbeddings(
            # 即本地的 bge-base-zh-v1.5
            model_name = str(config.EMBEDDING_MODEL_PATH),
            # model_kwargs = {"device": "cuda"}
            model_kwargs = {"device": "cpu"}
            ) # 需要下载带cuda版本的torch
        # 建立与 Neo4j 图数据库的连接，用于后续查询图结构（schema）或执行 Cypher 查询
        self.neo4j_store = Neo4jGraph(
            url=config.NEO4J_CONFIG["uri"],
            username=config.NEO4J_CONFIG["auth"][0],
            password=config.NEO4J_CONFIG["auth"][1],
            database="neo4j"
        )
        # 让 agent 获取 schema中的结构信息。
        # 这样 agent 在回答问题时能理解数据库结构，并生成相应查询或调用工具。
        self.agent = get_agent(self.neo4j_store.get_schema)
        
    # 聊天入口  用户输入的问题，会话ID（用于区分不同用户或不同对话上下文）
    def chat(self,user_query,session_id):
        """
        聊天入口，根据配置决定是否流式输出
        :param user_query:
        :param session_id:
        :return:
        """
        # 配置，这个 thread_id 通常用于 LangGraph/LangChain 的多轮对话记忆。
        # 相同 session_id 的对话会被认为属于同一个线程。
        agent_config = {"configurable":{"thread_id":session_id}}
        # 流式输出
        if config.AGENT_STREAM_OUTPUT:
            for content_tuple in  self.agent.stream({"messages":[("user",user_query)]},config=agent_config,stream_mode="messages"):
                if isinstance(content_tuple[0],ToolMessage) or content_tuple[0].content == "":
                    continue
                yield content_tuple[0].content
        # 非流式输出
        else:
            result = self.agent.invoke({"messages":[("user",user_query)]},config=agent_config)
            yield result["messages"][-1].content


if __name__ == '__main__':
    pass
