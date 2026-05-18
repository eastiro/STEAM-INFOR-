"""Steam 游戏库分析可视化"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib

matplotlib.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei']
matplotlib.rcParams['axes.unicode_minus'] = False

df = pd.read_csv('raw_games.csv')

total = len(df)
total_hours = df['playtime_total_hours'].sum()
never = (df['playtime_total_hours'] == 0).sum()

print(f"游戏总数: {total}")
print(f"总时长: {total_hours:.0f} 小时")
print(f"平均时长: {df['playtime_total_hours'].mean():.1f} 小时")
print(f"中位时长: {df['playtime_total_hours'].median():.1f} 小时")
print(f"买来没玩: {never} ({never/total*100:.1f}%)")
print(f"近两周活跃: {(df['playtime_2weeks_hours'] > 0).sum()} 个游戏")

# === 1. 游玩时长 Top 20 ===
top20 = df.nlargest(20, 'playtime_total_hours')
fig, ax = plt.subplots(figsize=(12, 8))
bars = ax.barh(range(len(top20)), top20['playtime_total_hours'])
ax.set_yticks(range(len(top20)))
ax.set_yticklabels(top20['name'])
ax.invert_yaxis()
ax.set_xlabel('游玩时长 (小时)')
ax.set_title('Steam 游玩时长 Top 20')
for bar, val in zip(bars, top20['playtime_total_hours']):
    ax.text(bar.get_width() + 5, bar.get_y() + bar.get_height()/2,
            f'{val:.0f}h', va='center')
plt.tight_layout()
plt.savefig('top20_games.png', dpi=150, bbox_inches='tight')
plt.close()
print("已生成: top20_games.png")

# === 2. 时长远分布 ===
def hours_bucket(h):
    if h == 0: return '0h (没玩过)'
    elif h < 1: return '< 1h'
    elif h < 10: return '1-10h'
    elif h < 50: return '10-50h'
    elif h < 100: return '50-100h'
    else: return '100h+'

df['bucket'] = df['playtime_total_hours'].apply(hours_bucket)
bucket_order = ['0h (没玩过)', '< 1h', '1-10h', '10-50h', '50-100h', '100h+']
bucket_counts = df['bucket'].value_counts().reindex(bucket_order).fillna(0).astype(int)

colors = ['#ff6b6b', '#ffa502', '#ffd93d', '#6bcb77', '#4d96ff', '#6c5ce7']
fig, ax = plt.subplots(figsize=(10, 6))
ax.bar(bucket_order, bucket_counts.values, color=colors, edgecolor='white', linewidth=1.5)
ax.set_xlabel('游玩时长区间')
ax.set_ylabel('游戏数量')
ax.set_title('Steam 游戏库构成 — 时长远分布')
for i, v in enumerate(bucket_counts.values):
    ax.text(i, v + 0.5, str(v), ha='center', fontweight='bold')
plt.tight_layout()
plt.savefig('game_distribution.png', dpi=150, bbox_inches='tight')
plt.close()
print("已生成: game_distribution.png")

# === 3. 最近在玩 ===
recent = df[df['playtime_2weeks_hours'] > 0].sort_values('playtime_2weeks_hours', ascending=False)
if len(recent) > 0:
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.barh(range(len(recent)), recent['playtime_2weeks_hours'].values, color='#4d96ff')
    ax.set_yticks(range(len(recent)))
    ax.set_yticklabels(recent['name'].values)
    ax.invert_yaxis()
    ax.set_xlabel('近两周游玩 (小时)')
    ax.set_title('最近在玩什么')
    plt.tight_layout()
    plt.savefig('recent_games.png', dpi=150, bbox_inches='tight')
    plt.close()
    print("已生成: recent_games.png")
else:
    print("近两周没有游戏记录")

print("\n[OK] 分析完成！")
