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
st.caption("※ 하트 수가 같을 경우, 먼저 해당 하트 수에 도달한 메뉴가 왕관을 차지합니다!")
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

# 4. 세션 상태(st.session_state) 초기화
# 전체 클릭 순서를 추적하기 위한 전역 카운터
if "global_click_order" not in st.session_state:
    st.session_state["global_click_order"] = 0

for menu in menu_list:
    heart_key = f"heart_{menu}"
    order_key = f"order_{menu}"
    
    # 각 메뉴의 하트 수 초기화
    if heart_key not in st.session_state:
        st.session_state[heart_key] = 0
        
    # 각 메뉴가 마지막으로 클릭된 순서 (초기값은 아주 큰 수로 설정하여 비교에서 밀리도록 함)
    if order_key not in st.session_state:
        st.session_state[order_key] = float('inf')

# 5. 👑 단독 1등 메뉴 결정 로직 (동점 시 먼저 클릭된 메뉴 우선)
# 정렬 기준: 
# 1순위: 하트 수 내림차순 (-하트 수) -> 하트 많은 순서
# 2순위: 클릭 도달 순서 오름차순 (order) -> 먼저 도달한 순서
best_menu = min(
    menu_list, 
    key=lambda m: (-st.session_state[f"heart_{m}"], st.session_state[f"order_{m}"])
)

# 1등 메뉴의 하트 수 확인 (최소 1표 이상이어야 왕관 수여)
top_hearts = st.session_state[f"heart_{best_menu}"]

# 6. 메뉴 목록 출력 및 하트 버튼
st.markdown("### 📋 오늘의 메뉴 투표소")

for menu in menu_list:
    heart_key = f"heart_{menu}"
    order_key = f"order_{menu}"
    current_hearts = st.session_state[heart_key]
    
    # 1표 이상이고, 동점자 중에서도 가장 먼저 달성한 '단독 1등'인 경우에만 왕관 표시
    if current_hearts > 0 and menu == best_menu:
        display_name = f"👑 {menu}"
    else:
        display_name = f"🍽️ {menu}"

    # 화면 분할 (메뉴 이름 / 하트 버튼)
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.markdown(f"#### {display_name}")
        
    with col2:
        # 버튼 클릭 시: 하트 수 증가 + 전체 순번 기록
        if st.button(f"❤️ {current_hearts}", key=f"btn_{menu}"):
            st.session_state["global_click_order"] += 1
            st.session_state[heart_key] += 1
            st.session_state[order_key] = st.session_state["global_click_order"]
            st.rerun()

    st.write("")  # 간격 추가

st.divider()

# 7. 🎮 보너스 미니게임: 오늘의 급식 초성 퀴즈!
st.markdown("### 🎮 급식 미니게임: 초성 퀴즈를 풀어라!")
st.write("오늘 메뉴 중 하나의 초성이 출제됩니다. 어떤 메뉴인지 맞혀보세요!")

quiz_data = {
    "ㅊㅎㄱㅈㄱㅂ": "친환경잡곡밥",
    "ㄲㅎㄸ": "꿀호떡",
    "ㅅㄹㅌ": "설렁탕",
    "ㄱㄷㅇㅁㅈㄹ": "고등어무조림",
    "ㅅㄱㅊㄴㅁ": "시금치나물",
    "ㅁㅌㅂㄷㄹㅇㄲㅂㅇ": "미트볼데리야끼볶음",
    "ㅂㅊㄱㅊ": "배추김치"
}

# 퀴즈 문제 고정 세션
if "current_quiz_hint" not in st.session_state:
    st.session_state["current_quiz_hint"] = random.choice(list(quiz_data.keys()))

quiz_hint = st.session_state["current_quiz_hint"]
correct_answer = quiz_data[quiz_hint]

st.info(f"💡 문제: **{quiz_hint}** (띄어쓰기 없이 입력하세요)")

user_answer = st.text_input("정답을 입력하세요:", key="quiz_input")

col_game1, col_game2 = st.columns([1, 1])

with col_game1:
    if st.button("정답 확인하기"):
        if user_answer.strip() == correct_answer:
            st.success(f"정답입니다! 🎉 맛있는 **{correct_answer}** 완성!")
            st.balloons()
        else:
            st.error("아쉬워요! 다시 한 번 생각해보세요. 🤔")

with col_game2:
    if st.button("다른 문제 풀기 🔄"):
        st.session_state["current_quiz_hint"] = random.choice(list(quiz_data.keys()))
        st.rerun()
