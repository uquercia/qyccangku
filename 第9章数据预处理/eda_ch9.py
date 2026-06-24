# -*- coding: utf-8 -*-
"""
第9章数据集 - 探索性数据分析（EDA）
CelebA人脸属性数据集: 数据分布图、相关性热力图等
"""

import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROCESSED_DIR = os.path.join(BASE_DIR, "processed_data")
FIG_DIR = os.path.join(BASE_DIR, "figures")
os.makedirs(FIG_DIR, exist_ok=True)

# 加载数据
print("加载数据...")
df = pd.read_csv(os.path.join(PROCESSED_DIR, "celeba_merged_cleaned.csv"), encoding="utf-8-sig")
print(f"数据规模: {df.shape}")

# 属性列名
attr_names = ['5_o_Clock_Shadow', 'Arched_Eyebrows', 'Attractive', 'Bags_Under_Eyes',
              'Bald', 'Bangs', 'Big_Lips', 'Big_Nose', 'Black_Hair', 'Blond_Hair',
              'Blurry', 'Brown_Hair', 'Bushy_Eyebrows', 'Chubby', 'Double_Chin',
              'Eyeglasses', 'Goatee', 'Gray_Hair', 'Heavy_Makeup', 'High_Cheekbones',
              'Male', 'Mouth_Slightly_Open', 'Mustache', 'Narrow_Eyes', 'No_Beard',
              'Oval_Face', 'Pale_Skin', 'Pointy_Nose', 'Receding_Hairline', 'Rosy_Cheeks',
              'Sideburns', 'Smiling', 'Straight_Hair', 'Wavy_Hair', 'Wearing_Earrings',
              'Wearing_Hat', 'Wearing_Lipstick', 'Wearing_Necklace', 'Wearing_Necktie', 'Young']

geo_features = ["x1", "y1", "width", "height", "face_area", "aspect_ratio",
                "eye_distance", "mouth_width", "nose_to_eyes"]

# ============================================================
# 图1: 40个属性的正例比例
# ============================================================
print("绘制图1: 属性正例比例...")
fig, ax = plt.subplots(figsize=(14, 7))
positive_rates = df[attr_names].mean().sort_values(ascending=False)
colors = ["mediumseagreen" if v > 0.5 else "steelblue" if v > 0.2 else "salmon" for v in positive_rates.values]
bars = ax.barh(range(len(positive_rates)), positive_rates.values, color=colors)
ax.set_yticks(range(len(positive_rates)))
ax.set_yticklabels(positive_rates.index, fontsize=8)
ax.set_xlabel("正例比例")
ax.set_title("CelebA 40个属性正例比例（0/1编码）")
ax.invert_yaxis()
# 标注数值
for i, v in enumerate(positive_rates.values):
    ax.text(v + 0.005, i, f"{v:.2%}", va="center", fontsize=7)
plt.tight_layout()
plt.savefig(os.path.join(FIG_DIR, "01_属性正例比例.png"), dpi=150)
plt.close()
print("  -> 01_属性正例比例.png")

# ============================================================
# 图2: 属性相关性热力图
# ============================================================
print("绘制图2: 属性相关性热力图...")
corr = df[attr_names].corr()
fig, ax = plt.subplots(figsize=(16, 14))
im = ax.imshow(corr.values, cmap="RdBu_r", vmin=-1, vmax=1, aspect="auto")
ax.set_xticks(range(len(attr_names)))
ax.set_yticks(range(len(attr_names)))
ax.set_xticklabels(attr_names, rotation=90, fontsize=6)
ax.set_yticklabels(attr_names, fontsize=6)
plt.colorbar(im, ax=ax, shrink=0.7, label="Pearson r")
ax.set_title("CelebA 40属性相关性热力图")
plt.tight_layout()
plt.savefig(os.path.join(FIG_DIR, "02_属性相关性热力图.png"), dpi=150)
plt.close()
print("  -> 02_属性相关性热力图.png")

# ============================================================
# 图3: 几何特征分布
# ============================================================
print("绘制图3: 几何特征分布...")
plot_geo = ["width", "height", "face_area", "aspect_ratio", "eye_distance", "mouth_width"]
fig, axes = plt.subplots(2, 3, figsize=(15, 9))
axes = axes.flatten()
for i, col in enumerate(plot_geo):
    ax = axes[i]
    data = df[col].dropna()
    # 截断极端值用于可视化
    q99 = data.quantile(0.99)
    data_clip = data[data <= q99]
    ax.hist(data_clip, bins=50, color="steelblue", edgecolor="white", alpha=0.8)
    ax.set_title(col, fontsize=11)
    ax.set_xlabel("值")
    ax.set_ylabel("频数")
    mean_val = data.mean()
    ax.axvline(mean_val, color="red", linestyle="--", linewidth=1, label=f"均值={mean_val:.1f}")
    ax.legend(fontsize=8)
plt.suptitle("几何特征分布（截断至99分位）", fontsize=13, y=1.01)
plt.tight_layout()
plt.savefig(os.path.join(FIG_DIR, "03_几何特征分布.png"), dpi=150, bbox_inches="tight")
plt.close()
print("  -> 03_几何特征分布.png")

