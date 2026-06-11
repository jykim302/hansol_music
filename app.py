import streamlit as st
import google.generativeai as genai

st.set_page_config(
    page_title="노래 추천 챗봇",
    page_icon="🎵",
    layout="centered"
)

st.title("🎵 노래 추천 챗봇")
st.caption("Gemini Flash 2.5 기반 음악 추천 서비스")

# Sidebar: API key input
with st.sidebar:
    st.header("⚙️ 설정")
    api_key = st.text_input(
        "Gemini API Key",
        type="password",
        placeholder="AIza...",
        help="Google AI Studio에서 발급받은 API 키를 입력하세요."
    )
    st.markdown("---")
    st.markdown("**사용 예시**")
    st.markdown("- 신나는 드라이브 노래 추천해줘")
    st.markdown("- 비 오는 날 듣기 좋은 곡")
    st.markdown("- BTS 스타일 K-pop 추천")
    st.markdown("- 집중력 높이는 음악")
    st.markdown("- 이별 후 위로가 되는 노래")

    if st.button("대화 초기화", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

SYSTEM_PROMPT = """당신은 음악 전문가이자 친근한 노래 추천 챗봇입니다.
사용자의 기분, 상황, 취향에 맞는 노래를 추천해주세요.

추천 시 다음 형식을 따르세요:
- 곡명과 아티스트명을 명확히 표기
- 왜 이 곡을 추천하는지 간단히 설명
- 한 번에 3~5곡을 추천
- 다양한 장르와 시대를 고려하여 추천
- 한국 음악과 해외 음악을 적절히 섞어서 추천

사용자가 특정 장르나 아티스트를 선호한다면 그에 맞게 추천을 조정하세요.
대화는 친근하고 자연스럽게 이어가세요."""

# Init chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Chat input
user_input = st.chat_input("어떤 노래를 찾고 계신가요? 기분이나 상황을 알려주세요 🎶")

if user_input:
    if not api_key:
        st.error("왼쪽 사이드바에 Gemini API Key를 먼저 입력해주세요.")
        st.stop()

    # Show user message
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    # Call Gemini
    with st.chat_message("assistant"):
        with st.spinner("노래를 찾고 있어요... 🎵"):
            try:
                genai.configure(api_key=api_key)
                model = genai.GenerativeModel(
                    model_name="gemini-2.5-flash",
                    system_instruction=SYSTEM_PROMPT
                )

                # Build conversation history for Gemini
                history = []
                for msg in st.session_state.messages[:-1]:  # exclude latest user msg
                    role = "user" if msg["role"] == "user" else "model"
                    history.append({"role": role, "parts": [msg["content"]]})

                chat = model.start_chat(history=history)
                response = chat.send_message(user_input)
                reply = response.text

                st.markdown(reply)
                st.session_state.messages.append({"role": "assistant", "content": reply})

            except Exception as e:
                err = str(e)
                if "API_KEY_INVALID" in err or "API key not valid" in err:
                    st.error("API 키가 유효하지 않습니다. 다시 확인해주세요.")
                else:
                    st.error(f"오류가 발생했습니다: {err}")
