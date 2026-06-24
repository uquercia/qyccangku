from common_setup import get_df, save_plot
import matplotlib.pyplot as plt


def main():
    df = get_df()
    id_freq = df.groupby("identity_id").size()
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.hist(id_freq.values, bins=35, color="mediumpurple", edgecolor="white", alpha=0.8)
    ax.set_xlabel("每个身份的图片数量")
    ax.set_ylabel("身份数")
    ax.set_title("身份频率分布")
    ax.axvline(id_freq.mean(), color="red", linestyle="--", label=f"均值={id_freq.mean():.1f}")
    ax.legend()
    fig.tight_layout()
    save_plot(fig, "07_身份频率分布.png")


if __name__ == "__main__":
    main()