# ============================================================
# 图4: 几何特征箱线图
# ============================================================
print("绘制图4: 几何特征箱线图...")
fig, axes = plt.subplots(1, 4, figsize=(16, 5))
for i, col in enumerate(["width", "height", "eye_distance", "mouth_width"]):
    ax = axes[i]
    data = df[col].dropna()
    q01, q99 = data.quantile(0.01), data.quantile(0.99)
    data_clip = data[(data >= q01) & (data <= q99)]
    bp = ax.boxplot(data_clip, patch_artist=True,
                    boxprops=dict(facecolor="lightskyblue"))
    ax.set_title(col, fontsize=10)
    ax.set_ylabel("值")
plt.suptitle("几何特征箱线图（截断至1-99分位）", fontsize=12)
plt.tight_layout()
plt.savefig(os.path.join(FIG_DIR, "04_几何特征箱线图.png"), dpi=150)
plt.close()
print("  -> 04_几何特征箱线图.png")

# ============================================================
# 图5: 性别与属性的关系
# ============================================================
print("绘制图5: 性别与属性关系...")
fig, ax = plt.subplots(figsize=(14, 7))
male_mask = df["Male"] == 1
female_mask = df["Male"] == 0
selected_attrs = ["Attractive", "Heavy_Makeup", "Wearing_Lipstick", "Wearing_Earrings",
                  "Big_Nose", "Bald", "Goatee", "Mustache", "Sideburns", "No_Beard",
                  "Smiling", "Young", "High_Cheekbones", "Blond_Hair", "Eyeglasses"]
male_rates = df.loc[male_mask, selected_attrs].mean()
female_rates = df.loc[female_mask, selected_attrs].mean()

x = np.arange(len(selected_attrs))
w = 0.35
ax.bar(x - w/2, male_rates.values, w, label="Male", color="steelblue", alpha=0.8)
ax.bar(x + w/2, female_rates.values, w, label="Female", color="salmon", alpha=0.8)
ax.set_xticks(x)
ax.set_xticklabels(selected_attrs, rotation=45, ha="right", fontsize=9)
ax.set_ylabel("正例比例")
ax.set_title("男性 vs 女性：部分属性正例比例对比")
ax.legend()
plt.tight_layout()
plt.savefig(os.path.join(FIG_DIR, "05_性别属性对比.png"), dpi=150)
plt.close()
print("  -> 05_性别属性对比.png")

# ============================================================
# 图6: 正面属性计数分布
# ============================================================
print("绘制图6: 正面属性计数分布...")
fig, ax = plt.subplots(figsize=(10, 5))
counts = df["positive_attr_count"].value_counts().sort_index()
ax.bar(counts.index, counts.values, color="teal", edgecolor="white", alpha=0.8)
ax.set_xlabel("正面属性个数")
ax.set_ylabel("样本数")
ax.set_title("每张人脸的正面属性数量分布")
mean_val = df["positive_attr_count"].mean()
ax.axvline(mean_val, color="red", linestyle="--", label=f"均值={mean_val:.1f}")
ax.legend()
plt.tight_layout()
plt.savefig(os.path.join(FIG_DIR, "06_正面属性计数分布.png"), dpi=150)
plt.close()
print("  -> 06_正面属性计数分布.png")

# ============================================================
# 图7: 身份频率分布
# ============================================================
print("绘制图7: 身份频率分布...")
fig, ax = plt.subplots(figsize=(10, 5))
id_freq = df.groupby("identity_id").size()
ax.hist(id_freq.values, bins=35, color="mediumpurple", edgecolor="white", alpha=0.8)
ax.set_xlabel("每个身份的图片数量")
ax.set_ylabel("身份数")
ax.set_title("身份频率分布")
ax.axvline(id_freq.mean(), color="red", linestyle="--", label=f"均值={id_freq.mean():.1f}")
ax.legend()
plt.tight_layout()
plt.savefig(os.path.join(FIG_DIR, "07_身份频率分布.png"), dpi=150)
plt.close()
print("  -> 07_身份频率分布.png")

# ============================================================
# 图8: 人脸面积 vs 双眼间距 散点图
# ============================================================
print("绘制图8: 面积 vs 眼距散点图...")
fig, ax = plt.subplots(figsize=(8, 6))
sample = df.sample(n=5000, random_state=42)
scatter = ax.scatter(sample["face_area"], sample["eye_distance"],
                     c=sample["Male"], cmap="coolwarm", alpha=0.3, s=10, edgecolors="none")
ax.set_xlabel("人脸面积 (width × height)")
ax.set_ylabel("双眼间距")
ax.set_title("人脸面积 vs 双眼间距（按性别着色）")
plt.colorbar(scatter, ax=ax, label="Male(1)/Female(0)")
plt.tight_layout()
plt.savefig(os.path.join(FIG_DIR, "08_面积vs眼距散点.png"), dpi=150)
plt.close()
print("  -> 08_面积vs眼距散点.png")

print(f"\n所有图表已保存至: {FIG_DIR}")
print("EDA完成。")
