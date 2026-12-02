import streamlit as st  # 화면을 만드는 라이브러리
import pandas as pd     # 표 형태의 데이터를 다루는 라이브러리

# 페이지 설정: 화면을 넓게 사용 (가장 먼저 호출해야 함)
st.set_page_config(page_title="영업팀 매출 현황", layout="wide")


# 데이터 불러오기 함수
@st.cache_data  # 한 번 읽은 결과를 기억해 두고, 조건을 바꿔도 파일을 다시 읽지 않음
def load_data():
    # parse_dates: date 열을 글자가 아닌 날짜 자료형으로 읽기
    return pd.read_csv("sales_sample.csv", parse_dates=["date"])


st.title("영업팀 매출 현황")                  # 페이지 제목
st.caption("출처: sales_sample.csv (수업 예시 데이터) · 데이터 기준: 2026년 1~10월")   # 제목 아래 작은 설명 글

# 방어 코드 1) 데이터 파일이 없으면 안내만 하고 멈추기
try:
    df = load_data()  # 불러온 전체 표를 df에 저장
except FileNotFoundError:
    st.error("데이터 파일(sales_sample.csv)을 찾을 수 없습니다. app.py와 같은 폴더에 파일이 있는지, 이름이 맞는지 확인해 주세요.")
    st.stop()  # 여기서 화면 그리기를 멈춤
except ValueError:
    # date 열이 없으면 parse_dates 단계에서 ValueError가 남 → 아래 열 검사와 같은 안내
    st.error("필요한 열이 없습니다: date. CSV 첫 줄의 열 이름을 확인해 주세요.")
    st.stop()

# 방어 코드 2) 필요한 열이 하나라도 없으면 어떤 열인지 알려 주고 멈추기
required_cols = ["date", "region", "category", "sales", "quantity"]  # 화면에 꼭 필요한 열 목록
missing_cols = [c for c in required_cols if c not in df.columns]      # CSV에 없는 열만 모으기
if missing_cols:
    st.error(f"필요한 열이 없습니다: {', '.join(missing_cols)}. CSV 첫 줄의 열 이름을 확인해 주세요.")
    st.stop()

# ─────────────────────────────────────────
# 왼쪽 사이드바: 조건 선택
# ─────────────────────────────────────────
st.sidebar.header("조건 선택")

# 1) 지역: 여러 개 선택 가능, 처음에는 모든 지역이 선택된 상태
region_list = sorted(df["region"].unique())        # 데이터에 있는 지역 이름 목록 (가나다순)
selected_regions = st.sidebar.multiselect("지역", region_list, default=region_list)

# 2) 카테고리: 드롭다운에서 하나 고르기, 맨 앞에 '전체' 추가
category_list = ["전체"] + sorted(df["category"].unique())
selected_category = st.sidebar.selectbox("카테고리", category_list)

# 3) 기간: 시작일~종료일을 고르는 슬라이더
min_date = df["date"].min().date()  # 데이터의 가장 이른 날짜
max_date = df["date"].max().date()  # 데이터의 가장 늦은 날짜
start_date, end_date = st.sidebar.slider(
    "기간",
    min_value=min_date,
    max_value=max_date,
    value=(min_date, max_date),  # 값을 2개 주면 범위(시작~끝) 슬라이더가 됨
    format="YYYY-MM-DD",         # 날짜 표시 모양
)

# ─────────────────────────────────────────
# 조건으로 데이터 걸러내기 → filtered
# ─────────────────────────────────────────
cond_region = df["region"].isin(selected_regions)                # 선택한 지역 목록에 들어 있으면 True
cond_date = df["date"].dt.date.between(start_date, end_date)    # 시작일~종료일 사이면 True (양 끝 포함)
if selected_category == "전체":
    cond_category = True                                         # '전체'면 카테고리로는 거르지 않음
else:
    cond_category = df["category"] == selected_category          # 고른 카테고리와 같으면 True

filtered = df[cond_region & cond_category & cond_date].copy()   # 세 조건을 모두 만족하는 행만 남기기

# 필터 아래에 건수 표시
st.sidebar.markdown(f"**선택 조건: {len(filtered):,}건 / 전체 {len(df):,}건**")

# ─────────────────────────────────────────
# 본문 탭 두 개 (모두 filtered 사용)
# ─────────────────────────────────────────
# 방어 코드 3) 조건에 맞는 데이터가 0건이면 안내만 하고 멈추기 (지표·그래프·표를 그리지 않음, 0으로 나누는 오류 방지)
if filtered.empty:
    st.info("선택한 조건에 맞는 데이터가 없습니다. 왼쪽에서 지역을 더 고르거나 기간을 넓혀 보세요.")
    st.stop()

tab_summary, tab_detail = st.tabs(["요약", "상세 데이터"])

with tab_summary:
    # 핵심 숫자 3개 계산
    total_sales = filtered["sales"].sum()  # 총 매출: sales 열을 모두 더하기
    order_count = len(filtered)            # 주문 건수: 행 하나 = 주문 한 건
    avg_order = total_sales / order_count  # 평균 주문액: 총 매출 ÷ 주문 건수

    # 화면을 세로 칸 3개로 나눠 가로로 나란히 보여 주기
    col1, col2, col3 = st.columns(3)
    col1.metric("총 매출", f"{total_sales:,}원")         # :, → 천 단위 쉼표
    col2.metric("주문 건수", f"{order_count:,}건")
    col3.metric("평균 주문액", f"{avg_order:,.0f}원")   # :,.0f → 쉼표 + 소수점 없이 반올림

    # 월별 매출 추이 (선 그래프)
    st.subheader("월별 매출 추이")
    filtered["month"] = filtered["date"].dt.strftime("%Y-%m")          # 날짜에서 '2026-01' 같은 연-월만 뽑기
    monthly = filtered.groupby("month", as_index=False)["sales"].sum()  # 같은 달끼리 매출 더하기
    st.line_chart(monthly, x="month", y="sales", x_label="월", y_label="매출(원)")

    # 지역별 매출 (막대 그래프, 큰 순서대로)
    st.subheader("지역별 매출")
    by_region = filtered.groupby("region", as_index=False)["sales"].sum()  # 같은 지역끼리 매출 더하기
    st.bar_chart(
        by_region, x="region", y="sales", x_label="지역", y_label="매출(원)",
        sort="-sales",  # '-' = 내림차순 → 매출이 큰 지역부터 왼쪽에 놓기
    )

with tab_detail:
    # 걸러낸 데이터를 표로 보여 주기
    st.dataframe(
        filtered.drop(columns="month"),  # 그래프용으로 만든 month 열은 빼고 원래 열만 보여 주기
        width="stretch",                 # 표를 화면 폭에 맞추기
        hide_index=True,                 # 왼쪽 행 번호(0, 1, 2…) 숨기기
    )

# ─────────────────────────────────────────
# 화면 맨 아래: 이 화면으로 내릴 수 있는 경영 판단
# ─────────────────────────────────────────
st.divider()  # 가로 구분선
st.markdown(
    "**이 화면으로 내릴 수 있는 경영 판단**  \n"
    "매출이 가장 큰 부산·대전에는 재고와 영업 인력을 우선 배치하고, "
    "매출이 가장 작은 광주는 카테고리별로 나눠 보며 부진 원인을 찾아 프로모션을 검토한다."
)
