import streamlit as st
import random

# 1. 웹 페이지 기본 설정
st.set_page_config(
    page_title="두근두근 급식실",
    page_icon="🍱",
    layout="centered"
)

# 2. 10초 타이머, 공포 배경음, 묘지 배경 오버레이 및 탈출 퀴즈 시스템 (HTML + CSS + JS)
spooky_system_html = """
<style>
/* 상단 10초 카운트다운 타이머 게이지 */
.timer-container {
    width: 100%;
    background-color: #2b2b2b;
    border-radius: 6px;
    height: 10px;
    margin-bottom: 20px;
    overflow: hidden;
}
#timer-bar {
    height: 100%;
    width: 100%;
    background: linear-gradient(90deg, #ff4b4b, #8b0000);
    transition: width 0.1s linear;
}

/* 밤의 무덤 배경 오버레이 (초기에는 숨김) */
#graveyard-overlay {
    display: none;
    position: fixed;
    top: 0;
    left: 0;
    width: 100vw;
    height: 100vh;
    z-index: 999999;
    background: radial-gradient(circle, rgba(15, 0, 0, 0.8) 0%, rgba(0, 0, 0, 0.98) 100%),
                url('https://images.unsplash.com/photo-1509198397868-475647b2a1e5?auto=format&fit=crop&w=1600&q=80') center/cover no-repeat;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    text-align: center;
    color: #fff;
    padding: 20px;
    box-sizing: border-box;
}

/* 귀신 흔들림 애니메이션 */
.ghost-figure {
    font-size: 85px;
    animation: spookyJitter 0.25s infinite alternate;
}
@keyframes spookyJitter {
    0% { transform: scale(1) translate(-4px, 3px) rotate(-3deg); filter: drop-shadow(0 0 25px #ff0000); }
    100% { transform: scale(1.15) translate(4px, -3px) rotate(3deg); filter: drop-shadow(0 0 60px #ff0000); }
}

/* 퀴즈 박스 스타일 */
.quiz-box {
    background: rgba(0, 0, 0, 0.85);
    border: 2px solid #ff3333;
    border-radius: 12px;
    padding: 22px;
    max-width: 450px;
    width: 90%;
    margin-top: 15px;
    box-shadow: 0 0 30px rgba(255, 0, 0, 0.4);
}

.quiz-input {
    width: 75%;
    padding: 10px;
    font-size: 16px;
    border-radius: 6px;
    border: 1px solid #777;
    margin-bottom: 12px;
    text-align: center;
    color: #222;
}

.action-btn {
    padding: 10px 18px;
    font-size: 16px;
    font-weight: bold;
    border: none;
    border-radius: 6px;
    cursor: pointer;
    background-color: #ff3333;
    color: white;
    transition: background 0.2s;
}
.action-btn:hover {
    background-color: #cc0000;
}

/* 퀴즈를 맞히면 나타나는 성불/탈출 버튼 */
#escape-btn {
    display: none;
    margin-top: 18px;
    padding: 14px 24px;
    font-size: 18px;
    font-weight: bold;
    background: linear-gradient(45deg, #00b09b, #96c93d);
    color: white;
    border: none;
    border-radius: 8px;
    cursor: pointer;
    box-shadow: 0 0 20px #00ffcc;
    animation: pulse 1s infinite alternate;
}
@keyframes pulse {
    0% { transform: scale(1); }
    100% { transform: scale(1.06); }
}
</style>

<!-- 공포 묘지 오버레이 화면 -->
<div id="graveyard-overlay">
    <div class="ghost-figure">🧟‍♂️👻</div>
    <h1 style="color: #ff2222; font-size: 32px; font-weight: 900; margin: 10px 0; text-shadow: 0 0 15px black;">
        "10초 동안 투표를 멈추다니... 굶주린 귀신이 깨어났다!"
    </h1>
    <p style="color: #ddd; font-size: 16px; margin-bottom: 10px;">
        귀신의 저주를 풀고 탈출하려면 수수께끼를 맞혀야 합니다.
    </p>

    <!-- 유령의 퀴즈 박스 -->
    <div class="quiz-box">
        <p style="color: #ffcc00; font-size: 17px; font-weight: bold; margin-bottom: 10px;">
            📜 [유령의 수수께끼]<br>
            "오늘 점심 메뉴 중 달콤한 꿀이 가득 들어있는 간식의 이름은?"<br>
            <span style="font-size: 13px; color: #bbb;">(초성 힌트: ㄲㅎㄸ)</span>
        </p>
        <input type="text" id="ghost-input" class="quiz-input" placeholder="정답을 입력하세요">
        <br>
        <button class="action-btn" onclick="checkGhostAnswer()">수수께끼 풀기</button>
        <div id="quiz-feedback" style="margin-top: 10px; font-weight: bold; font-size: 15px;"></div>

        <!-- 정답 맞출 시 드러나는 탈출 버튼 -->
        <button id="escape-btn" onclick="escapeToLunch()">
            ✨ 유령을 성불시키고 투표하러 가기 🚪
        </button>
    </div>
</div>

<script>
// --- [1] 공포 배경음 시스템 (Web Audio API 음향 합성) ---
let audioCtx = null;
let osc1, osc2, lfo, horrorGain;

function startHorrorSound() {
    try {
        if (!audioCtx) {
            audioCtx = new (window.AudioContext || window.webkitAudioContext)();
        }
        if (audioCtx.state === 'suspended') {
            audioCtx.resume();
        }
        
        // 으스스한 저음 불협화음 드론 생성
        osc1 = audioCtx.createOscillator();
        osc2 = audioCtx.createOscillator();
        lfo = audioCtx.createOscillator();
        const lfoGain = audioCtx.createGain();
        horrorGain = audioCtx.createGain();

        osc1.type = 'sawtooth';
        osc1.frequency.setValueAtTime(55, audioCtx.currentTime); // 낮은 라(A)음

        osc2.type = 'sine';
        osc2.frequency.setValueAtTime(58.5, audioCtx.currentTime); // 긴장감을 주는 떨림

        // 음이 미세하게 흔들리도록 LFO 연결
        lfo.frequency.setValueAtTime(0.4, audioCtx.currentTime);
        lfoGain.gain.setValueAtTime(5, audioCtx.currentTime);
        lfo.connect(osc1.frequency);

        // 어둡고 묵직한 공포 음향 필터
        const filter = audioCtx.createBiquadFilter();
        filter.type = 'lowpass';
        filter.frequency.setValueAtTime(260, audioCtx.currentTime);

        horrorGain.gain.setValueAtTime(0.28, audioCtx.currentTime);

        osc1.connect(filter);
        osc2.connect(filter);
        filter.connect(horrorGain);
        horrorGain.connect(audioCtx.destination);

        osc1.start();
        osc2.start();
        lfo.start();
    } catch(e) {
        console.log("Audio Error:", e);
    }
}

function stopHorrorSound() {
    try {
        if (horrorGain && audioCtx) {
            horrorGain.gain.exponentialRampToValueAtTime(0.0001, audioCtx.currentTime + 0.3);
            setTimeout(() => {
                if (audioCtx) audioCtx.suspend();
            }, 300);
        }
    } catch(e) {}
}

// --- [2] 10초 타이머 & 유령 소환 로직 ---
let timeLeft = 10.0;
const totalTime = 10.0;
let isGhostActive = false;

const timerInterval = setInterval(() => {
    if (isGhostActive) return;
    
    timeLeft -= 0.1;
    const bar = document.getElementById("timer-bar");
    if (bar) {
        const percent = Math.max(0, (timeLeft / totalTime) * 100);
        bar.style.width = percent + "%";
    }

    if (timeLeft <= 0) {
        isGhostActive = true;
        // 유령 및 묘지 화면 표시
        const overlay = document.getElementById("graveyard-overlay");
        if (overlay) overlay.style.display = "flex";
        // 무서운 배경음 재생!
        startHorrorSound();
    }
}, 100);

// --- [3] 퀴즈 확인 및 성불 탈출 로직 ---
function checkGhostAnswer() {
    const input = document.getElementById("ghost-input").value.trim();
    const feedback = document.getElementById("quiz-feedback");
    const escapeBtn = document.getElementById("escape-btn");

    // 정답: 꿀호떡
    if (input === "꿀호떡") {
        feedback.style.color = "#00ffcc";
        feedback.innerHTML = "‘꿀호떡’이라니... 맛있겠다... 저주가 풀린다! 🚪";
        escapeBtn.style.display = "inline-block"; // 탈출 버튼 등장!
    } else {
        feedback.style.color = "#ff4444";
        feedback.innerHTML = "틀렸다...! 영원히 묘지에 갇히리라... 다시 생각해보아라!";
    }
}

function escapeToLunch() {
    // 1. 공포 배경음 종료
    stopHorrorSound();
    // 2. 오버레이 숨기기
    const overlay = document.getElementById("graveyard-overlay");
    if (overlay) overlay.style.display = "none";
    // 3. 상태 리셋 및 타이머 10초로 재시작
    document.getElementById("ghost-input").value = "";
    document.getElementById("quiz-feedback").innerHTML = "";
    document.getElementById("escape-btn").style.display = "none";
    timeLeft = 10.0;
    isGhostActive = false;
}
</script>
"""

