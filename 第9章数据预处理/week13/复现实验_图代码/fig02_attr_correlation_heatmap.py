from common_setup import get_df, save_plot, ATTR_NAMES
import matplotlib.pyplot as plt


def main():
    df = get_df()
    corr = df[ATTR_NAMES].corr()
    fig, ax = plt.subplots(figsize=(16, 14))
    im = ax.imshow(corr.values, cmap="RdBu_r", vmin=-1, vmax=1, aspect="auto")
    ax.set_xticks(range(len(ATTR_NAMES)))
    ax.set_yticks(range(len(ATTR_NAMES)))
    ax.set_xticklabels(ATTR_NAMES, rotation=90, fontsize=6)
    ax.set_yticklabels(ATTR_NAMES, fontsize=6)
    fig.colorbar(im, ax=ax, shrink=0.7, label="Pearson r")
    ax.set_title("CelebA 40属性相关性热力图")
    fig.tight_layout()
    save_plot(fig, "02_属性相关性热力图.png")


if __name__ == "__main__":
    main()
