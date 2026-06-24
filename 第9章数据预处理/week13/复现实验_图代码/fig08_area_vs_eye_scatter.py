from common_setup import get_df, save_plot
import matplotlib.pyplot as plt


def main():
    df = get_df()
    sample = df.sample(n=min(5000, len(df)), random_state=42)
    fig, ax = plt.subplots(figsize=(8, 6))
    scatter = ax.scatter(
        sample["face_area"], sample["eye_distance"],
        c=sample["Male"], cmap="coolwarm", alpha=0.3, s=10, edgecolors="none"
    )
    ax.set_xlabel("人脸面积 (width × height)")
    ax.set_ylabel("双眼间距")
    ax.set_title("人脸面积 vs 双眼间距（按性别着色）")
    fig.colorbar(scatter, ax=ax, label="Male(1)/Female(0)")
    fig.tight_layout()
    save_plot(fig, "08_面积vs眼距散点.png")


if __name__ == "__main__":
    main()
