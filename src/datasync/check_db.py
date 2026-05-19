from configuration import config
import pymysql

# 从 config 中获取数据库配置
db_config = config.MYSQL_CONFIG

try:
    # 连接数据库
    with pymysql.connect(**db_config) as conn:
        with conn.cursor(pymysql.cursors.DictCursor) as cursor:
            # 执行查询（这里查询前20条看看）
            sql = "SELECT * FROM entity_mapping ORDER BY RAND() LIMIT 25"
            cursor.execute(sql)
            results = cursor.fetchall()
            
            print(f"✅ 成功读取到 {len(results)} 条数据：")
            for row in results:
                print(row)
                
except Exception as e:
    print(f"❌ 数据库查询出错: {e}")