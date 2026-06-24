from common_setup import get_df, save_plot
import numpy as np
import matplotlib.pyplot as plt


def main():
    df = get_df()
    male_mask = df["Male"] == 1
    female_mask = df["Male"] == 0
    selected_attrs = [
        "Attractive", "Heavy_Makeup", "Wearing_Lipstick", "Wearing_Earrings",
        "Big_Nose", "Bald", "Goatee", "Mustache", "Sideburns", "No_Beard",
        "Smiling", "Young", "High_Cheekbones", "Blond_Hair", "Eyeglasses"
    ]
    male_rates = df.loc[male_mask, selected_attrs].mean()
    female_rates = df.loc[female_mask, selected_attrs].mean()

    x = np.arange(len(selected_attrs))
    w = 0.35
    fig, ax = plt.subplots(figsize=(14, 7))
    ax.bar(x - w/2, male_rates.values, w, label="Male", color="steelblue", alpha=0.8)
    ax.bar(x + w/2, female_rates.values, w, label="Female", color="salmon", alpha=0.8)
    ax.set_xticks(x)
    ax.set_xticklabels(selected_attrs, rotation=45, ha="right", fontsize=9)
    ax.set_ylabel("正例比例")
    ax.set_title("男性 vs 女性：部分属性正例比例对比")
    ax.legend()
    fig.tight_layout()
    save_plot(fig, "05_性别属性对比.png")


if __name__ == "__main__":
    main()
