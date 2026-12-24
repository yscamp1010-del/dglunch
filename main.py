<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>두근두근 급식실</title>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 600px; margin: 24px auto; padding: 0 16px; }
    .row { display: flex; justify-content: space-between; align-items: center; padding: 8px 0; border-bottom: 1px solid #eee; }
    button { font-size: 16px; padding: 6px 14px; border-radius: 8px; border: 1px solid #ccc; background: #fff; cursor: pointer; }
  </style>
</head>
<body>
  <h1>두근두근 급식실</h1>
  <p id="info">오늘 메뉴를 불러오는 중…</p>
  <div id="menus"></div>

  <script>
    // 구글 시트 웹 앱 주소 (이 파일은 누구나 볼 수 있으니 이름이나 학번은 저장하지 않는다)
    const SHEET_URL = "https://script.google.com/macros/s/AKfycbwwH4wRY7tq4AVJ6ou98mSR0kEzadftLXoSdIBaS7FapE4QZmpV5eZ1mGDe5Fb8IcrF/exec";

    // 시트와 주고받는 함수. 연결하지 못하면 화면 맨 위에 빨간 글씨로 알려 준다
    //   저장: await callSheet({ date: 급식 날짜 여덟 자리, menu: 메뉴 이름 })
    //   읽기: (await callSheet({ date: 급식 날짜 여덟 자리 })).counts  →  { 메뉴 이름: 하트 수 }
    async function callSheet(values) {
      const notice = document.getElementById("sheetNotice") || document.createElement("p");
      notice.id = "sheetNotice";
      notice.style = "color: #c00; background: #fff; position: sticky; top: 0; margin: 0;";
      document.body.prepend(notice);
      if (values.menu) { notice.textContent = ""; document.body.inert = true; }   // 저장하는 동안 두 번 눌리지 않게 잠근다
      let result;
      try {
        result = await (await fetch(SHEET_URL + "?" + new URLSearchParams(values))).json();
      } catch (e) {
        result = { ok: false, error: "시트에 연결하지 못했습니다. SHEET_URL과 웹 앱 권한(모든 사용자)을 확인하세요." };
      }
      if (values.menu) document.body.inert = false;
      if (!result.ok) notice.textContent = "⚠️ " + result.error;
      return { counts: {}, ...result };
    }

    const NEIS = "https://open.neis.go.kr/hub/mealServiceDietInfo";
    const DAY = 24 * 60 * 60 * 1000;
    const ymd = date => date.toLocaleDateString("sv-SE", { timeZone: "Asia/Seoul" }).replaceAll("-", "");

    // 오늘 급식을 찾는다. 오늘 급식이 없으면(주말 · 방학) 1주씩 거슬러 올라가 가장 최근 급식을 찾는다
    async function getMeal() {
      for (let week = 0; week < 15; week++) {
        const end = new Date(Date.now() - 7 * week * DAY);
        const params = new URLSearchParams({
          Type: "json", ATPT_OFCDC_SC_CODE: "B10", SD_SCHUL_CODE: "7010073", MMEAL_SC_CODE: "2",
          MLSV_FROM_YMD: ymd(new Date(end.getTime() - 6 * DAY)), MLSV_TO_YMD: ymd(end),
        });
        const data = await (await fetch(NEIS + "?" + params)).json();
        if (!data.mealServiceDietInfo) continue;                // 이 주에는 급식이 없다
        const row = data.mealServiceDietInfo[1].row.at(-1);     // 날짜순으로 오므로 마지막 줄이 가장 최근
        // 메뉴는 <br/>로 이어져 온다. 나누고, 뒤의 (알레르기 번호)를 지운다
        const menus = row.DDISH_NM.split("<br/>").map(item => item.replace(/\([0-9.\s]*\)/g, "").trim()).filter(item => item);
        return { day: row.MLSV_YMD, menus: menus };
      }
      return null;
    }

    // 화면에 보일 안내: 오늘 급식이 아니면 며칠 급식인지 알려 준다
    function label(day) {
      const date = `${Number(day.slice(4, 6))}월 ${Number(day.slice(6, 8))}일`;
      return day === ymd(new Date()) ? `오늘(${date}) 점심입니다.` : `오늘은 급식이 없어 최근 급식(${date})을 보여 줍니다.`;
    }

    let hearts = {};   // 시트에서 받아 온 메뉴별 하트 수

    function draw(day, menus) {
      const box = document.getElementById("menus");
      box.innerHTML = "";
      for (const menu of menus) {
        const row = document.createElement("div");
        row.className = "row";
        row.innerHTML = `<span>${menu}</span>`;
        const button = document.createElement("button");
        button.textContent = `❤️ ${hearts[menu] || 0}`;
        button.onclick = async () => {
          const saved = await callSheet({ date: day, menu: menu });
          if (!saved.ok) return;
          // 저장 응답에 counts가 포함되어 있으면 바로 쓰고, 없으면 다시 읽어 온다
          const latest = Object.keys(saved.counts).length ? saved : await callSheet({ date: day });
          if (latest.ok) {
            hearts = latest.counts;
            draw(day, menus);
          }
        };
        row.append(button);
        box.append(row);
      }
    }

    getMeal().then(async meal => {
      const info = document.getElementById("info");
      if (!meal) { info.textContent = "급식을 찾지 못했습니다."; return; }
      info.textContent = label(meal.day) + " 하트 수를 불러오는 중…";
      const data = await callSheet({ date: meal.day });
      hearts = data.counts;
      info.textContent = label(meal.day) + " 좋아하는 메뉴에 하트를 눌러 주세요.";
      draw(meal.day, meal.menus);
    }).catch(() => { document.getElementById("info").textContent = "나이스에 연결하지 못했습니다. 잠시 뒤 새로고침하세요."; });
  </script>
</body>
</html>
