from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from langchain_deepseek import ChatDeepSeek
from agent.schema import CypherCheckerResponse
from agent.prompts import cypher_checker_prompt
from datasync.entity_alignment import EntityAlignment
from configuration.dependency import neo4j_driver,neo4j_schema,embedding_model
from configuration.config import *
import logging
logger = logging.getLogger(__file__)


# 先把用户问题里的实体对齐到 Neo4j 图数据库中的真实实体，
# 再校验生成的 Cypher，最后执行查询

# 维护当前 Neo4j label 与实体对齐模块中 entity_schema 的映射
# EntityAlignment 使用的是 MySQL/Chroma 中的小写实体类型，例如 disease、symptom。
hybrid_store_list = {
    "Disease": "disease",
    "Symptom": "symptom",
    "Cause": "cause",
    "Drug": "drug",
    "Food": "food",
    "People": "people",
    "Check": "check",
}


# cypher_checker_llm 检查 Cypher 是否合法
# cypher_checker_llm = ChatDeepSeek(model="deepseek-chat").with_structured_output(CypherCheckerResponse)
cypher_checker_llm =  ChatOpenAI(
    api_key=LLM_API_KEY,
    base_url=LLM_API_BASE,
    model=LLM_MODEL
).with_structured_output(CypherCheckerResponse)

# 这是实体对齐器，来自 datasync.entity_alignment。
# 后面的 entity_alignment() 工具会调用它，把用户输入里的实体名转换成图数据库中更标准的实体名。
ea = EntityAlignment()

# neo4j数据库中检索   相似度搜索+关键字匹配（全局搜索）
def hybrid_search_query(query_text,full_text_index_name,vector_index_name,driver=neo4j_driver,top_k=1,alpha=0.5,threshold=0.5):
    # 查询文本转向量
    vector_list = embedding_model.embed_query(query_text)
    # driver.execute_query  neo4j查询执行方法
    res = driver.execute_query(
        # Cypher语句  向量相似度搜索+全文检索（关键词匹配） 总分合并
        query_="""
        CALL () {


    	CALL db.index.vector.queryNodes($vector_index_name, $top_k, $query_vector) 
    	YIELD node, score
    	WITH node, score LIMIT $top_k
    	return node, score*$alpha as score


    	UNION


    	CALL db.index.fulltext.queryNodes($fulltext_index_name, $query_text, {limit: $top_k})
    	YIELD node, score
    	WITH collect({node:node, score:score}) AS nodes, max(score) AS max_score
    	UNWIND nodes as n
    	RETURN n.node as node, n.score*(1 - $alpha) / max_score as score
    }
    WITH node, sum(score) AS score ORDER BY score DESC LIMIT $top_k
    RETURN node.`name` AS text, score, node {.*, `name`: Null, `name_embedding`: Null, id: Null } AS metadata
        """,
        # 把python变量的值放到字典里传过去
        parameters_={
            "vector_index_name": vector_index_name,
            "top_k": top_k,
            "query_vector": vector_list,
            "fulltext_index_name": full_text_index_name,
            "query_text": query_text,
            "alpha": alpha
        }
    # 结果通过 .records 获取，每条记录可按字段名取值
    ).records
    # 遍历每条record筛选, 构建一个text和score的列表
    return [{"text":record["text"], "score":record["score"]} for record in res if record["score"] > threshold]

# 实体对齐
def entity_alignment(entitys_to_alignment:list):
    """
    当需要将用户的查询问题当中的实体对齐到图数据库当中已有的实体时，可以使用当前工具
    :param entity_to_alignment_list:
    :return:
    """
    logger.info(f"开始调用工具：entity_alignment，对齐参数为：{entitys_to_alignment}")
    # entitys_to_alignment 是一个包含实体信息的列表，每个实体是一个字典，包含 'entity' 和 'label' 键
    for node in entitys_to_alignment:
        entity_schema = hybrid_store_list.get(node['label'])
        if entity_schema:
            res = ea(node['entity'], entity_schema)

            # results = hybrid_search_query(node['entity'],full_text_index_name=hybrid_store_list[node['label']][0],vector_index_name=hybrid_store_list[node['label']][1])
            if res:
                node['entity'] = res
    # finally返回对齐后的实体
    return entitys_to_alignment

# LLM检查该Cypher 查询的合法性
def check_syntax_error(cypher:str):
    """
    当需要检查cypher语句是否存在语句错误，或者是否不符合已有schema结构时使用
    当执行Cypher语句前，必须要使用该工具来进行检测Cypher语句的合法性
    """
    logger.info("开始调用工具：check_syntax_error")
    logger.info(f"当前需要校验的Cypher语句为:{cypher}")
    prompt = PromptTemplate.from_template(cypher_checker_prompt)
    chain = prompt | cypher_checker_llm
    res = chain.invoke(
        {
            # Neo4j 数据库结构的基本信息/元信息
            "neo4j_schema": neo4j_schema,
            # Cypher语句
            "cypher": cypher
        }
    )
    logger.info(f"Cypher语句LLM校验结果为:{res}")
    return res

# 使用已建立的 Neo4j 驱动（neo4j_driver）直接运行 Cypher 语句
# 使用参数化而非字符串是防止恶意输入来篡改查询逻辑（即“Cypher 注入攻击”）
def neo4j_query(cypher,params=None):
    """
    当需要从neo4j数据库查询数据时使用
    :param cypher:
    :param driver:
    :param params:
    :return:
    """
    logger.info("开始调用工具：neo4j_query")
    logger.info(f"当前调用的cypher为:{cypher},当前调用的params为：{params}",)
    if not params:
        params={}

    driver = globals()['neo4j_driver']
    result = driver.execute_query(cypher,parameters_=params)
    logger.info(f"当前调用cypher结果为:{result.records}")
    return result.records

if __name__ == '__main__':
    pass
