"""
RAG 文档问答助手
从本地资料库中检索最相关的内容，交给大模型生成答案。
"""

import requests

# ===== 配置区 =====
# 把下面的占位符替换成你自己的智谱 API Key（bigmodel.cn 免费申请）
# 警告：提交到 GitHub 前，请确保这里不是真实 Key！
api_key = "在这里粘贴你的Key"

url = "https://open.bigmodel.cn/api/paas/v4/chat/completions"

# 本地知识库：实际项目中这里会换成数据库或文档文件
docs = [
    "Python 是一种编程语言，语法简单，适合新手入门。",
    "Git 是版本控制工具，用来备份代码、做作品集。",
    "API 是程序上网取数据的窗口，用 requests 发请求。",
    "RAG 是检索增强生成，先从资料里找相关内容，再让 AI 根据资料回答。",
]

question = input("问个问题: ")

# ===== 第1步：拆字 =====
chars = []
for ch in question:
    if ch != " ":
        chars.append(ch)

# ===== 第2步：检索，挑出最相关的资料（擂主法）=====
best_score = 0
best_doc = ""
for doc in docs:
    score = 0
    for ch in chars:
        if ch.lower() in doc.lower():
            score = score + 1
    if score > best_score:
        best_score = score
        best_doc = doc

print("检索到的资料:", best_doc)

# ===== 第3步：拼提示词 =====
prompt = f"""资料如下：
{best_doc}

问题：{question}

要求：只根据上面的资料回答问题，不要编造资料里没有的内容。
如果资料里找不到答案，就回答"资料中没有相关信息"。"""

# ===== 第4步：调用大模型 API =====
headers = {
    "Authorization": "Bearer " + api_key,
    "Content-Type": "application/json"
}

data = {
    "model": "glm-4.7-flash",
    "messages": [
        {"role": "user", "content": prompt}
    ]
}

r = requests.post(url, headers=headers, json=data, timeout=60)

# ===== 第5步：显示答案 =====
if r.status_code == 200:
    result = r.json()
    print("AI 回答:", result["choices"][0]["message"]["content"])
else:
    print("失败:", r.status_code, r.text)
