from common_setup import get_df, save_plot, ATTR_NAMES
import matplotlib.pyplot as plt


def main():
    df = get_df()
    positive_rates = df[ATTR_NAMES].mean().sort_values(ascending=False)
    colors = ["mediumseagreen" if v > 0.5 else "steelblue" if v > 0.2 else "salmon" for v in positive_rates.values]

    fig, ax = plt.subplots(figsize=(14, 7))
    ax.barh(range(len(positive_rates)), positive_rates.values, color=colors)
    ax.set_yticks(range(len(positive_rates)))
    ax.set_yticklabels(positive_rates.index, fontsize=8)
    ax.set_xlabel("正例比例")
    ax.set_title("CelebA 40个属性正例比例（0/1编码）")
    ax.invert_yaxis()
    for i, v in enumerate(positive_rates.values):
        ax.text(v + 0.005, i, f"{v:.2%}", va="center", fontsize=7)
    fig.tight_layout()
    save_plot(fig, "01_属性正例比例.png")


if __name__ == "__main__":
    main()
