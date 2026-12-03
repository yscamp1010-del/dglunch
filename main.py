import streamlit as st

# 1. 웹 페이지 기본 설정
st.set_page_config(
    page_title="두근두근 급식실",
    page_icon="🍱",
    layout="centered"
)

# 2. 앱 제목 및 부제목 표시
st.title("🍱 두근두근 급식실")
st.subheader("📅 12월 3일(목) 점심 메뉴")
st.write("오늘 가장 마음에 드는 메뉴에 하트를 눌러보세요!")
st.divider()  # 구분선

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
# 앱이 새로고침되어도 하트 수가 날아가지 않고 기억되도록 설정합니다.
for menu in menu_list:
    state_key = f"heart_{menu}"
    if state_key not in st.session_state:
        st.session_state[state_key] = 0

# 5. 메뉴 목록 및 하트 버튼 출력
for menu in menu_list:
    state_key = f"heart_{menu}"
    
    # 좌우로 나누기: 메뉴 이름(col1)과 하트 버튼(col2)
    col1, col2 = st.columns([3, 1])
    
    with col1:
        # 메뉴 이름을 조금 더 보기 좋게 굵은 글씨로 출력
        st.markdown(f"### 🍽️ {menu}")
        
    with col2:
        # 현재 하트 수를 가져와 버튼 글자에 표시 (예: ❤️ 0, ❤️ 1)
        current_hearts = st.session_state[state_key]
        button_label = f"❤️ {current_hearts}"
        
        # 버튼을 누르면 하트 수가 1씩 증가합니다.
        if st.button(button_label, key=f"btn_{menu}"):
            st.session_state[state_key] += 1
            st.rerun()  # 화면을 다시 그려서 즉시 숫자가 올라가도록 반영

    st.write("")  # 메뉴 간 약간의 줄 간격 추가

st.divider()

# 6. 실시간 투표 현황 요약 (보너스 기능)
st.write("### 📊 현재 인기 메뉴 확인")
# 가장 많은 하트를 받은 메뉴 찾기
most_popular = max(menu_list, key=lambda m: st.session_state[f"heart_{m}"])
top_count = st.session_state[f"heart_{most_popular}"]

if top_count > 0:
    st.info(f"지금 가장 인기 있는 메뉴는 **{most_popular}** ({top_count}표) 입니다!")
else:
    st.info("아직 투표된 하트가 없습니다. 마음에 드는 메뉴를 응원해보세요!")
