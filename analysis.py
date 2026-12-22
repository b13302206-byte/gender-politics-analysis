from pathlib import Path
import pandas as pd
import plotly.express as px

ROOT = Path(__file__).resolve().parent
df = pd.read_csv(ROOT / "candidates_1994_2026.csv")
years = [2014, 2018, 2022, 2026]
df = df[df["year"].isin(years)]

#分成全國/直轄市/縣市#
def filter_cities(type_of_cities):

    if type_of_cities == "直轄市":
        data = df[df["office_type"] == "直轄市長"]
    elif type_of_cities == "縣市":
        data = df[df["office_type"] == "縣市長"]
    else:
        data = df
    return data

#蒐集候選人/當選人名稱
def get_names(data):
    names = []

    for city in data["city"].unique():
        city_data = data[data["city"] == city]
        names.append(city + "：" + "、".join(city_data["name"]))

    return "<br>".join(names)

def get_fig123(type_of_cities):

    selected_data = filter_cities(type_of_cities)
    ##建list#
    female_can = []
    male_can = []
    female_elect = []
    male_elect = []
    female_can_share = []
    female_elect_share = []
    female_vote_share = []
    male_vote_share = []
    female_can_names = []
    male_can_names = []
    female_elect_names = []
    male_elect_names = []
    can_hover = []
    elect_hover = []
    vote_hover = []
    vote_count_hover = []

    for i in range(len(years)):
        year = years[i]
        data = selected_data[selected_data["year"] == year]
        female = data[data["gender"] == "女"]
        male = data[data["gender"] == "男"]
        female_can_names.append(get_names(female))
        male_can_names.append(get_names(male))

        female_elect_names.append(
            get_names(female[female["elected"] == 1])
        )

        male_elect_names.append(
            get_names(male[male["elected"] == 1])
        )

        #參選人數加總
        female_can.append(len(female))
        male_can.append(len(male))

        #當選人數加總
        female_elect.append(female["elected"].sum())
        male_elect.append(male["elected"].sum())

        #女性參選比例
        female_can_share.append(
            len(female) / len(data) * 100
        )

        #女性當選人比例
        female_elect_share.append(
            female["elected"].sum() / data["elected"].sum() * 100
        )

    #所有候選人的總得票數
        total_votes = data["votes"].sum()
        #算女性得票數(fig2懸停用)
        vote_count_hover.append(
        f"女性得票數：{female['votes'].sum():,} 票<br>"
        f"總得票數：{total_votes:,} 票"
        )

        #男女候選人得票比例
        female_vote_share.append(
        female["votes"].sum() / total_votes * 100
        )
        male_vote_share.append(
        male["votes"].sum() / total_votes * 100
        )

        #參選比例懸停內容
        can_hover.append(
            f"女性參選人共 {len(female)} 人<br>"
            f"總參選人共 {len(data)} 人"
        )

        #當選比例懸停內容
        elect_hover.append(
            f"女性當選人共 {female['elected'].sum()} 人<br>"
            f"總當選人共 {data['elected'].sum()} 人"
        )

        #得票比例懸停內容
        vote_names = []

        for city in female["city"].unique():
            city_data = female[female["city"] == city]
            names = []

            for j in range(len(city_data)):
                name = city_data.iloc[j]["name"]
                vote_share = city_data.iloc[j]["vote_share_pct"]

                names.append(f"{name} ({vote_share:.1f}%)")

            vote_names.append(city + "：" + "、".join(names))
        vote_hover.append("<br>".join(vote_names))

    ##第一張：男女參選和當選人數比較(長調圖)
    result1 = pd.DataFrame({
        "年份": years,
        "女性參選人數": female_can,
        "女性當選人數": female_elect,
        "男性參選人數": male_can,
        "男性當選人數": male_elect
    })
    print(result1)

    fig1 = px.bar(
        result1,
        x="年份",
        y=[
            "女性參選人數",
            "女性當選人數",
            "男性參選人數",
            "男性當選人數"
        ],
        barmode="group",
        text_auto=True,
        title=f"{type_of_cities}歷年男女參選及當選人數",
        color_discrete_sequence=[
            "#C9B5DF",
            "#8058A5",
            "#A8C9D8",
            "#4A8094"
        ]
    )
    fig1.update_xaxes(type="category")
    fig1.update_traces(textposition="outside")
    fig1.update_layout(yaxis_title="人數")
    fig1.data[0].customdata = female_can_names
    fig1.data[1].customdata = female_elect_names
    fig1.data[2].customdata = male_can_names
    fig1.data[3].customdata = male_elect_names
    fig1.update_traces(
        hovertemplate="%{customdata}<extra></extra>"
    )


    ##第二張：男女平均得票率(堆疊長條圖)
    result2 = pd.DataFrame({
        "年份": years,
        "女性得票比例": female_vote_share,
        "男性得票比例": male_vote_share
    })
    print(result2.round(2))

    fig2 = px.bar(
        result2,
        x="年份",
        y=["女性得票比例", "男性得票比例"],
        barmode="stack",
        text_auto=".1f",
        title=f"{type_of_cities}歷年男女候選人得票比例",
        color_discrete_sequence=["#8058A5", "#4A8094"]
    )

    fig2.update_xaxes(type="category")
    fig2.update_yaxes(range=[0, 100], ticksuffix="%")
    fig2.update_traces(
    customdata=vote_count_hover,
    hovertemplate="%{customdata}<extra></extra>"
    )



    ##第三張：女性參選比例和當選人比例+得票比例(折線圖)
    result3 = pd.DataFrame({
        "年份": years,
        "女性參選比例": female_can_share,
        "女性當選人比例": female_elect_share,
        "女性得票比例": female_vote_share
    })
    print(result3)
    fig3 = px.line(
        result3,
        x="年份",
        y=["女性參選比例", "女性當選人比例", "女性得票比例"],
        markers=True,
        title=f"{type_of_cities}歷年女性政治參與、得票、代表性變化",
        color_discrete_sequence=["#8058A5", "#D89C60", "#16701C"]
    )
    fig3.update_xaxes(type="category")
    fig3.update_yaxes(ticksuffix="%")
    fig3.update_layout(yaxis_title="比例",)
    fig3.data[0].customdata = can_hover
    fig3.data[1].customdata = elect_hover
    fig3.data[2].customdata = vote_hover
    fig3.update_traces(
        hovertemplate="%{customdata}<extra></extra>"
    )

    return fig1, fig2, fig3, result1

