import requests
import streamlit as st
import pandas as pd
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

st.title("🌦️ 台灣氣象資料 Dashboard")

API_KEY = "CWA-9B8EC981-1891-49B2-8EA8-A84BF57CF47B"
url = f"https://opendata.cwa.gov.tw/api/v1/rest/datastore/F-C0032-001?Authorization={API_KEY}"

# 城市選擇
city_map = {"Taipei": "臺北市", "Taichung": "臺中市", "Kaohsiung": "高雄市"}
LOCATION = st.selectbox("選擇城市", list(city_map.keys()))
city_name = city_map[LOCATION]

# 抓取資料
try:
    res = requests.get(url, verify=False, timeout=10)
    res.raise_for_status()
    data = res.json()
except requests.exceptions.RequestException as e:
    st.error(f"資料抓取失敗: {e}")
    st.stop()

# 找到城市資料
locations = data.get("records", {}).get("location", [])
location_data = next((loc for loc in locations if loc["locationName"] == city_name), None)

if location_data:
    st.subheader(f"📍 {city_name} 36小時天氣預報")

    # 中文欄位對照
    element_map = {
        "Wx": "天氣現象",
        "PoP": "降雨機率",
        "T": "氣溫",
        "MinT": "最低溫度",
        "MaxT": "最高溫度",
        "CI": "舒適度",
    }

    # 建立以時間為 index 的空字典
    weather_dict = {}
    for element in location_data["weatherElement"]:
        name = element.get("elementName")
        display_name = element_map.get(name, name)  # 若找不到對照表就用原名
        for t in element["time"]:
            time_range = t["startTime"] + " ~ " + t["endTime"]
            if time_range not in weather_dict:
                weather_dict[time_range] = {}
            weather_dict[time_range][display_name] = t["parameter"]["parameterName"]

    # 轉成 DataFrame
    df = pd.DataFrame.from_dict(weather_dict, orient="index")
    df.index.name = "時間"
    df = df.fillna("-")  # 缺值用 - 表示
    st.dataframe(df)

else:
    st.warning("找不到該城市的資料，請稍後再試。")


