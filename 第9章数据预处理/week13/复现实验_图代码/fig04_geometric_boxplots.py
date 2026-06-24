from common_setup import get_df, save_plot
import matplotlib.pyplot as plt


def main():
    df = get_df()
    fig, axes = plt.subplots(1, 4, figsize=(16, 5))
    cols = ["width", "height", "eye_distance", "mouth_width"]
    for i, col in enumerate(cols):
        series = df[col].dropna()
        q01, q99 = series.quantile(0.01), series.quantile(0.99)
        clipped = series[(series >= q01) & (series <= q99)]
        axes[i].boxplot(clipped, patch_artist=True, boxprops=dict(facecolor="lightskyblue"))
        axes[i].set_title(col, fontsize=10)
        axes[i].set_ylabel("值")
    fig.suptitle("几何特征箱线图（截断至1-99分位）", fontsize=12)
    fig.tight_layout()
    save_plot(fig, "04_几何特征箱线图.png")


if __name__ == "__main__":
    main()