##第四張：各縣市得票比例分析(圓餅圖)
#年份/直轄市vs縣市vs全國#
def get_city_votes(year, type_of_cities="全國"):
    data = filter_cities(type_of_cities)
    data = data[data["year"] == year]

    return data

#畫成圓餅圖#
def get_fig4(city_data, city):

    fig4 = px.pie(
        city_data,
        names="name",
        values="votes",
        color="gender",
        color_discrete_map={
            "女": "#8058A5",
            "男": "#4A8094"
        },
        title=city
    )

    fig4.update_traces(
        textinfo="label+percent",
        texttemplate="%{label}<br>%{percent:.1%}",
        textposition="auto",
        textfont_size=16,
        hovertemplate=None,
        hoverinfo="skip",
        marker=dict(line=dict(color="white", width=1.5))
    )

    fig4.update_layout(
        height=550,
        showlegend=False,
        margin=dict(l=20, r=20, t=50, b=20)
    )
    return fig4

##第五張：政黨推薦候選人比例分析
parties = [
    "中國國民黨",
    "民主進步黨",
    "台灣民眾黨",
    "無黨籍及未經政黨推薦",
    "其他政黨"
]
def get_fig5(type_of_cities):
    party_data = filter_cities(type_of_cities)
    party_result = []
    #加總政黨女性候選人人數/推薦女性比例/女性姓名
    for year in years:

        year_data = party_data[party_data["year"] == year]
        party_can = {}
        party_female_can = {}
        party_female_names = {}

        for party in parties:
            party_can[party] = 0
            party_female_can[party] = 0
            party_female_names[party] = []

        for i in range(len(year_data)):

            party = year_data.iloc[i]["party"]
            gender = year_data.iloc[i]["gender"]

            if party == "中國國民黨":
                category = "中國國民黨"
            elif party == "民主進步黨":
                category = "民主進步黨"
            elif party == "台灣民眾黨":
                category = "台灣民眾黨"
            elif party == "無黨籍及未經政黨推薦":
                category = "無黨籍及未經政黨推薦"
            else:
                category = "其他政黨"

            party_can[category] += 1
            if gender == "女":
                party_female_can[category] += 1
                party_female_names[category].append(
                    year_data.iloc[i]["name"]
                )

        for party in parties:

            total_can = party_can[party]
            female_can = party_female_can[party]

            if total_can == 0:
                share = None
                label = ""
            else:
                share = female_can / total_can * 100
                label = f"女{female_can}/共{total_can}"

            party_result.append({
                "年份": year,
                "政黨": party,
                "候選人數": total_can,
                "女性候選人數": female_can,
                "女性推薦比例": share,
                "人數標籤": label,
                "女性候選人姓名": "、".join(party_female_names[party]),
            })

    result5 = pd.DataFrame(party_result)
    print(result5)

    #折線圖輸出
    fig5 = px.line(
        result5,
        x="年份",
        y="女性推薦比例",
        color="政黨",
        markers=True,
        text="人數標籤",
        title=f"{type_of_cities}各政黨女性候選人推薦比例",
        color_discrete_sequence=[
            "#4169A1",
            "#278354",
            "#24B5B5",
            "#999999",
            "#D89C60"
        ],
        custom_data=["政黨", "女性候選人姓名"],
    )

    fig5.update_traces(
    textposition="top center",
    hovertemplate="%{customdata[0]}<br>候選人姓名：%{customdata[1]}<extra></extra>"
    )
    fig5.update_xaxes(type="category")
    fig5.update_yaxes(range=[0, 115], ticksuffix="%")
    fig5.update_layout(height=600)
    return fig5

