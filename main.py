import streamlit as st
import random

# 1. 웹 페이지 기본 설정
st.set_page_config(
    page_title="두근두근 급식실",
    page_icon="🍱",
    layout="centered"
)

# 2. 으스스한 밤의 무덤 배경 & 10초 미활동 시 무서운 사람 출몰 스타일(CSS)
st.markdown("""
<style>
/* 10초 카운트다운 게이지 바 스타일 */
.timer-container {
    width: 100%;
    background-color: #2b2b2b;
    border-radius: 6px;
    height: 10px;
    margin-bottom: 20px;
    overflow: hidden;
}
.timer-bar {
    height: 100%;
    width: 100%;
    background: linear-gradient(90deg, #ff4b4b, #8b0000);
    animation: countdown 10s linear forwards;
}
@keyframes countdown {
    from { width: 100%; }
    to { width: 0%; }
}

/* 10초 동안 투표가 없을 때 서서히/갑자기 나타나는 묘지 오버레이 */
@keyframes summonGhost {
    0%, 99.5% {
        opacity: 0;
        visibility: hidden;
        pointer-events: none;
    }
    100% {
        opacity: 1;
        visibility: visible;
        pointer-events: all;
    }
}

/* 밤의 무덤 배경 오버레이 */
.graveyard-overlay {
    position: fixed;
    top: 0;
    left: 0;
    width: 100vw;
    height: 100vh;
    z-index: 999999;
    /* 어두운 밤안개 낀 묘지 배경 이미지 */
    background: radial-gradient(circle, rgba(10, 0, 0, 0.75) 0%, rgba(0, 0, 0, 0.95) 100%),
                url('https://images.unsplash.com/photo-1509198397868-475647b2a1e5?auto=format&fit=crop&w=1600&q=80') center/cover no-repeat;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    text-align: center;
    animation: summonGhost 10s forwards;
    cursor: pointer;
}

/* 무서운 사람/귀신 흔들림 애니메이션 */
.spooky-entity {
    animation: spookyJitter 0.3s infinite alternate;
}
@keyframes spookyJitter {
    0% { transform: scale(1) translate(-3px, 2px) rotate(-2deg); filter: drop-shadow(0 0 20px #ff0000); }
    100% { transform: scale(1.1) translate(3px, -2px) rotate(2deg); filter: drop-shadow(0 0 60px #ff0000); }
}
</style>

<!-- 10초 후 출몰하는 무덤 배경과 무서운 인물 (화면 아무 곳이나 클릭하면 닫힘) -->
<div class="graveyard-overlay" onclick="this.style.display='none';">
    <div class="spooky-entity">
        <img src="https://images.unsplash.com/photo-1509248961158-e54f6934749c?auto=format&fit=crop&w=400&q=80" 
             style="width: 200px; height: 200px; object-fit: cover; border-radius: 50%; border: 4px solid #ff1a1a;"
             onerror="this.style.display='none';">
        <div style="font-size: 100px; text-shadow: 0 0 30px red;">🧟‍♂️💀</div>
    </div>
    <h1 style="color: #ff1a1a; font-size: 38px; font-weight: 900; text-shadow: 0 0 15px black; margin-top: 10px;">
        "왜... 10초 동안 투표를 안 하지...?"
    </h1>
    <p style="color: #f0f0f0; font-size: 19px; text-shadow: 0 0 8px black; line-height: 1.5;">
        음산한 밤의 묘지에서 굶주린 귀신이 깨어났습니다!<br>
        <span style="color: #ff7777; font-size: 15px;">(화면을 클릭하거나 아래 투표 버튼을 누르면 사라집니다!)</span>
    </p>
</div>
""", unsafe_allow_html=True)

# 3. 앱 제목 및 상단 경고 게이지 표시
st.title("🍱 두근두근 급식실")
st.subheader("📅 12월 3일(목) 점심 메뉴")
st.write("가장 먹고 싶은 메뉴에 하트를 눌러주세요! 1등 메뉴에는 👑 왕관이 씌워집니다.")

# 10초 타이머 경고 바
st.caption("⚠️ **경고:** 10초 동안 투표를 하지 않으면 음산한 밤의 묘지에서 무서운 존재가 나타납니다!")
st.markdown("""
<div class="timer-container">
    <div class="timer-bar"></div>
</div>
""", unsafe_allow_html=True)

# 4. 메뉴 목록 정의
menu_list = [
    "친환경잡곡밥",
    "꿀호떡",
    "설렁탕",
    "고등어무조림",
    "시금치나물",
    "미트볼데리야끼볶음",
    "배추김치"
]

# 5. 세션 상태(st.session_state) 초기화: 투표 수 및 클릭 순번 기록
if "global_click_order" not in st.session_state:
    st.session_state["global_click_order"] = 0

for menu in menu_list:
    heart_key = f"heart_{menu}"
    order_key = f"order_{menu}"
    
    if heart_key not in st.session_state:
        st.session_state[heart_key] = 0
    if order_key not in st.session_state:
        st.session_state[order_key] = float('inf')  # 초기값: 순번에서 가장 뒤로 밀리도록 무한대 설정

# 6. 👑 단독 1등 메뉴 판별 알고리즘 (동점 시 먼저 클릭된 메뉴만 선정)
# 1순위: 하트 수 내림차순 (-하트 수)
# 2순위: 먼저 달성한 클릭 순번 오름차순 (order)
best_menu = min(
    menu_list, 
    key=lambda m: (-st.session_state[f"heart_{m}"], st.session_state[f"order_{m}"])
)
top_hearts = st.session_state[f"heart_{best_menu}"]

# 7. 메뉴 목록 출력 및 하트 버튼
st.markdown("### 📋 오늘의 메뉴 투표소")

for menu in menu_list:
    heart_key = f"heart_{menu}"
    order_key = f"order_{menu}"
    current_hearts = st.session_state[heart_key]
    
    # 1표 이상이고, 동점자 중 가장 먼저 도달한 단독 1등에게만 👑 표시
    if current_hearts > 0 and menu == best_menu:
        display_name = f"👑 {menu}"
    else:
        display_name = f"🍽️ {menu}"

    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.markdown(f"#### {display_name}")
        
    with col2:
        # 버튼을 누르면: 순번 증가 + 하트 수 증가 + 10초 타이머 자동 리셋!
        if st.button(f"❤️ {current_hearts}", key=f"btn_{menu}"):
            st.session_state["global_click_order"] += 1
            st.session_state[heart_key] += 1
            st.session_state[order_key] = st.session_state["global_click_order"]
            st.rerun()

    st.write("")  # 간격 띄우기

st.divider()

# 8. 🎮 보너스 미니게임: 초성 퀴즈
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
            st.success(f"정답입니다! 🎉 맛있는 **{correct_answer}** 획득!")
            st.balloons()
        else:
            st.error("아쉬워요! 다시 한 번 맞춰보세요. 🤔")

with col_game2:
    if st.button("다른 문제 풀기 🔄"):
        st.session_state["current_quiz_hint"] = random.choice(list(quiz_data.keys()))
        st.rerun()