# HTML/CSS/JS 코드 주입
st.markdown(spooky_system_html, unsafe_allow_html=True)

# 3. 앱 타이틀 및 헤더 표시
st.title("🍱 두근두근 급식실")
st.subheader("📅 12월 3일(목) 점심 메뉴")
st.write("가장 먹고 싶은 메뉴에 하트를 눌러주세요! 1등 메뉴에는 👑 왕관이 씌워집니다.")
st.caption("⚠️ **경고:** 10초 동안 투표하지 않으면 밤의 묘지에서 유령이 나타나 배경음과 함께 수수께끼를 냅니다!")

# 카운트다운 게이지 UI
st.markdown("""
<div class="timer-container">
    <div id="timer-bar"></div>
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
        st.session_state[order_key] = float('inf')  # 동점 비교 시 우선순위 뒤로 설정

# 6. 👑 단독 1등 메뉴 판별 알고리즘
# 1순위: 하트 수 내림차순 (-하트)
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
    
    # 1표 이상이고, 동점자 중 가장 먼저 클릭된 1등에게만 👑 표시
    if current_hearts > 0 and menu == best_menu:
        display_name = f"👑 {menu}"
    else:
        display_name = f"🍽️ {menu}"

    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.markdown(f"#### {display_name}")
        
    with col2:
        # 투표 버튼 클릭 시: 순번 증가 + 하트 증가 + 화면 새로고침(타이머 리셋)
        if st.button(f"❤️ {current_hearts}", key=f"btn_{menu}"):
            st.session_state["global_click_order"] += 1
            st.session_state[heart_key] += 1
            st.session_state[order_key] = st.session_state["global_click_order"]
            st.rerun()

    st.write("")

st.divider()

# 8. 🎮 보너스 미니게임: 오늘의 급식 초성 퀴즈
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
            st.success(f"정답입니다! 🎉 맛있는 **{correct_answer}** 완성!")
            st.balloons()
        else:
            st.error("아쉬워요! 다시 한 번 생각해보세요. 🤔")

with col_game2:
    if st.button("다른 문제 풀기 🔄"):
        st.session_state["current_quiz_hint"] = random.choice(list(quiz_data.keys()))
        st.rerun()
