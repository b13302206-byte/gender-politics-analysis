import streamlit as st
from analysis import get_fig123, get_fig6, get_fig5, get_city_votes, get_fig4, get_fig7

st.set_page_config(layout="wide")

st.title("台灣地方首長性別政治分析", anchor=False)

types = ["全國", "直轄市", "縣市"]

figures = {}

for type_of_cities in types:
    figures[type_of_cities] = get_fig123(type_of_cities)

tab1, tab2, tab3 = st.tabs([
    "政治參與與代表性",
    "政黨與政治甄補",
    "選舉競爭表現"
])

with tab1:

    type1 = st.radio(
        "選舉類型",
        types,
        horizontal=True,
        key="fig1",
        label_visibility="collapsed"
    )

    st.plotly_chart(
        figures[type1][0],
        theme=None,
        config={"displayModeBar": False}
    )

    st.divider()

    type3 = st.radio(
        "選舉類型",
        types,
        horizontal=True,
        key="fig3",
        label_visibility="collapsed"
    )

    st.plotly_chart(
        figures[type3][2],
        theme=None,
        config={"displayModeBar": False}
    )

with tab2:

    type5 = st.radio(
        "選舉類型",
        types,
        horizontal=True,
        key="fig5",
        label_visibility="collapsed"
    )

    fig5 = get_fig5(type5)

    st.plotly_chart(
        fig5,
        theme=None,
        config={"displayModeBar": False}
    )

with tab3:
    type2 = st.radio(
        "選舉類型", types,
        horizontal=True,
        key="fig2",
        label_visibility="collapsed"
    )

    st.plotly_chart(
        figures[type2][1],
        theme=None,
        config={"displayModeBar": False}
    )

    st.divider()

    type6 = st.radio(
        "選舉類型", types,
        horizontal=True,
        key="fig6",
        label_visibility="collapsed"
    )

    fig6 = get_fig6(figures[type6][3])

    st.plotly_chart(
        fig6,
        theme=None,
        config={"displayModeBar": False}
    )

    st.divider()

    st.subheader("各縣市選舉得票比例", anchor=False)

    year4 = st.radio(
        "年份", [2014, 2018, 2022, 2026],
        horizontal=True,
        key="year4",
        label_visibility="collapsed"
    )

    type4 = st.radio(
        "選舉類型", types,
        horizontal=True,
        key="fig4",
        label_visibility="collapsed"
    )

    result4 = get_city_votes(year4, type4)
    cities = result4["city"].unique()

    st.caption("紫色：女性｜藍色：男性")

    cols = st.columns(2)

    for i in range(len(cities)):
        city = cities[i]
        city_data = result4[result4["city"] == city]

        fig4 = get_fig4(city_data, city)

        cols[i % 2].plotly_chart(
            fig4,
            theme=None,
            config={"displayModeBar": False},
            key=f"pie_{year4}_{city}"
        )


##第七張
    st.divider()

    st.subheader(
        "2014–2026年各縣市女性首長當選次數",
        anchor=False
    )

    result7 = get_fig7()

    def color_one(value):
        if value == 1:
            return "background-color: #DFD1EE; color: #654184"
        else:
            return ""
    styled_result7 = result7.style.map(
        color_one,
        subset=["2014", "2018", "2022", "2026"]
    )
    st.dataframe(
        styled_result7,
        hide_index=True,
        width="stretch",
        height=810
    )