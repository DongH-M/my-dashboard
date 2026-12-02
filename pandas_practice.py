import pandas as pd  # 표 형태의 데이터를 다루는 라이브러리

# CSV 파일을 불러와 표(DataFrame)로 만들기
df = pd.read_csv("sales_sample.csv")

# 1. 행·열 개수
print("=== 1. 행·열 개수 ===")
print(f"행: {df.shape[0]}개, 열: {df.shape[1]}개")

# 2. 열 이름과 자료형
print("\n=== 2. 열 이름과 자료형 ===")
print(df.dtypes)

# 3. 열마다 빈칸(결측값) 개수
print("\n=== 3. 빈칸 개수 ===")
print(df.isna().sum())

# 4. 숫자 열 요약 (개수, 평균, 표준편차, 최소, 사분위수, 최대)
print("\n=== 4. 숫자 열 요약 ===")
print(df.describe())

# 5. 서울 지역 + 매출 10만 원 이상 주문만 고르기
print("\n=== 5. 서울 & 매출 10만 원 이상 주문 ===")
is_seoul = df["region"] == "서울"       # 지역이 '서울'인 행은 True, 아니면 False
is_big = df["sales"] >= 100000          # 매출이 100,000원 이상인 행은 True, 아니면 False
seoul_big = df[is_seoul & is_big]       # 두 조건이 모두 True인 행만 남기기 (& = 그리고)
print(f"{len(seoul_big)}건")            # 남은 행의 개수 = 주문 건수

# 6. 월별 매출 합계 (화면에 보여 줄 집계 1)
print("\n=== 6. 월별 매출 합계 ===")
df["date"] = pd.to_datetime(df["date"])           # 글자(str)로 읽힌 날짜를 진짜 날짜 자료형으로 바꾸기
df["month"] = df["date"].dt.strftime("%Y-%m")     # 날짜에서 '2026-01' 같은 연-월만 뽑아 새 열로 만들기
monthly = df.groupby("month")["sales"].sum()      # 같은 달끼리 묶어 매출을 더하기
print(monthly)
print(f"합계: {monthly.sum():,}원")               # 검산용 전체 합계 (쉼표 표시)

# 7. 카테고리별 매출 합계 (화면에 보여 줄 집계 2)
print("\n=== 7. 카테고리별 매출 합계 ===")
by_category = df.groupby("category")["sales"].sum()  # 같은 카테고리끼리 묶어 매출을 더하기
print(by_category)
print(f"합계: {by_category.sum():,}원")              # 검산용 전체 합계 (쉼표 표시)
