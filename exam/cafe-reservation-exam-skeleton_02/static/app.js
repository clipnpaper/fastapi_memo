// =====================================================================
// static/app.js  —  SPA 화면 스크립트 (fetch 로 API 호출)              (뼈대 버전)
// =====================================================================
// 관련 문항 : [코드블럭 K-3] 폼 제출 처리 (K3-3 · K3-4) — 나머지는 제공 코드
// =====================================================================
// API 기본 주소 : FastAPI 라우터의 prefix 와 같아야 합니다 (routers/reservations.py)
const API = "/api/reservations";

// 화면 요소 찾기 : getElementById("아이디") → HTML 의 id 와 연결
const form = document.getElementById("reservation-form");
const formTitle = document.getElementById("form-title");
const submitBtn = document.getElementById("submit-btn");
const cancelBtn = document.getElementById("cancel-btn");
const rows = document.getElementById("reservation-rows");
const empty = document.getElementById("empty");
const message = document.getElementById("message");
const filterDate = document.getElementById("filter-date");
const showAllBtn = document.getElementById("show-all-btn");

// 화면에 보여 줄 한글 이름표 (DB 에는 영어 값 window, latte … 이 저장됨)
const SEAT_LABEL = { window: "창가", table: "테이블", terrace: "테라스" };
const MENU_LABEL = { americano: "아메리카노", latte: "카페라떼", cake: "치즈 케이크" };
// 서버 오류 문구에 나오는 칸 이름 → 한글
const FIELD_LABEL = {
  name: "이름", phone: "전화번호", email: "이메일", visit_date: "날짜", visit_time: "시간",
  people: "인원", seat: "좌석", menu: "메뉴", memo: "요청 사항", agree: "동의",
};

// 지금 수정 중인 예약 번호 (null 이면 '새 예약' 모드)
let editingId = null;

// ------------------------------------------------------------ 알림 메시지
// isError 가 true 면 빨간색 오류 문구
function showMessage(text, isError = false) {
  message.textContent = text;
  message.classList.toggle("error", isError);
  message.hidden = false;
}

// ------------------------------------------------------------ 폼 → JSON 데이터
// FormData : 폼의 name=값 들을 한 번에 모아 주는 도구 (HTML 폼 7-1 의 name 이 여기서 쓰임)
function readForm() {
  const fd = new FormData(form);
  // 빈 칸("")은 null 로 바꿔서 보냄 → 서버의 Optional 칸에 '값 없음' 으로 저장
  const orNull = (value) => (value === "" ? null : value);
  return {
    name: fd.get("name").trim(),
    phone: fd.get("phone").trim(),
    email: orNull(fd.get("email").trim()),
    visit_date: fd.get("visit_date"),
    visit_time: fd.get("visit_time"),
    // 입력창의 값은 항상 글자 → Number() 로 숫자로 변환
    people: Number(fd.get("people")),
    seat: fd.get("seat"),
    menu: orNull(fd.get("menu")),
    memo: orNull(fd.get("memo").trim()),
    // 체크박스 : 체크하면 값이 있고, 안 하면 null → true / false 로
    agree: fd.get("agree") !== null,
  };
}

// ------------------------------------------------------------ 서버 오류 → 읽기 쉬운 문구
// 422 (검사 실패) : detail 이 [{loc: ["body","phone"], msg: "..."}, …] 목록
// 404 · 409       : detail 이 문자열 하나
async function errorText(res) {
  let body = null;
  try {
    body = await res.json();
  } catch (e) {
    return "오류가 발생했습니다. (" + res.status + ")";
  }
  if (Array.isArray(body.detail)) {
    return body.detail
      .map((err) => {
        const field = err.loc[err.loc.length - 1];
        // 직접 만든 검사의 문구 앞에 붙는 "Value error, " 는 떼고 보여 주기
        const text = String(err.msg).replace("Value error, ", "");
        return "· " + (FIELD_LABEL[field] || field) + " : " + text;
      })
      .join("\n");
  }
  return body.detail || "오류가 발생했습니다. (" + res.status + ")";
}

// ------------------------------------------------------------ R : 목록 불러오기
async function loadReservations() {
  // 날짜 필터가 있으면 ?visit_date=2026-12-24 를 붙여서 요청 (GET 쿼리 매개변수)
  const url = filterDate.value ? API + "?visit_date=" + filterDate.value : API;
  const res = await fetch(url);
  if (!res.ok) {
    showMessage(await errorText(res), true);
    return;
  }
  const list = await res.json();
  renderRows(list);
}

// 표 그리기 : 기존 행을 지우고 받은 목록으로 tr 을 새로 만듦
//   innerHTML 대신 textContent 를 쓰는 이유 : 사용자가 입력한 글자에 태그가 섞여 있어도
//   그대로 '글자' 로만 표시되어 안전합니다 (XSS 방지)
function renderRows(list) {
  rows.replaceChildren();
  empty.hidden = list.length > 0;
  for (const r of list) {
    const tr = document.createElement("tr");
    if (r.id === editingId) tr.classList.add("editing");
    const cells = [
      r.visit_date,
      r.visit_time.slice(0, 5),           // "14:30:00" → "14:30"
      r.name,
      r.people + "명",
      SEAT_LABEL[r.seat] || r.seat,
      r.menu ? MENU_LABEL[r.menu] : "-",
    ];
    for (const text of cells) {
      const td = document.createElement("td");
      td.textContent = text;
      tr.appendChild(td);
    }
    // 관리 칸 : 수정 · 취소 버튼
    const tdBtn = document.createElement("td");
    tdBtn.appendChild(makeButton("수정", "small", () => startEdit(r)));
    tdBtn.appendChild(makeButton("취소", "small danger", () => removeReservation(r)));
    tr.appendChild(tdBtn);
    rows.appendChild(tr);
  }
}

