import streamlit as st
import requests
import uuid
import time

# 페이지 설정
st.set_page_config(
    page_title="N8N 챗봇",
    page_icon="💬",
    layout="wide"
)

# N8N 웹훅 URL
N8N_WEBHOOK_URL = "https://oseongmin.app.n8n.cloud/webhook-test/72ede4b7-2501-4952-88d8-ec7ade349d8e"

# 세션 상태 초기화
if "messages" not in st.session_state:
    st.session_state.messages = []
    
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

# N8N 웹훅 호출 함수
def call_n8n_webhook(user_input: str, session_id: str) -> str:
    """N8N 웹훅을 호출하여 응답을 받아옵니다."""
    try:
        params = {
            "chatInput": user_input,
            "sessionId": session_id
        }
        response = requests.get(N8N_WEBHOOK_URL, params=params, timeout=60)
        response.raise_for_status()
        result = response.json()
        return result.get("output", "응답을 받을 수 없습니다.")
    except requests.exceptions.RequestException as e:
        return f"오류가 발생했습니다: {str(e)}"
    except Exception as e:
        return f"예상치 못한 오류가 발생했습니다: {str(e)}"

# 스트리밍 텍스트 생성기
def stream_text(text: str):
    """텍스트를 스트리밍 형식으로 생성합니다."""
    words = text.split()
    for i, word in enumerate(words):
        if i == 0:
            yield word
        else:
            yield " " + word
        time.sleep(0.02)  # 각 단어 사이 약간의 지연

# 제목 및 설명
st.title("💬 N8N 챗봇")
st.markdown("---")

# 사이드바에 세션 정보 표시
with st.sidebar:
    st.header("세션 정보")
    st.text(f"세션 ID: {st.session_state.session_id[:8]}...")
    
    if st.button("🔄 새 세션 시작"):
        st.session_state.messages = []
        st.session_state.session_id = str(uuid.uuid4())
        st.rerun()
    
    st.markdown("---")
    st.markdown("### 채팅 히스토리")
    st.info(f"총 {len(st.session_state.messages)}개의 메시지")

# 채팅 메시지 표시
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 사용자 입력 처리
if prompt := st.chat_input("메시지를 입력하세요..."):
    # 사용자 메시지를 채팅에 추가
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # 챗봇 응답 생성
    with st.chat_message("assistant"):
        # 응답 받기
        response = call_n8n_webhook(prompt, st.session_state.session_id)
        
        # 스트리밍 형식으로 표시
        message_placeholder = st.empty()
        full_response = ""
        
        for chunk in stream_text(response):
            full_response += chunk
            message_placeholder.markdown(full_response + "▌")
        
        # 최종 응답 표시 (커서 제거)
        message_placeholder.markdown(full_response)
    
    # 챗봇 응답을 채팅에 추가
    st.session_state.messages.append({"role": "assistant", "content": full_response})

# 채팅이 비어있을 때 환영 메시지 표시
if len(st.session_state.messages) == 0:
    st.info("👋 안녕하세요! 질문을 입력해주세요.")

