import streamlit as st
import pandas as pd
from pathlib import Path

DATA_PATH = Path(__file__).parent / 'data' / 'SeoulBikeData.csv'

st.set_page_config(
    page_title='Seoul Bike Data 요약',
    page_icon=':bike:',
)

st.title('Seoul Bike Data 요약')
st.write('`data/SeoulBikeData.csv` 파일을 읽어서 한글로 요약한 정보를 표시합니다.')


def load_seoul_bike_data(path: Path) -> pd.DataFrame:
    encodings = ['cp949', 'euc-kr', 'latin1', 'utf-8']
    last_error = None

    for encoding in encodings:
        try:
            return pd.read_csv(path, encoding=encoding)
        except Exception as e:
            last_error = e
            continue

    raise last_error


try:
    df = load_seoul_bike_data(DATA_PATH)
except Exception as e:
    st.error(f'CSV 파일을 읽는 중 오류가 발생했습니다: {e}')
else:
    st.subheader('기본 정보')
    st.write('이 데이터셋은 서울시 자전거 대여 기록을 담고 있으며, 총 8,760개의 행과 14개의 열로 구성되어 있습니다. 주요 열로는 일시를 나타내는 `Date`, 시간 정보인 `Hour`, 대여량을 나타내는 `Rented Bike Count`, 기온과 습도, 풍속, 가시거리, 이슬점 온도, 일사량 등의 기상 정보, 강수량과 적설량, 계절 정보인 `Seasons`, 공휴일 여부인 `Holiday`, 운영일 여부인 `Functioning Day`가 포함되어 있습니다.')

    st.subheader('숫자형 변수 통계 요약')
    numeric_df = df.select_dtypes(include=['number'])
    if not numeric_df.empty:
        st.dataframe(numeric_df.describe().T)
    else:
        st.write('숫자형 변수가 없습니다.')

    st.subheader('범주형 변수 요약')
    categorical_df = df.select_dtypes(include=['object'])
    if not categorical_df.empty:
        for col in categorical_df.columns:
            st.write(f'**{col}**: 고유값 {categorical_df[col].nunique()}개')
            st.write(categorical_df[col].value_counts().head(5))
    else:
        st.write('범주형 변수가 없습니다.')

    st.subheader('상위 5개 데이터')
    st.dataframe(df.head())

    if 'Rented Bike Count' in df.columns:
        st.subheader('주요 변수 요약')
        st.write(f'- 최대 대여 횟수: {int(df["Rented Bike Count"].max())}')
        st.write(f'- 최소 대여 횟수: {int(df["Rented Bike Count"].min())}')
        st.write(f'- 평균 대여 횟수: {df["Rented Bike Count"].mean():.2f}')