// 버튼 만들기 도우미
function makeButton(text, className, onClick) {
  const btn = document.createElement("button");
  btn.type = "button";
  btn.className = className;
  btn.textContent = text;
  btn.addEventListener("click", onClick);
  return btn;
}

// ------------------------------------------------------------ C · U : 폼 제출   ★ [K-3]
// submit 이벤트 : 브라우저 검사(required · pattern …)를 통과해야 실행됩니다
form.addEventListener("submit", async (event) => {
  // 1) 기본 동작(페이지 이동) 막기 → SPA 의 핵심
  event.preventDefault();
  // 2) readForm() 으로 폼 값을 객체로 모으기
  const data = readForm();
  // [K3-3] 3) editingId 가 null 이면 POST API, 아니면 PUT API/{editingId}
  //           · 두 경우 모두 headers 에 Content-Type: application/json, body 는 JSON 문자열
  //           · 수정(PUT)일 때는 agree 를 빼고 보냄
  let res;
  if (editingId == null) {
    res = await fetch(API, {
      method: "POST",
      headers: { "Content-Type" : "application/json"},
      body: JSON.stringify(data)
    })
  }else {
    delete data.agree;
    res = await fetch(API + "/" + editingId, {
      method: "PUT",
      headers: { "Content-Type" : "application/json"},
      body: JSON.stringify(data)
    })
  }

  // [K3-4] 4) 응답이 실패(res.ok 가 false)면 errorText(res) 문구를 오류 메시지로 표시하고 끝내기
  //        5) 성공하면 응답 JSON 을 읽어 문구 표시
  //           · 등록 : "{이름} 님, {날짜} {시간 5자리} 예약이 완료되었습니다."
  //           · 수정 : "{id}번 예약이 수정되었습니다."
  //        6) resetForm() → loadReservations()  (새로고침 없이 목록만 갱신)
  if (res.ok === false){
    showMessage(await errorText(res), true);
    return;
  }
  const saved = await res.json();
  showMessage(
    editingId === null ?
    saved.name + "님, " + saved.visit_date + " " + saved.visit_time.slice(0,5) + "예약이 완료되었습니다."
    : saved.id + "번 예약이 수정되었습니다." 
  )
  resetForm()
  loadReservations()
});

// ------------------------------------------------------------ 수정 모드
// 목록의 [수정] → 그 예약의 값을 폼에 채우고 버튼 글자를 바꿈
function startEdit(r) {
  editingId = r.id;
  form.elements.name.value = r.name;
  form.elements.phone.value = r.phone;
  form.elements.email.value = r.email || "";
  form.elements.visit_date.value = r.visit_date;
  form.elements.visit_time.value = r.visit_time.slice(0, 5);
  form.elements.people.value = r.people;
  form.elements.seat.value = r.seat;          // radio 그룹은 value 로 선택
  form.elements.menu.value = r.menu || "";
  form.elements.memo.value = r.memo || "";
  form.elements.agree.checked = true;
  formTitle.textContent = r.id + "번 예약 수정";
  submitBtn.textContent = "수정 완료";
  cancelBtn.hidden = false;
  loadReservations();                         // 수정 중인 행 강조를 위해 다시 그리기
  form.scrollIntoView({ behavior: "smooth" });
}

// 폼을 '새 예약' 모드로 되돌리기
function resetForm() {
  editingId = null;
  form.reset();
  formTitle.textContent = "새 예약";
  submitBtn.textContent = "예약하기";
  cancelBtn.hidden = true;
}

cancelBtn.addEventListener("click", () => {
  resetForm();
  loadReservations();
});

// ------------------------------------------------------------ D : 삭제
async function removeReservation(r) {
  // confirm : 확인 · 취소 창 (취소를 누르면 false → 아무것도 하지 않음)
  if (!confirm(r.name + " 님의 " + r.visit_date + " 예약을 취소할까요?")) return;
  const res = await fetch(API + "/" + r.id, { method: "DELETE" });
  // 204 No Content 도 res.ok 가 true
  if (!res.ok) {
    showMessage(await errorText(res), true);
    return;
  }
  if (editingId === r.id) resetForm();
  showMessage(r.id + "번 예약이 취소되었습니다.");
  loadReservations();
}

// ------------------------------------------------------------ 목록 필터
// 날짜를 고르면 바로 그 날짜의 예약만 다시 불러오기
filterDate.addEventListener("change", loadReservations);
showAllBtn.addEventListener("click", () => {
  filterDate.value = "";
  loadReservations();
});

// ------------------------------------------------------------ 시작
// 날짜 입력의 최솟값을 오늘로 (지난 날짜 선택 방지, 서버에서도 한 번 더 검사)
// toISOString 은 세계 표준시 기준이라 한국 자정 무렵 날짜가 하루 어긋날 수 있어 직접 만듦
const now = new Date();
const today = [
  now.getFullYear(),
  String(now.getMonth() + 1).padStart(2, "0"),
  String(now.getDate()).padStart(2, "0"),
].join("-");
form.elements.visit_date.min = today;

// 페이지가 열리면 목록부터 불러오기
loadReservations();
