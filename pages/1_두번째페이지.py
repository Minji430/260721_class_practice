import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title='CSV Plotter',
    page_icon=':bar_chart:',
)

st.title('CSV 파일 업로드 및 Plotly 시각화')
st.write('CSV 파일을 업로드하면 숫자형 변수를 선택하여 Plotly 그래프로 시각화합니다.')


def read_csv_with_encodings(file):
    encodings = ['utf-8', 'cp949', 'euc-kr', 'latin1']
    last_error = None

    for encoding in encodings:
        try:
            file.seek(0)
            return pd.read_csv(file, encoding=encoding)
        except UnicodeDecodeError as e:
            last_error = e
            continue
        except Exception as e:
            last_error = e
            break

    if last_error is not None:
        raise last_error


uploaded_file = st.file_uploader('CSV 파일을 업로드하세요', type=['csv'])
if uploaded_file is not None:
    try:
        df = read_csv_with_encodings(uploaded_file)
    except Exception as e:
        st.error(f'CSV 파일을 읽는 중 오류가 발생했습니다: {e}')
    else:
        st.subheader('업로드된 데이터 미리보기')
        st.dataframe(df.head())

        numeric_columns = df.select_dtypes(include=['number']).columns.tolist()
        if not numeric_columns:
            st.warning('숫자형 열이 없습니다. CSV 파일에 숫자형 변수가 있어야 시각화를 할 수 있습니다.')
        else:
            st.subheader('시각화 설정')
            x_axis = st.selectbox('X 축', options=numeric_columns, index=0)
            y_axis = st.selectbox('Y 축', options=numeric_columns, index=1 if len(numeric_columns) > 1 else 0)
            color_axis = st.selectbox('색상 변수 (선택)', options=['없음'] + numeric_columns, index=0)
            plot_type = st.radio('그래프 유형', ['line', 'scatter', 'bar'], horizontal=True)

            color = None if color_axis == '없음' else color_axis
            title = f'{y_axis} vs {x_axis}'

            if plot_type == 'line':
                fig = px.line(df, x=x_axis, y=y_axis, color=color, title=title)
            elif plot_type == 'scatter':
                fig = px.scatter(df, x=x_axis, y=y_axis, color=color, title=title)
            else:
                fig = px.bar(df, x=x_axis, y=y_axis, color=color, title=title)

            st.plotly_chart(fig, use_container_width=True)

            if len(numeric_columns) >= 3:
                st.subheader('다중 변수 시계열 비교')
                selected_cols = st.multiselect(
                    '비교할 숫자형 변수 선택',
                    options=numeric_columns,
                    default=numeric_columns[:3]
                )

                if len(selected_cols) > 1:
                    df_melt = df.reset_index().melt(
                        id_vars=['index'],
                        value_vars=selected_cols,
                        var_name='variable',
                        value_name='value',
                    )
                    fig2 = px.line(
                        df_melt,
                        x='index',
                        y='value',
                        color='variable',
                        title='선택한 변수들의 비교',
                    )
                    st.plotly_chart(fig2, use_container_width=True)
