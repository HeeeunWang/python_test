from pathlib import Path
import streamlit as st
import pandas as pd
from common import parse_sales, summarize
import time
from helpers import lexical_answer, sample_documents, load_uploads

# 기본 환경
st.set_page_config(page_title="미니 POS & 매출 대시보드", layout= "wide")
st.title("🌆올인원 미니 POS & 매출 분석기")
st.markdown("**학습 목표**: 입력(`form`), 상태 유지(`session_state`), 캐싱(`cache_data`), 데이터 시각화를 하나로 통합합니다.")
# session_state 초기화
if "pos_orders" not in st.session_state:
    st.session_state.pos_orders = []
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "안녕하세요! '총매출', '인기상품', '주문건수' 등을 물어보세요."}
    ]

# 캐싱 적용 함수 정의
@st.cache_data(ttl=60)
def get_cached_summary(rows):
    # spinner 확인을 위한
    time.sleep(1)
    return summarize(rows)

# 사이드바
st.sidebar.header("⚙️ 데이터 관리")
uploaded = st.sidebar.file_uploader("UTF-8 CSV", type= ["csv"])

if st.sidebar.button("캐시 삭제"):
    get_cached_summary.clear()
    st.sidebar.success("캐시 내역을 지웠습니다.")

if st.sidebar.button("POS 입력 내역 초기화"):
    st.session_state.pos_orders=[]
    st.sidebar.warning("현장 주문 내역이 초기화되었습니다.")

if uploaded:
    try:
        base_rows = parse_sales(uploaded.getvalue())
        st.sidebar.success(f"CSV에서 {len(base_rows)}행을 불러왔습니다.")
    except ValueError as exc:
        st.sidebar.error(str(exc))
else:
    try:
        sample_path = Path(__file__).resolve().parent/"data"/"sales.csv"
        base_rows = parse_sales(sample_path.read_bytes())
    except:
        base_rows = [{"product": "book", "quantity": 2, "price": 12000}, 
                     {"product": "pen", "quantity": 5, "price": 1500}]
print(base_rows)

# 최종 데이터
all_rows = base_rows + st.session_state.pos_orders

# 메인 tab1
tab1, tab2, tab3 = st.tabs(["매출 대시보드", "POS 주문 입력", "매출 도우미 챗봇"])

with tab1:
    st.subheader("매출 대시보드")
    choices = ["전체"] + sorted({row["product"] for row in all_rows})
    selected = st.selectbox("상품", choices)
    filtered = all_rows if selected == "전체" else [
        row for row in all_rows if row["product"] == selected 
    ]
    if filtered:
        with st.spinner("요약 중"):
            summary = get_cached_summary(filtered)
        col1, col2, col3 = st.columns(3)
        col1.metric("총 매출", f"{summary["revenue"]:,}원")
        col2.metric("총 판매 수량", f"{summary["quantity"]:,}개")
        col3.metric("거래 건수", f"{len(filtered):,}건")
        # 데이터 프레임
        filtered_df = pd.DataFrame(filtered)
        filtered_df["subtotal"] = filtered_df["quantity"] * filtered_df["price"]
        st.dataframe(filtered_df, use_container_width=True, hide_index=True)
        st.bar_chart(filtered_df["subtotal"], x_label="주문 번호", y_label="매출액")
    else:
        st.error("해당 데이터가 없습니다.")
with tab2:
    st.subheader("신규 현장 주문 등록")
    with st.form("pos_form", clear_on_submit=True):
        p_name = st.text_input("상품명(1~40자)")
        c1, c2 = st.columns(2)
        p_qty = c1.number_input("수량", min_value=1, max_value=1000, value=1)
        p_price = c2.number_input("단가(원)", min_value=100, max_value=1_000_000, value=5000, step=500)
        submitted = st.form_submit_button("주문 추가")
        if submitted:
            clean_name = p_name.strip()
            if not clean_name:
                st.error("상품명은 공백 제외 1~40글자로 입력하세요.")
            else:
                st.session_state.pos_orders.append(
                    {"product": clean_name, "quantity": int(p_qty), "price": int(p_price)}
                )
                st.success(f"'{clean_name}' {p_qty}개 (총 {p_qty * p_price:,}원) 주문이 등록되었습니다! 대시보드 탭에서 확인하세요.")  
with tab3:
    st.subheader("데이터 기반 간단 Q&A")
    total_summary = get_cached_summary(all_rows)
    documents = sample_documents() # load_uploads()로 파일을 넣어도 됨
    # 질문 입력
    prompt = st.chat_input("매출에 대해 질문해보세요 (예: 총매출 알려줘, 가장 잘 팔린 상품은?)")
    # 질문 처리
    if prompt and prompt.strip():
        reply = "질문을 이해하지 못했습니다. **'총매출'**, **'인기 상품'**, **'판매 수량'** 키워드를 포함해 질문해 주세요!"
        if "총매출" in (prompt or prompt.strip()):
            reply = f"현재 누적 총매출은 **{total_summary['revenue']:,}원**입니다."
        elif any(keyword in prompt for keyword in ("인기", "가장", "상품")):
            if total_summary["by_product"]:
                best = max(total_summary["by_product"].items(), key=lambda x: x[1])
                reply = f"매출 1위 상품은 **{best[0]}**이며, 총 **{best[1]:,}원**의 매출을 기록했습니다."
            else:
                reply = "아직 등록된 상품 데이터가 없습니다."
        elif any(keyword in prompt for keyword in ("수량", "건수")):
            reply = f"총 거래 건수는 **{len(all_rows)}건**, 총 판매 수량은 **{total_summary['quantity']:,}개**입니다."
        elif any(keyword in prompt for keyword in ("반품", "기한")):
            result = lexical_answer(documents, prompt.strip())
            reply = result["answer"]
        else:
            result = lexical_answer(documents, prompt.strip())
            reply = result["answer"]
            # reply = "질문을 이해하지 못했습니다"
    # 대화 내역 저장
        st.session_state.messages.append(
            {"role": "user", "content": prompt}
        )
        st.session_state.messages.append(
            {"role": "assistant", "content": reply}
        )
    # 채팅 내역 출력
    with st.container(height=450, border=True):
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.write(msg["content"])
