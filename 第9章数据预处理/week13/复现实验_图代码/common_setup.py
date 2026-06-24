from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

REPRO_DIR = Path(__file__).resolve().parent
WEEK13_DIR = REPRO_DIR.parent
PROJECT_DIR = WEEK13_DIR.parent
PROCESSED_DIR = PROJECT_DIR / "processed_data"
FIG_OUTPUT_DIR = REPRO_DIR / "output"
FIG_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

ATTR_NAMES = [
    '5_o_Clock_Shadow', 'Arched_Eyebrows', 'Attractive', 'Bags_Under_Eyes',
    'Bald', 'Bangs', 'Big_Lips', 'Big_Nose', 'Black_Hair', 'Blond_Hair',
    'Blurry', 'Brown_Hair', 'Bushy_Eyebrows', 'Chubby', 'Double_Chin',
    'Eyeglasses', 'Goatee', 'Gray_Hair', 'Heavy_Makeup', 'High_Cheekbones',
    'Male', 'Mouth_Slightly_Open', 'Mustache', 'Narrow_Eyes', 'No_Beard',
    'Oval_Face', 'Pale_Skin', 'Pointy_Nose', 'Receding_Hairline', 'Rosy_Cheeks',
    'Sideburns', 'Smiling', 'Straight_Hair', 'Wavy_Hair', 'Wearing_Earrings',
    'Wearing_Hat', 'Wearing_Lipstick', 'Wearing_Necklace', 'Wearing_Necktie', 'Young'
]


def get_df() -> pd.DataFrame:
    return pd.read_csv(PROCESSED_DIR / "celeba_merged_cleaned.csv", encoding="utf-8-sig")


def save_plot(fig, filename: str, dpi: int = 150):
    out_path = FIG_OUTPUT_DIR / filename
    fig.savefig(str(out_path), dpi=dpi, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved: {out_path}")
