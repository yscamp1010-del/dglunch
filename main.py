import streamlit as st
import random

# 1. 웹 페이지 기본 설정
st.set_page_config(
    page_title="두근두근 급식실",
    page_icon="🍱",
    layout="centered"
)

# 2. 앱 제목 및 안내 문구
st.title("🍱 두근두근 급식실")
st.subheader("📅 12월 3일(목) 점심 메뉴")
st.write("가장 먹고 싶은 메뉴에 하트를 눌러주세요! 1등 메뉴에는 👑 왕관이 씌워집니다.")
st.divider()

# 3. 메뉴 목록 정의
menu_list = [
    "친환경잡곡밥",
    "꿀호떡",
    "설렁탕",
    "고등어무조림",
    "시금치나물",
    "미트볼데리야끼볶음",
    "배추김치"
]

# 4. 세션 상태(st.session_state) 초기화: 투표 수 유지용
for menu in menu_list:
    state_key = f"heart_{menu}"
    if state_key not in st.session_state:
        st.session_state[state_key] = 0

# 5. 현재 가장 많은 하트를 받은 표 수 계산
max_votes = max(st.session_state[f"heart_{menu}"] for menu in menu_list)

# 6. 메뉴 목록 출력 및 하트 버튼
st.markdown("### 📋 오늘의 메뉴 투표소")

for menu in menu_list:
    state_key = f"heart_{menu}"
    current_hearts = st.session_state[state_key]
    
    # 1표 이상이면서 최다 득표 메뉴라면 이름 옆에 왕관(👑) 붙이기
    if current_hearts > 0 and current_hearts == max_votes:
        display_name = f"👑 {menu}"
    else:
        display_name = f"🍽️ {menu}"

    # 화면을 좌우로 분할 (메뉴 이름 / 하트 버튼)
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.markdown(f"#### {display_name}")
        
    with col2:
        # 버튼에 하트 개수 표시
        if st.button(f"❤️ {current_hearts}", key=f"btn_{menu}"):
            st.session_state[state_key] += 1
            st.rerun()  # 즉시 다시 실행하여 왕관 및 숫자 갱신

st.divider()

# 7. 🎮 보너스 미니게임: 오늘의 급식 초성 퀴즈!
st.markdown("### 🎮 급식 미니게임: 초성 퀴즈를 풀어라!")
st.write("오늘 메뉴 중 하나의 초성이 출제됩니다. 어떤 메뉴인지 맞혀보세요!")

# 퀴즈용 초성 딕셔너리 (문제: 정답)
quiz_data = {
    "ㅊㅎㄱㅈㄱㅂ": "친환경잡곡밥",
    "ㄲㅎㄸ": "꿀호떡",
    "ㅅㄹㅌ": "설렁탕",
    "ㄱㄷㅇㅁㅈㄹ": "고등어무조림",
    "ㅅㄱㅊㄴㅁ": "시금치나물",
    "ㅁㅌㅂㄷㄹㅇㄲㅂㅇ": "미트볼데리야끼볶음",
    "ㅂㅊㄱㅊ": "배추김치"
}

# 퀴즈 문제가 처음이거나 새로고침될 때 고정해두기 위한 세션 설정
if "current_quiz_hint" not in st.session_state:
    st.session_state["current_quiz_hint"] = random.choice(list(quiz_data.keys()))

quiz_hint = st.session_state["current_quiz_hint"]
correct_answer = quiz_data[quiz_hint]

st.info(f"💡 문제: **{quiz_hint}** (띄어쓰기 없이 입력하세요)")

# 사용자 답안 입력창
user_answer = st.text_input("정답을 입력하세요:", key="quiz_input")

col_game1, col_game2 = st.columns([1, 1])

with col_game1:
    if st.button("정답 확인하기"):
        # 입력값의 앞뒤 공백을 없애고 비교
        if user_answer.strip() == correct_answer:
            st.success(f"정답입니다! 🎉 정답은 **{correct_answer}** 맛점하세요!")
            st.balloons()  # 정답 맞힐 때 풍선 애니메이션 효과
        else:
            st.error("아쉬워요! 다시 한 번 생각해보세요. 🤔")

with col_game2:
    if st.button("다른 문제 풀기 🔄"):
        st.session_state["current_quiz_hint"] = random.choice(list(quiz_data.keys()))
        st.rerun()
