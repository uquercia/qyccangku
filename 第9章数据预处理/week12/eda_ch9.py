from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

WEEK12_DIR = Path(__file__).resolve().parent
CHAPTER_DIR = WEEK12_DIR.parent
PROCESSED_DIR = CHAPTER_DIR / "processed_data"
FIG_DIR = CHAPTER_DIR / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)


def load_feature_groups() -> dict:
    path = PROCESSED_DIR / "feature_groups.json"
    if not path.exists():
        raise FileNotFoundError("未找到 feature_groups.json，请先运行 preprocess_ch9.py")
    return json.loads(path.read_text(encoding="utf-8"))


def save_plot(fig: plt.Figure, filename: str) -> None:
    fig.tight_layout()
    fig.savefig(FIG_DIR / filename, dpi=160, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    data_path = PROCESSED_DIR / "celeba_merged_cleaned.csv"
    if not data_path.exists():
        raise FileNotFoundError("未找到 celeba_merged_cleaned.csv，请先运行 preprocess_ch9.py")

    feature_groups = load_feature_groups()
    df = pd.read_csv(data_path, encoding="utf-8-sig")

    attr_features = feature_groups["attr_features"]
    geo_features = feature_groups["geo_features"]
    stat_features = feature_groups["stat_features"]
    selected_features = feature_groups["selected_features"]

    print("=" * 72)
    print("Week12 - 第9章 CelebA 探索性数据分析")
    print("=" * 72)
    print(f"数据文件: {data_path}")
    print(f"数据规模: {df.shape}")
    print()

    smiling_rate = float(df["Smiling"].mean())
    male_rate = float(df["Male"].mean()) if "Male" in df.columns else float("nan")
    positive_rates = df[attr_features].mean().sort_values(ascending=False)
    top_smiling_corr = df[selected_features].corrwith(df["Smiling"]).dropna()
    top_smiling_corr = top_smiling_corr.reindex(top_smiling_corr.abs().sort_values(ascending=False).index)

    fig, ax = plt.subplots(figsize=(7, 5))
    smiling_counts = df["Smiling"].value_counts().sort_index()
    ax.bar(["不微笑(0)", "微笑(1)"], smiling_counts.values, color=["steelblue", "salmon"], alpha=0.85)
    ax.set_title("Smiling 标签分布")
    ax.set_ylabel("样本数")
    for idx, value in enumerate(smiling_counts.values):
        ax.text(idx, value, f"{value:,}", ha="center", va="bottom", fontsize=10)
    save_plot(fig, "ch9_week12_01_smiling_distribution.png")

    fig, ax = plt.subplots(figsize=(14, 8))
    colors = ["mediumseagreen" if value >= 0.5 else "steelblue" if value >= 0.2 else "salmon" for value in positive_rates.values]
    ax.barh(range(len(positive_rates)), positive_rates.values, color=colors)
    ax.set_yticks(range(len(positive_rates)))
    ax.set_yticklabels(positive_rates.index, fontsize=8)
    ax.invert_yaxis()
    ax.set_xlabel("正例比例")
    ax.set_title(f"{len(attr_features)} 个属性的正例比例")
    save_plot(fig, "ch9_week12_02_attribute_positive_rates.png")

    corr_matrix = df[attr_features].corr()
    fig, ax = plt.subplots(figsize=(15, 13))
    image = ax.imshow(corr_matrix.values, cmap="RdBu_r", vmin=-1, vmax=1, aspect="auto")
    ax.set_xticks(range(len(attr_features)))
    ax.set_yticks(range(len(attr_features)))
    ax.set_xticklabels(attr_features, rotation=90, fontsize=6)
    ax.set_yticklabels(attr_features, fontsize=6)
    ax.set_title(f"{len(attr_features)} 个属性相关性热力图")
    fig.colorbar(image, ax=ax, shrink=0.75, label="Pearson r")
    save_plot(fig, "ch9_week12_03_attribute_correlation_heatmap.png")

    geo_plot_cols = [col for col in ["width", "height", "face_area", "face_area_log1p", "eye_distance", "mouth_width"] if col in df.columns]
    fig, axes = plt.subplots(2, 3, figsize=(15, 9))
    axes = axes.flatten()
    for idx, col in enumerate(geo_plot_cols):
        series = df[col].dropna()
        upper = series.quantile(0.99)
        clipped = series[series <= upper]
        axes[idx].hist(clipped, bins=50, color="steelblue", alpha=0.85, edgecolor="white")
        axes[idx].set_title(col)
        axes[idx].set_xlabel("值")
        axes[idx].set_ylabel("频数")
    for idx in range(len(geo_plot_cols), len(axes)):
        axes[idx].axis("off")
    save_plot(fig, "ch9_week12_04_geometric_distributions.png")

    box_cols = [col for col in ["width", "height", "eye_distance", "mouth_width", "nose_to_eyes", "nose_to_mouth"] if col in df.columns]
    fig, axes = plt.subplots(2, 3, figsize=(14, 8))
    axes = axes.flatten()
    for idx, col in enumerate(box_cols):
        series = df[col].dropna()
        lower = series.quantile(0.01)
        upper = series.quantile(0.99)
        clipped = series[(series >= lower) & (series <= upper)]
        axes[idx].boxplot(clipped, patch_artist=True, boxprops={"facecolor": "lightskyblue"})
        axes[idx].set_title(col)
    for idx in range(len(box_cols), len(axes)):
        axes[idx].axis("off")
    save_plot(fig, "ch9_week12_05_geometric_boxplots.png")

    compare_attrs = [
        col for col in [
            "Attractive",
            "Heavy_Makeup",
            "Wearing_Lipstick",
            "Wearing_Earrings",
            "Big_Nose",
            "Bald",
            "Goatee",
            "Mustache",
            "Sideburns",
            "No_Beard",
            "Smiling",
            "Young",
        ] if col in df.columns
    ]
    fig, ax = plt.subplots(figsize=(14, 7))
    male_rates = df.loc[df["Male"] == 1, compare_attrs].mean()
    female_rates = df.loc[df["Male"] == 0, compare_attrs].mean()
    x = np.arange(len(compare_attrs))
    width = 0.38
    ax.bar(x - width / 2, male_rates.values, width, label="Male", color="steelblue", alpha=0.85)
    ax.bar(x + width / 2, female_rates.values, width, label="Female", color="salmon", alpha=0.85)
    ax.set_xticks(x)
    ax.set_xticklabels(compare_attrs, rotation=40, ha="right")
    ax.set_ylabel("正例比例")
    ax.set_title("不同性别下的属性正例比例对比")
    ax.legend()
    save_plot(fig, "ch9_week12_06_gender_attribute_compare.png")

    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    attr_count_series = df["positive_attr_count"].dropna()
    axes[0].hist(attr_count_series, bins=30, color="teal", alpha=0.85, edgecolor="white")
    axes[0].set_title("正面属性计数分布")
    axes[0].set_xlabel("正面属性个数")
    axes[0].set_ylabel("频数")
    id_freq_series = df["id_frequency"].dropna()
    id_upper = id_freq_series.quantile(0.99)
    axes[1].hist(id_freq_series[id_freq_series <= id_upper], bins=30, color="mediumpurple", alpha=0.85, edgecolor="white")
    axes[1].set_title("身份频率分布（截断至99分位）")
    axes[1].set_xlabel("每个身份的图片数")
    axes[1].set_ylabel("身份数")
    save_plot(fig, "ch9_week12_07_stat_feature_distributions.png")

    scatter_sample_size = min(5000, len(df))
    scatter_df = df.sample(n=scatter_sample_size, random_state=42)
    fig, ax = plt.subplots(figsize=(8, 6))
    scatter = ax.scatter(
        scatter_df["face_area_log1p"],
        scatter_df["eye_distance"],
        c=scatter_df["Smiling"],
        cmap="coolwarm",
        alpha=0.35,
        s=12,
        edgecolors="none",
    )
    ax.set_xlabel("face_area_log1p")
    ax.set_ylabel("eye_distance")
    ax.set_title("face_area_log1p vs eye_distance（按 Smiling 着色）")
    fig.colorbar(scatter, ax=ax, label="Smiling")
    save_plot(fig, "ch9_week12_08_area_eye_scatter.png")

    eda_summary = {
        "row_count": int(len(df)),
        "column_count": int(len(df.columns)),
        "smiling_positive_rate": smiling_rate,
        "male_positive_rate": male_rate,
        "top_10_attribute_positive_rates": positive_rates.head(10).round(6).to_dict(),
        "bottom_10_attribute_positive_rates": positive_rates.tail(10).round(6).to_dict(),
        "top_15_smiling_correlations": top_smiling_corr.head(15).round(6).to_dict(),
        "generated_figures": [
            "ch9_week12_01_smiling_distribution.png",
            "ch9_week12_02_attribute_positive_rates.png",
            "ch9_week12_03_attribute_correlation_heatmap.png",
            "ch9_week12_04_geometric_distributions.png",
            "ch9_week12_05_geometric_boxplots.png",
            "ch9_week12_06_gender_attribute_compare.png",
            "ch9_week12_07_stat_feature_distributions.png",
            "ch9_week12_08_area_eye_scatter.png",
        ],
        "feature_group_sizes": {
            "attr_features": len(attr_features),
            "geo_features": len(geo_features),
            "stat_features": len(stat_features),
            "selected_features": len(selected_features),
        },
    }
    (PROCESSED_DIR / "eda_summary.json").write_text(json.dumps(eda_summary, ensure_ascii=False, indent=2), encoding="utf-8")

    print("EDA 完成。")
    print(f"图像输出目录: {FIG_DIR}")
    print("已生成 8 张图。")


if __name__ == "__main__":
    main()
