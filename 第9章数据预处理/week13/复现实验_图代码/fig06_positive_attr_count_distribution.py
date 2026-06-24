from common_setup import get_df, save_plot
import matplotlib.pyplot as plt


def main():
    df = get_df()
    counts = df["positive_attr_count"].value_counts().sort_index()
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar(counts.index, counts.values, color="teal", edgecolor="white", alpha=0.8)
    ax.set_xlabel("正面属性个数")
    ax.set_ylabel("样本数")
    ax.set_title("每张人脸的正面属性数量分布")
    mean_val = df["positive_attr_count"].mean()
    ax.axvline(mean_val, color="red", linestyle="--", label=f"均值={mean_val:.1f}")
    ax.legend()
    fig.tight_layout()
    save_plot(fig, "06_正面属性计数分布.png")


if __name__ == "__main__":
    main()
