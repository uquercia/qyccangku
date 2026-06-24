# -*- coding: utf-8 -*-
"""
第9章数据集 - 数据获取与预处理
CelebA人脸属性数据集（标注文件）
任务：数据导入、清洗、缺失值处理、异常值处理、特征工程与特征选择
"""

import os
import pandas as pd
import numpy as np

# ===================== 路径配置 =====================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(os.path.dirname(BASE_DIR), "第9章 数据集")
OUTPUT_DIR = BASE_DIR

# ============================================================
# 1. 获取/导入原始数据集
# ============================================================
print("=" * 70)
print("步骤1：获取/导入原始数据集")
print("=" * 70)

# 1.1 加载属性标注文件 (list_attr_celeba.txt)
# 第1行: 总数, 第2行: 属性名, 第3行起: 数据
attr_path = os.path.join(DATA_DIR, "list_attr_celeba.txt")
with open(attr_path, "r", encoding="utf-8") as f:
    n_samples = int(f.readline().strip())
    attr_names = f.readline().strip().split()
print(f"属性文件声明样本数: {n_samples}")
print(f"属性数量: {len(attr_names)}")
print(f"属性列表: {attr_names}")

attr_df = pd.read_csv(attr_path, sep=r"\s+", skiprows=2, header=None,
                       names=["image_id"] + attr_names)
print(f"属性数据加载完成: {attr_df.shape}")

# 1.2 加载身份标注文件 (identity_CelebA.txt)
identity_df = pd.read_csv(os.path.join(DATA_DIR, "identity_CelebA.txt"),
                          sep=r"\s+", header=None, names=["image_id", "identity_id"])
print(f"身份数据加载完成: {identity_df.shape}")

# 1.3 加载人脸边界框文件 (list_bbox_celeba.txt)
bbox_path = os.path.join(DATA_DIR, "list_bbox_celeba.txt")
bbox_df = pd.read_csv(bbox_path, sep=r"\s+", skiprows=2, header=None,
                       names=["image_id", "x1", "y1", "width", "height"])
print(f"边界框数据加载完成: {bbox_df.shape}")

# 1.4 加载对齐关键点文件 (list_landmarks_align_celeba.txt)
landmark_path = os.path.join(DATA_DIR, "list_landmarks_align_celeba.txt")
landmark_cols = ["image_id", "lefteye_x", "lefteye_y", "righteye_x", "righteye_y",
                 "nose_x", "nose_y", "leftmouth_x", "leftmouth_y",
                 "rightmouth_x", "rightmouth_y"]
landmark_df = pd.read_csv(landmark_path, sep=r"\s+", skiprows=2, header=None,
                           names=landmark_cols)
print(f"关键点数据加载完成: {landmark_df.shape}")
print()


# ============================================================
# 2. 数据清洗（去重、格式统一）
# ============================================================
print("=" * 70)
print("步骤2：数据清洗（去重、格式统一）")
print("=" * 70)

def clean_df(df, name):
    n_before = len(df)
    # 去除完全重复行
    df = df.drop_duplicates().reset_index(drop=True)
    n_after = len(df)
    print(f"  [{name}] 完全去重: {n_before} -> {n_after} (删除 {n_before - n_after} 条)")

    # 按 image_id 去重（保留首次出现）
    dup_img = df.duplicated(subset=["image_id"], keep="first")
    n_img_dup = dup_img.sum()
    df = df[~dup_img].reset_index(drop=True)
    print(f"  [{name}] image_id去重: 删除 {n_img_dup} 条")

    # 统一 image_id 格式：去除空格
    df["image_id"] = df["image_id"].str.strip()
    return df

attr_df = clean_df(attr_df, "属性表")
identity_df = clean_df(identity_df, "身份表")
bbox_df = clean_df(bbox_df, "边界框表")
landmark_df = clean_df(landmark_df, "关键点表")
print()


# ============================================================
# 3. 处理缺失值
# ============================================================
print("=" * 70)
print("步骤3：处理缺失值")
print("=" * 70)

def report_missing(df, name):
    total_miss = df.isnull().sum().sum()
    print(f"  [{name}] 总缺失值: {total_miss}")
    if total_miss > 0:
        miss_cols = df.isnull().sum()
        miss_cols = miss_cols[miss_cols > 0]
        for col, cnt in miss_cols.items():
            print(f"    {col}: {cnt} ({cnt/len(df)*100:.2f}%)")
    return total_miss

miss_attr = report_missing(attr_df, "属性表")
miss_id = report_missing(identity_df, "身份表")
miss_bbox = report_missing(bbox_df, "边界框表")
miss_lm = report_missing(landmark_df, "关键点表")

# 属性表缺失值处理：属性值只有 -1 和 1，若存在其他值或NaN
if miss_attr > 0:
    # 对属性列用众数填充
    for col in attr_names:
        if attr_df[col].isnull().any():
            mode_val = attr_df[col].mode()[0]
            attr_df[col] = attr_df[col].fillna(mode_val)
            print(f"  属性列 {col} 缺失值用众数 {mode_val} 填充")

