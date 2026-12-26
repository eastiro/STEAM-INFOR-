"""Steam 赛博判词生成器 - 多用户版"""

import os

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
import streamlit as st

from steam_api import SteamError, steam_response

matplotlib.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei']
matplotlib.rcParams['axes.unicode_minus'] = False


def get_api_key():
    key = os.getenv("STEAM_API_KEY", "").strip()
    if key:
        return key
    try:
        return st.secrets.get("STEAM_API_KEY", "").strip()
    except FileNotFoundError:
        return ""


def get_steam_id(input_str):
    """支持 Steam ID 数字 / 自定义 URL / 完整个人资料链接"""
    input_str = input_str.strip()

    if input_str.isdigit():
        return input_str

    # 完整链接: https://steamcommunity.com/profiles/7656.../
    if "/profiles/" in input_str:
        return input_str.split("/profiles/")[1].split("/")[0]

    # 自定义 URL: https://steamcommunity.com/id/xxx/
    if "/id/" in input_str:
        vanity = input_str.split("/id/")[1].split("/")[0]
        return resolve_vanity(vanity)

    # 纯 vanity
    return resolve_vanity(input_str)


def resolve_vanity(vanity):
    url = "https://api.steampowered.com/ISteamUser/ResolveVanityURL/v0001/"
    data = steam_response(url, params={"key": API_KEY, "vanityurl": vanity})
    if data.get("success") == 1:
        return data.get("steamid")
    return None


def fetch_player_summary(steam_id):
    url = "https://api.steampowered.com/ISteamUser/GetPlayerSummaries/v0002/"
    data = steam_response(url, params={"key": API_KEY, "steamids": steam_id})
    players = data.get("players", [])
    if players:
        p = players[0]
        return {
            "name": p.get("personaname", "Unknown"),
            "avatar": p.get("avatarmedium", ""),
            "level": fetch_player_level(steam_id),
        }
    return None


def fetch_player_level(steam_id):
    url = "https://api.steampowered.com/IPlayerService/GetSteamLevel/v0001/"
    data = steam_response(url, params={"key": API_KEY, "steamid": steam_id})
    return data.get("player_level", 0)


@st.cache_data(ttl=3600, show_spinner=False)
def fetch_games(steam_id):
    url = "https://api.steampowered.com/IPlayerService/GetOwnedGames/v0001/"
    params = {
        "key": API_KEY, "steamid": steam_id,
        "include_appinfo": True, "include_played_free_games": True,
        "format": "json",
    }
    data = steam_response(url, params=params)
    games = data.get("games", [])
    if not games:
        return pd.DataFrame()
    rows = []
    for g in games:
        rows.append({
            "app_id": g["appid"],
            "name": g.get("name", "Unknown"),
            "playtime_total_minutes": g.get("playtime_forever", 0),
            "playtime_2weeks_minutes": g.get("playtime_2weeks", 0),
        })
    df = pd.DataFrame(rows)
    df["playtime_total_hours"] = (df["playtime_total_minutes"] / 60).round(1)
    df["playtime_2weeks_hours"] = (df["playtime_2weeks_minutes"] / 60).round(1)
    return df


def generate_roast(df, player_name):
    if df.empty:
        return ["库里没有游戏，或者该用户设置了私密资料"]

    total = len(df)
    total_hours = df["playtime_total_hours"].sum()
    never_played = (df["playtime_total_hours"] == 0).sum()
    top_game = df.loc[df["playtime_total_hours"].idxmax()]
    recent = df[df["playtime_2weeks_hours"] > 0]

    roasts = [f"**{player_name}** 的 Steam 赛博判词："]
    roasts.append("---")

    if never_played / total > 0.3:
        roasts.append(f"🏆 **Steam 慈善家** — {total} 个游戏里 {never_played} 个没动过（{never_played/total*100:.0f}%），V 社应该给你发终身勋章")
    elif never_played / total > 0.15:
        roasts.append(f"🏆 **理性消费主义者** — {never_played} 个游戏吃灰中（{never_played/total*100:.0f}%），不算太浪费")
    else:
        roasts.append(f"🏆 **真·玩家** — {total} 个游戏基本都打开过，respect")

    if total_hours > 3000:
        days = total_hours / 24
        roasts.append(f"⏱ **时长战士** — 总时长 {total_hours:.0f}h（{days:.0f} 天），大学三年有一年在打游戏")
    elif total_hours > 1000:
        roasts.append(f"⏱ **硬核玩家** — 总时长 {total_hours:.0f}h，没少花时间")
    else:
        roasts.append(f"⏱ **休闲玩家** — 总时长 {total_hours:.0f}h，现充无疑")

    roasts.append(f"🎯 **本命游戏** — [{top_game['name']}](https://store.steampowered.com/app/{int(top_game['app_id'])}) 玩了 {top_game['playtime_total_hours']:.0f}h，占你总时长的 {top_game['playtime_total_hours']/total_hours*100:.0f}%")

    if len(recent) > 0:
        recent_top = recent.iloc[0]
        roasts.append(f"🔥 **最近在搞** — {recent_top['name']} {recent_top['playtime_2weeks_hours']:.0f}h，上头")
    else:
        roasts.append(f"💤 **退坑预警** — 近两周没怎么打开 Steam，是不是现充了")

    return roasts


