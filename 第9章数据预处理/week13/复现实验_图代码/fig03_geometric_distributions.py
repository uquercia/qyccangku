from common_setup import get_df, save_plot
import matplotlib.pyplot as plt


def main():
    df = get_df()
    plot_geo = ["width", "height", "face_area", "aspect_ratio", "eye_distance", "mouth_width"]
    fig, axes = plt.subplots(2, 3, figsize=(15, 9))
    axes = axes.flatten()
    for i, col in enumerate(plot_geo):
        series = df[col].dropna()
        q99 = series.quantile(0.99)
        clipped = series[series <= q99]
        axes[i].hist(clipped, bins=50, color="steelblue", edgecolor="white", alpha=0.8)
        axes[i].set_title(col, fontsize=11)
        axes[i].set_xlabel("值")
        axes[i].set_ylabel("频数")
        mean_val = series.mean()
        axes[i].axvline(mean_val, color="red", linestyle="--", linewidth=1, label=f"均值={mean_val:.1f}")
        axes[i].legend(fontsize=8)
    fig.suptitle("几何特征分布（截断至99分位）", fontsize=13, y=1.01)
    fig.tight_layout()
    save_plot(fig, "03_几何特征分布.png")


if __name__ == "__main__":
    main()