##第六張：男女當選率比較(折線圖)
def get_fig6(result1):
    female_elect_rate = (
        result1["女性當選人數"] / result1["女性參選人數"] * 100
    )
    male_elect_rate = (
        result1["男性當選人數"] / result1["男性參選人數"] * 100
    )
    #試輸出表
    result6 = pd.DataFrame({
        "年份": years,
        "女性當選率": female_elect_rate,
        "男性當選率": male_elect_rate
    })
    print(result6.round(2))

    #折線圖
    fig6 = px.line(
        result6,
        x="年份",
        y=["女性當選率", "男性當選率"],
        markers=True,
        title="歷年男女候選人當選率比較",
        color_discrete_sequence=["#8058A5", "#4A8094"]
    )

    fig6.update_traces(
        mode="lines+markers+text",
        texttemplate="%{y:.1f}%",
        textposition="top center"
    )

    fig6.update_xaxes(type="category")
    fig6.update_yaxes(range=[0, 60], ticksuffix="%")
    fig6.update_layout(yaxis_title="當選率")
    fig6.data[0].customdata = result1[
        ["女性當選人數", "女性參選人數"]
    ].values

    fig6.data[1].customdata = result1[
        ["男性當選人數", "男性參選人數"]
    ].values

    fig6.update_traces(
        hovertemplate=(
            "當選人數：%{customdata[0]} 人<br>"
            "參選人數：%{customdata[1]} 人"
            "<extra></extra>"
        )
    )
    return fig6

##第七張：各縣市女性當選次數比較
def get_fig7():
    cities = [
        "臺北市", "新北市", "基隆市", "桃園市",
        "新竹市", "新竹縣", "苗栗縣",
        "臺中市", "彰化縣", "南投縣", "雲林縣",
        "嘉義市", "嘉義縣", "臺南市", "高雄市", "屏東縣",
        "宜蘭縣", "花蓮縣", "臺東縣",
        "澎湖縣", "金門縣", "連江縣"
    ]

    city_result = []

    for city in cities:
        row = {"縣市": city}
        total = 0

        for year in years:
            data = df[
                (df["city"] == city) &
                (df["year"] == year)
            ]

            female = data[data["gender"] == "女"]
            elect = female["elected"].sum()

            row[str(year)] = elect
            total += elect

        row["合計"] = total
        city_result.append(row)

    result7 = pd.DataFrame(city_result)
    return result7