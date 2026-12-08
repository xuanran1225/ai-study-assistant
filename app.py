import streamlit as st
from openai import OpenAI
import os

st.set_page_config(page_title="AI复习助手", page_icon="📚")
st.title("📚 AI专业课复习助手")
st.markdown("输入一个知识点，AI帮你生成复习提纲和例题")

# ---------- API Key：环境变量优先，侧边栏可覆盖 ----------
env_key = os.environ.get("DEEPSEEK_API_KEY", "")
with st.sidebar:
    st.header("⚙️ 配置")
    api_key = st.text_input(
        "DeepSeek API Key",
        type="password",
        value=env_key,
        help="已优先读取环境变量 DEEPSEEK_API_KEY；此处可临时覆盖。",
    )
    if not env_key:
        st.caption("💡 部署时建议配置环境变量 `DEEPSEEK_API_KEY`")

# ---------- 学科与知识点 ----------
EXAMPLES = {
    "机器学习": "过拟合",
    "高等数学": "洛必达法则",
    "大学英语": "虚拟语气",
    "数据结构": "二叉搜索树",
    "自定义": "输入你想复习的知识点",
}

subject = st.selectbox("选择学科", list(EXAMPLES.keys()))

custom_subject = ""
if subject == "自定义":
    custom_subject = st.text_input("自定义学科名称", placeholder="比如：操作系统")
    actual_subject = custom_subject.strip() or "专业课"
else:
    actual_subject = subject

topic = st.text_input(
    f"输入{actual_subject}的知识点",
    placeholder=f"比如：{EXAMPLES[subject]}",
)

# ---------- 生成逻辑 ----------
if st.button("生成复习资料", type="primary"):
    if not api_key:
        st.error("请先配置 DEEPSEEK_API_KEY 环境变量，或在左侧填写 API Key。")
    elif not topic.strip():
        st.warning("请输入一个知识点。")
    else:
        client = OpenAI(api_key=api_key, base_url="https://api.deepseek.com")
        system_prompt = (
            f"你是一个专业的{actual_subject}课程助教。"
            "请针对用户输入的知识点，生成："
            "1. 核心概念解释\n2. 重点难点\n3. 一道例题及答案。\n"
            "用中文回答，条理清晰，使用 Markdown 排版。"
        )
        try:
            with st.spinner("AI 正在生成..."):
                stream = client.chat.completions.create(
                    model="deepseek-chat",
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": topic},
                    ],
                    stream=True,
                )
                placeholder = st.empty()
                full_text = ""
                for chunk in stream:
                    delta = chunk.choices[0].delta.content or ""
                    full_text += delta
                    placeholder.markdown(full_text + "▌")
                placeholder.markdown(full_text)

            st.markdown("---")
            st.download_button(
                "📥 下载为 Markdown",
                data=full_text,
                file_name=f"{actual_subject}_{topic[:20]}.md",
                mime="text/markdown",
            )
        except Exception as e:
            msg = str(e)
            if "401" in msg or "authentication" in msg.lower():
                st.error("API Key 无效，请检查后重试。")
            elif "429" in msg or "rate" in msg.lower():
                st.error("请求过于频繁或额度不足，请稍后再试。")
            elif "timeout" in msg.lower():
                st.error("请求超时，请检查网络后重试。")
            else:
                st.error(f"出错了：{msg}")
