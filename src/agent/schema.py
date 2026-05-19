from typing import Dict
# BaseModel 是用来把“普通数据”变成“有类型、有校验、可序列化的数据对象”的基础类，
# 特别适合后端 API 和 Agent 之间传递结构化数据
from pydantic import BaseModel,Field # type: ignore

# StructuredOutputSchema
class CypherCheckerResponse(BaseModel):
    is_legal:bool=Field(description="当前语句是否为合法语句，如果是，则返回True, 否则返回False")
    error_msg:str=Field(description="如果is_legal为False,返回具体错误信息，否则返回空字符串")
    solve_method:str=Field(description="如果is_legal为False,返回解决方法，否则返回空字符串")
    original_cypher:str=Field(description="原始输入的Cypher语句")


# ToolsSchema
# 在 Agent 每次执行节点（node）前后保存当前图的状态（包括消息历史、中间变量等）
# 支持从某个检查点恢复执行（例如服务重启后继续对话）
class CheckSyntaxError(BaseModel):
    cypher:str =Field(description="需要检测是否合法的cypher语句")

# 执行 Neo4j 查询工具的参数 schema
class Neo4jQueryParams(BaseModel):
    cypher:str = Field(description="需要执行的Cypher查询语句")
    params:dict[str,str]=Field(
        default=None,
        description="cypher查询语句当中的参数，字典形式。没有参数，使用默认值{}")

# 管理实体对齐操作的数据结构
# 在__init函数中，将实体对齐操作的数据结构初始化为一个空列表
class EntityAlignmentList(BaseModel):
    entitys_to_alignment:list[Dict[str,str]] = Field(description="当前所需要对齐的所有实体的列表，每个需要对齐的实体为一个字典，key包含entity和label，entity为需要对齐的实体，label为实体对应的在知识图谱当中的label名称")