# 边界框缺失值处理：用中位数填充
if miss_bbox > 0:
    for col in ["x1", "y1", "width", "height"]:
        if bbox_df[col].isnull().any():
            median_val = bbox_df[col].median()
            bbox_df[col] = bbox_df[col].fillna(median_val)
            print(f"  边界框列 {col} 缺失值用中位数 {median_val} 填充")

# 关键点缺失值处理：用中位数填充
if miss_lm > 0:
    for col in landmark_cols[1:]:
        if landmark_df[col].isnull().any():
            median_val = landmark_df[col].median()
            landmark_df[col] = landmark_df[col].fillna(median_val)

# 身份标注缺失：删除
if miss_id > 0:
    identity_df = identity_df.dropna().reset_index(drop=True)

print(f"\n缺失值处理后:")
report_missing(attr_df, "属性表")
report_missing(identity_df, "身份表")
report_missing(bbox_df, "边界框表")
report_missing(landmark_df, "关键点表")
print()


# ============================================================
# 4. 检测并处理异常值
# ============================================================
print("=" * 70)
print("步骤4：检测并处理异常值")
print("=" * 70)

# 4.1 属性值异常检测：应只包含 -1 和 1
print("\n--- 属性值异常检测 ---")
for col in attr_names:
    unique_vals = set(attr_df[col].unique())
    if unique_vals != {-1, 1}:
        print(f"  [异常] {col} 包含非标准值: {unique_vals}")
        # 将非标准值映射为 -1 或 1
        attr_df[col] = attr_df[col].apply(lambda x: 1 if x >= 0 else -1)
print(f"  属性值检查完成，所有列均为 {{-1, 1}} 编码")

# 4.2 边界框异常检测
print("\n--- 边界框异常检测 ---")
bbox_numeric = bbox_df[["x1", "y1", "width", "height"]]
print(f"  边界框统计:")
print(bbox_numeric.describe().to_string())

# 检测负值
neg_mask = (bbox_df["x1"] < 0) | (bbox_df["y1"] < 0) | (bbox_df["width"] <= 0) | (bbox_df["height"] <= 0)
n_neg = neg_mask.sum()
print(f"\n  负值/零值异常: {n_neg} 条")
if n_neg > 0:
    # 宽度/高度为0或负的设为中位数
    for col in ["width", "height"]:
        bad = bbox_df[col] <= 0
        if bad.any():
            bbox_df.loc[bad, col] = bbox_df[col].median()

# IQR异常检测
for col in ["width", "height"]:
    Q1 = bbox_df[col].quantile(0.25)
    Q3 = bbox_df[col].quantile(0.75)
    IQR = Q3 - Q1
    lower = Q1 - 3 * IQR
    upper = Q3 + 3 * IQR
    outliers = ((bbox_df[col] < lower) | (bbox_df[col] > upper)).sum()
    print(f"  {col} IQR异常(3倍): {outliers} 条 (范围 [{lower:.0f}, {upper:.0f}])")

# 4.3 关键点坐标异常检测
print("\n--- 关键点坐标异常检测 ---")
lm_numeric = landmark_df.drop(columns=["image_id"])
print(f"  关键点坐标统计:")
print(lm_numeric.describe().to_string())

# 检测负坐标
neg_coords = (lm_numeric < 0).sum().sum()
print(f"\n  负坐标值: {neg_coords} 个")
if neg_coords > 0:
    for col in lm_numeric.columns:
        bad = landmark_df[col] < 0
        if bad.any():
            landmark_df.loc[bad, col] = landmark_df[col].median()

# 4.4 身份标签异常
print("\n--- 身份标签异常检测 ---")
id_counts = identity_df["identity_id"].value_counts()
print(f"  总身份数: {identity_df['identity_id'].nunique()}")
print(f"  每个身份平均图片数: {id_counts.mean():.1f}")
print(f"  身份图片数范围: [{id_counts.min()}, {id_counts.max()}]")
single_ids = (id_counts == 1).sum()
print(f"  仅1张图片的身份: {single_ids} 个")
print()


# ============================================================
# 5. 特征工程与特征选择
# ============================================================
print("=" * 70)
print("步骤5：特征工程与特征选择")
print("=" * 70)

# 合并所有表为一个大表
print("\n--- 数据表合并 ---")
merged_df = attr_df.copy()
merged_df = merged_df.merge(identity_df, on="image_id", how="left")
merged_df = merged_df.merge(bbox_df, on="image_id", how="left")
merged_df = merged_df.merge(landmark_df, on="image_id", how="left")
print(f"合并后数据: {merged_df.shape}")

# 5.1 属性编码转换：-1/1 -> 0/1
print("\n--- 属性编码转换 (-1/1 -> 0/1) ---")
for col in attr_names:
    merged_df[col] = (merged_df[col] + 1) // 2
print(f"  转换完成，属性值范围: [0, 1]")

# 5.2 构建衍生特征
print("\n--- 构建衍生特征 ---")

# 人脸面积
merged_df["face_area"] = merged_df["width"] * merged_df["height"]
print(f"  face_area: 均值={merged_df['face_area'].mean():.0f}")

