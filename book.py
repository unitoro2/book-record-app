import pandas as pd
import streamlit as st
import plotly.express as px
import os

#あと入れたい要素
#人ごとにdataframeを変える
#タイトルの検索をできるようにする ok!
#読んだ日付を入れたい

st.title('読了率表示アプリ')
st.write('シリーズ別の読書率を出すよ！')
st.write('本サイトはwikipediaを参照しています。また個人による非公式サイトです')

circle_color_map = {'読了':"#1e90ff",'未読':"gray"}
df = pd.read_csv('higashino_keigo_base.csv')
df['flag'] = df['flag'].astype(bool)
sub_df = df[['title','genre','flag']]
genres = df['genre'].unique()

all_books_number = len(df)
have_read = len(df.loc[df['flag'] == True])
percent = round(have_read/all_books_number,3)
st.write(f'読んだ本は{have_read}冊 / {all_books_number}冊です。{percent*100}%')
st.progress(percent)

tab1,tab2,tab3,tab4,tab5 = st.tabs(['1冊登録!','まとめて登録!','シリーズ別進捗率!','ジャンル検索','ジャンル一覧'])
with tab1:
    search = st.chat_input('読んだ本のタイトルを入力してください(一部でも可)')
    if search:
        st.session_state.results = sub_df[sub_df['title'].str.contains(search, na = False)].copy()

    if 'results' in st.session_state:
        st.write('読んだ本のflagにチェックしてください')
        edited_df = st.data_editor(st.session_state.results, num_rows= 'fixed',key="my_editor_title")
        
        if st.button('この本を登録する'):
            sub_df.update(edited_df)

            sub_df.to_csv('higashino_keigo_base.csv', index=False)
            st.write('登録完了！')
            st.rerun()
with tab2:
    st.write('読んだ本のflagにチェックしてください')
    edit_df = st.data_editor(sub_df, num_rows= 'fixed')

    if st.button('登録する！'):
        sub_df.update(edit_df)
        sub_df.to_csv('higashino_keigo_base.csv', index=False)
        st.success('登録が完了したよ！')
        st.rerun()

with tab3:
    col_0,col_1 = st.columns(2)
    cols = [col_0,col_1]
    for n,gn in enumerate(genres):
        col_num = n % 2
        with cols[col_num]:
            sub_gn = df[df['genre'] == gn]
            read = sub_gn[sub_gn['flag']==True]
            yet = sub_gn[sub_gn['flag']==False]
            read_books = sub_gn['flag'].sum()
            all_books = len(sub_gn)
            counts = sub_gn['flag'].value_counts()
            st.write(f'{gn}　シリーズ')
            fig = px.pie(
                values = [len(read),len(yet)],
                names = ['読了','未読'],
                hole = 0.4,
                color = ['読了','未読'],
                color_discrete_map = circle_color_map
            )
            st.write(f'読んだ冊数　:　{read_books}冊　/　{all_books}冊')
            fig.update_traces(sort = False)
            st.plotly_chart(fig,use_container_width=True,key=f"pie_{gn}")
            with st.expander('読んだ本/読んでいない本を見る'):
                col1,col2 = st.columns(2)
                with col1:
                    st.dataframe(read[['title']],hide_index = True)
                with col2:
                    st.dataframe(yet[['title']],hide_index = True)
            st.divider()

with tab4:
    search = st.text_input('読んだ本のジャンルを入力してください(一部でも可)')
    st.write('ジャンルについては、詳しくは次ページのジャンル一覧を参照')
    if search:
        st.session_state.results2 = sub_df[sub_df['genre'].str.contains(search, na = False)].copy()

    if 'results2' in st.session_state:
        st.write('読んだ本のflagにチェックしてください。複数選択も可能です！')
        edited_df2 = st.data_editor(st.session_state.results2, num_rows= 'fixed',key="my_editor_genre")
        
        if st.button('この本を登録する!!'):
            sub_df.update(edited_df2)

            # 2. 更新された「全体」を保存する
            sub_df.to_csv('higashino_keigo_base.csv', index=False)
            st.write('登録完了！')
            st.rerun()

with tab5:
    genre_counts = df['genre'].value_counts()
    genre_df = genre_counts.reset_index()
    genre_df.columns = ['ジャンル名', '冊数'] 
    st.dataframe(genre_df, hide_index=True)