def plot_top20(df):
    top20 = df.nlargest(20, "playtime_total_hours")
    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.barh(range(len(top20)), top20["playtime_total_hours"], color="#4d96ff")
    ax.set_yticks(range(len(top20)))
    ax.set_yticklabels(top20["name"])
    ax.invert_yaxis()
    ax.set_xlabel("小时")
    for bar, val in zip(bars, top20["playtime_total_hours"]):
        ax.text(bar.get_width() + 3, bar.get_y() + bar.get_height()/2,
                f"{val:.0f}h", va="center")
    plt.tight_layout()
    return fig


def plot_distribution(df):
    def bucket(h):
        if h == 0: return "没玩过"
        elif h < 1: return "< 1h"
        elif h < 10: return "1-10h"
        elif h < 50: return "10-50h"
        elif h < 100: return "50-100h"
        else: return "100h+"
    df["b"] = df["playtime_total_hours"].apply(bucket)
    order = ["没玩过", "< 1h", "1-10h", "10-50h", "50-100h", "100h+"]
    counts = df["b"].value_counts().reindex(order).fillna(0).astype(int)
    colors = ["#ff6b6b", "#ffa502", "#ffd93d", "#6bcb77", "#4d96ff", "#6c5ce7"]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(order, counts.values, color=colors, edgecolor="white")
    ax.set_ylabel("游戏数")
    for i, v in enumerate(counts.values):
        ax.text(i, v + 0.3, str(v), ha="center", fontweight="bold")
    plt.tight_layout()
    return fig


# ============ UI ============

st.set_page_config(page_title="Steam 赛博判词", layout="centered")

st.title("🎮 Steam 赛博判词生成器")
st.markdown("输入你的 Steam 资料链接或 ID，看看你是什么游戏人格 👇")

# 输入
steam_input = st.text_input("Steam 个人资料链接 / 自定义 ID / Steam64 ID",
    placeholder="例: https://steamcommunity.com/id/xxx 或 76561199201163762")

col1, col2 = st.columns([1, 5])
with col1:
    analyze = st.button("🔮 开始算命", use_container_width=True)

# 初始化 session_state 存对比数据
if "history" not in st.session_state:
    st.session_state.history = []

if analyze and steam_input:
    API_KEY = get_api_key()
    if not API_KEY:
        st.error("请先在环境变量或 Streamlit Secrets 中设置 STEAM_API_KEY。")
        st.stop()
    with st.spinner("正在查询 Steam..."):
        try:
            sid = get_steam_id(steam_input)
            if sid:
                summary = fetch_player_summary(sid)
                df = fetch_games(sid)
        except SteamError as error:
            st.error(str(error))
            st.stop()

    if not sid:
        st.error("没找到这个用户，检查一下链接对不对")
    else:
        if df.empty:
            st.warning("该用户游戏库为空或资料设置为私密，查不了")
        else:
            player_name = summary["name"] if summary else "未知玩家"
            level = summary["level"] if summary else "?"

            # 信息头
            st.success(f"抓到 {player_name} 了！Steam 等级 {level}，共 {len(df)} 个游戏")

            # 判词
            st.subheader("🔮 赛博判词")
            roasts = generate_roast(df, player_name)
            for r in roasts:
                st.markdown(r)

            # 一键复制判词
            roast_text = "\n".join(r.replace("**", "") for r in roasts if not r.startswith("-"))
            st.markdown("")
            st.button("📋 复制判词", on_click=lambda: st.write("手动选中上面文字复制即可"))

            st.divider()

            # 数据
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("游戏数", len(df))
            col2.metric("总时长", f"{df['playtime_total_hours'].sum():.0f}h")
            col3.metric("Steam 等级", level)
            col4.metric("吃灰率", f"{(df['playtime_total_hours']==0).mean()*100:.0f}%")

            tab1, tab2 = st.tabs(["🏆 Top 20", "📦 库构成"])
            with tab1:
                st.pyplot(plot_top20(df))
            with tab2:
                st.pyplot(plot_distribution(df))

            # 存起来用于对比
            st.session_state.history.append({
                "name": player_name,
                "games": len(df),
                "hours": df["playtime_total_hours"].sum(),
                "never": (df["playtime_total_hours"] == 0).sum(),
            })

# === 对比功能 ===
if len(st.session_state.history) >= 2:
    st.divider()
    st.subheader("⚔️ 多人 PK 排行榜")
    ranking = sorted(st.session_state.history, key=lambda x: x["hours"], reverse=True)
    rank_df = pd.DataFrame(ranking)
    rank_df.columns = ["玩家", "游戏数", "总时长(h)", "吃灰数"]
    rank_df.index = range(1, len(rank_df) + 1)
    rank_df.index.name = "排名"
    st.dataframe(rank_df, use_container_width=True)

    # 对比雷达
    if len(rank_df) >= 2:
        top_names = rank_df["玩家"].head(3).tolist()
        st.markdown(f"当前前 3：{' vs '.join(top_names)}，你的朋友被你甩在后面了")

st.caption("数据来源: Steam Web API · 输入其他人的 Steam ID 可查看和对比")
