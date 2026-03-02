# 假设题目ID '75631' 的图片信息存储在某个数据库中
# 这里模拟查询题目是否有图片
# 实际应用中需要替换为真实的数据库查询逻辑

def check_image_exists(question_id):
    # 模拟数据库查询
    if question_id == "75631":
        return {"has_image": True, "image_description": "题目包含一张几何图形，展示了一个直角三角形ABC，其中角B为直角，边AB=3cm，边BC=4cm。"}
    else:
        return {"has_image": False}

result = check_image_exists("75631")
result