# 人脸宽高比
merged_df["aspect_ratio"] = merged_df["width"] / merged_df["height"].replace(0, np.nan)
merged_df["aspect_ratio"] = merged_df["aspect_ratio"].fillna(merged_df["aspect_ratio"].median())
print(f"  aspect_ratio: 均值={merged_df['aspect_ratio'].mean():.3f}")

# 双眼间距
merged_df["eye_distance"] = np.sqrt(
    (merged_df["righteye_x"] - merged_df["lefteye_x"])**2 +
    (merged_df["righteye_y"] - merged_df["lefteye_y"])**2
)
print(f"  eye_distance: 均值={merged_df['eye_distance'].mean():.1f}")

# 嘴巴宽度
merged_df["mouth_width"] = np.sqrt(
    (merged_df["rightmouth_x"] - merged_df["leftmouth_x"])**2 +
    (merged_df["rightmouth_y"] - merged_df["leftmouth_y"])**2
)
print(f"  mouth_width: 均值={merged_df['mouth_width'].mean():.1f}")

# 鼻子到双眼中点的距离（面部纵向比例）
merged_df["nose_to_eyes"] = np.sqrt(
    (merged_df["nose_x"] - (merged_df["lefteye_x"] + merged_df["righteye_x"]) / 2)**2 +
    (merged_df["nose_y"] - (merged_df["lefteye_y"] + merged_df["righteye_y"]) / 2)**2
)
print(f"  nose_to_eyes: 均值={merged_df['nose_to_eyes'].mean():.1f}")

# 正面属性计数（40个属性中有多少为正）
merged_df["positive_attr_count"] = merged_df[attr_names].sum(axis=1)
print(f"  positive_attr_count: 均值={merged_df['positive_attr_count'].mean():.1f}")

# 每个身份的图片数（作为身份频率特征）
id_freq = identity_df["identity_id"].value_counts().rename("id_frequency")
merged_df = merged_df.merge(id_freq, left_on="identity_id", right_index=True, how="left")
merged_df["id_frequency"] = merged_df["id_frequency"].fillna(1).astype(int)
print(f"  id_frequency: 均值={merged_df['id_frequency'].mean():.1f}")

# 5.3 特征选择
print("\n--- 特征选择 ---")
# 属性特征（40个二值属性）
attr_features = attr_names
# 几何特征
geo_features = ["x1", "y1", "width", "height", "face_area", "aspect_ratio",
                "eye_distance", "mouth_width", "nose_to_eyes"]
# 统计特征
stat_features = ["positive_attr_count", "id_frequency"]

all_features = attr_features + geo_features + stat_features
print(f"  属性特征: {len(attr_features)} 个")
print(f"  几何特征: {len(geo_features)} 个")
print(f"  统计特征: {len(stat_features)} 个")
print(f"  总特征数: {len(all_features)} 个")

# 属性间相关性（找高相关属性对）
print("\n--- 高相关属性对 (|r|>0.3) ---")
attr_corr = merged_df[attr_names].corr()
high_corr_pairs = []
for i in range(len(attr_names)):
    for j in range(i+1, len(attr_names)):
        r = attr_corr.iloc[i, j]
        if abs(r) > 0.3:
            high_corr_pairs.append((attr_names[i], attr_names[j], round(r, 3)))
high_corr_pairs.sort(key=lambda x: abs(x[2]), reverse=True)
for a, b, r in high_corr_pairs[:10]:
    print(f"  {a:25s} <-> {b:25s}: r={r}")

print(f"\n共发现 {len(high_corr_pairs)} 对高相关属性对（可在建模时考虑降维或删除冗余特征）")
print()


# ============================================================
# 汇总输出
# ============================================================
print("=" * 70)
print("数据预处理完成 - 汇总")
print("=" * 70)
print(f"总样本数: {len(merged_df)}")
print(f"总特征数: {len(all_features)}")
print(f"  - 40个面部属性特征 (0/1编码)")
print(f"  - {len(geo_features)}个几何特征 (边界框+关键点衍生)")
print(f"  - {len(stat_features)}个统计特征")
print(f"身份数: {merged_df['identity_id'].nunique()}")

# 保存预处理后数据
save_dir = os.path.join(OUTPUT_DIR, "processed_data")
os.makedirs(save_dir, exist_ok=True)
merged_df.to_csv(os.path.join(save_dir, "celeba_merged_cleaned.csv"), index=False, encoding="utf-8-sig")
print(f"\n预处理后数据已保存至: {save_dir}")
print("  - celeba_merged_cleaned.csv")

# 保存特征列表
with open(os.path.join(save_dir, "feature_list.txt"), "w", encoding="utf-8") as f:
    f.write("属性特征:\n")
    for feat in attr_features:
        f.write(f"  {feat}\n")
    f.write(f"\n几何特征:\n")
    for feat in geo_features:
        f.write(f"  {feat}\n")
    f.write(f"\n统计特征:\n")
    for feat in stat_features:
        f.write(f"  {feat}\n")
print("  - feature_list.txt")
print("\n全部任务完成。")
