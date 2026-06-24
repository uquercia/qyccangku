from pathlib import Path
import json
import numpy as np
import pandas as pd

WEEK12_DIR = Path(__file__).resolve().parent
CHAPTER_DIR = WEEK12_DIR.parent
PROCESSED_DIR = CHAPTER_DIR / "processed_data"
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

DATASET_CANDIDATES = [
    Path(r"G:\机器学习\机器学习\机器学习期末\机器学习期末考核数据集\第9章 数据集"),
    Path(r"D:\PythonProject3\机器学习期末考核\第9章 数据集"),
    CHAPTER_DIR.parent / "第9章 数据集",
]


def format_size(size_bytes: int) -> str:
    units = ["B", "KB", "MB", "GB", "TB"]
    size = float(size_bytes)
    for unit in units:
        if size < 1024 or unit == units[-1]:
            return f"{size:.2f} {unit}"
        size /= 1024
    return f"{size_bytes} B"


def resolve_data_dir() -> Path:
    for path in DATASET_CANDIDATES:
        if path.exists():
            return path
    searched = "\n".join(str(path) for path in DATASET_CANDIDATES)
    raise FileNotFoundError(f"未找到第9章数据集目录。已检查:\n{searched}")


def collect_archive_info(data_dir: Path) -> list[dict]:
    archives = []
    for path in sorted(data_dir.iterdir()):
        if path.is_file() and path.suffix.lower() in {".7z", ".zip"}:
            archives.append(
                {
                    "name": path.name,
                    "size_bytes": int(path.stat().st_size),
                    "size_human": format_size(path.stat().st_size),
                }
            )
    return archives


def load_attr_table(data_dir: Path) -> tuple[int, list[str], pd.DataFrame]:
    path = data_dir / "list_attr_celeba.txt"
    with path.open("r", encoding="utf-8") as file:
        declared_rows = int(file.readline().strip())
        attr_names = file.readline().strip().split()
    dtype_map = {name: "int8" for name in attr_names}
    df = pd.read_csv(
        path,
        sep=r"\s+",
        skiprows=2,
        header=None,
        names=["image_id", *attr_names],
        dtype={"image_id": "string", **dtype_map},
        engine="python",
    )
    return declared_rows, attr_names, df


def load_identity_table(data_dir: Path) -> pd.DataFrame:
    return pd.read_csv(
        data_dir / "identity_CelebA.txt",
        sep=r"\s+",
        header=None,
        names=["image_id", "identity_id"],
        dtype={"image_id": "string", "identity_id": "int32"},
        engine="python",
    )


def load_bbox_table(data_dir: Path) -> pd.DataFrame:
    return pd.read_csv(
        data_dir / "list_bbox_celeba.txt",
        sep=r"\s+",
        skiprows=2,
        header=None,
        names=["image_id", "x1", "y1", "width", "height"],
        dtype={"image_id": "string", "x1": "int32", "y1": "int32", "width": "int32", "height": "int32"},
        engine="python",
    )


def load_landmark_table(data_dir: Path) -> tuple[list[str], pd.DataFrame]:
    landmark_cols = [
        "image_id",
        "lefteye_x",
        "lefteye_y",
        "righteye_x",
        "righteye_y",
        "nose_x",
        "nose_y",
        "leftmouth_x",
        "leftmouth_y",
        "rightmouth_x",
        "rightmouth_y",
    ]
    df = pd.read_csv(
        data_dir / "list_landmarks_align_celeba.txt",
        sep=r"\s+",
        skiprows=2,
        header=None,
        names=landmark_cols,
        dtype={"image_id": "string", **{col: "int16" for col in landmark_cols[1:]}},
        engine="python",
    )
    return landmark_cols, df


def clean_table(df: pd.DataFrame, table_name: str) -> tuple[pd.DataFrame, dict]:
    rows_before = int(len(df))
    dedup_full_df = df.drop_duplicates().copy()
    full_duplicates_removed = rows_before - len(dedup_full_df)
    dedup_full_df["image_id"] = dedup_full_df["image_id"].astype("string").str.strip()
    image_id_duplicates_removed = int(dedup_full_df.duplicated(subset=["image_id"], keep="first").sum())
    dedup_id_df = dedup_full_df.drop_duplicates(subset=["image_id"], keep="first").reset_index(drop=True)
    metrics = {
        "table": table_name,
        "rows_before": rows_before,
        "rows_after": int(len(dedup_id_df)),
        "full_duplicates_removed": int(full_duplicates_removed),
        "image_id_duplicates_removed": image_id_duplicates_removed,
    }
    return dedup_id_df, metrics


def missing_summary(df: pd.DataFrame, table_name: str) -> dict:
    missing_by_col = df.isna().sum()
    missing_by_col = missing_by_col[missing_by_col > 0]
    return {
        "table": table_name,
        "total_missing": int(df.isna().sum().sum()),
        "missing_columns": {col: int(value) for col, value in missing_by_col.to_dict().items()},
    }


def fill_missing(df: pd.DataFrame, mode_cols: list[str] | None = None, median_cols: list[str] | None = None, drop_na: bool = False) -> tuple[pd.DataFrame, dict]:
    updated = df.copy()
    changes = {}
    if mode_cols:
        for col in mode_cols:
            missing_count = int(updated[col].isna().sum())
            if missing_count:
                fill_value = updated[col].mode(dropna=True).iloc[0]
                updated[col] = updated[col].fillna(fill_value)
                changes[col] = {"strategy": "mode", "filled": missing_count, "value": int(fill_value)}
    if median_cols:
        for col in median_cols:
            missing_count = int(updated[col].isna().sum())
            if missing_count:
                fill_value = float(updated[col].median())
                updated[col] = updated[col].fillna(fill_value)
                changes[col] = {"strategy": "median", "filled": missing_count, "value": fill_value}
    if drop_na:
        before = len(updated)
        updated = updated.dropna().reset_index(drop=True)
        dropped = before - len(updated)
        if dropped:
            changes["dropna"] = {"strategy": "drop_rows", "dropped": int(dropped)}
    return updated, changes


def clip_series_iqr(series: pd.Series, factor: float = 3.0) -> tuple[pd.Series, dict]:
    q1 = float(series.quantile(0.25))
    q3 = float(series.quantile(0.75))
    iqr = q3 - q1
    lower = q1 - factor * iqr
    upper = q3 + factor * iqr
    clipped = series.clip(lower=lower, upper=upper)
    changed = int((clipped != series).sum())
    return clipped, {"lower": lower, "upper": upper, "changed": changed}


def validate_alignment(reference_df: pd.DataFrame, other_df: pd.DataFrame, name: str) -> dict:
    reference_ids = set(reference_df["image_id"].tolist())
    other_ids = set(other_df["image_id"].tolist())
    return {
        "table": name,
        "missing_from_table": int(len(reference_ids - other_ids)),
        "extra_in_table": int(len(other_ids - reference_ids)),
    }


def main() -> None:
    data_dir = resolve_data_dir()
    archive_info = collect_archive_info(data_dir)

    print("=" * 72)
    print("Week12 - 第9章 CelebA 数据获取与预处理")
    print("=" * 72)
    print(f"数据集目录: {data_dir}")
    print(f"检测到压缩包数量: {len(archive_info)}")
    if archive_info:
        total_archive_bytes = sum(item["size_bytes"] for item in archive_info)
        print(f"压缩包总体积: {format_size(total_archive_bytes)}")
        print("week12 仅处理标注表，不默认全量解压图像压缩包。")
    print()

    declared_rows, attr_names, attr_df = load_attr_table(data_dir)
    identity_df = load_identity_table(data_dir)
    bbox_df = load_bbox_table(data_dir)
    landmark_cols, landmark_df = load_landmark_table(data_dir)

    print(f"属性表: {attr_df.shape}")
    print(f"身份表: {identity_df.shape}")
    print(f"边界框表: {bbox_df.shape}")
    print(f"关键点表: {landmark_df.shape}")
    print()

    attr_df, attr_clean_metrics = clean_table(attr_df, "attributes")
    identity_df, identity_clean_metrics = clean_table(identity_df, "identity")
    bbox_df, bbox_clean_metrics = clean_table(bbox_df, "bbox")
    landmark_df, landmark_clean_metrics = clean_table(landmark_df, "landmarks")

    clean_metrics = [attr_clean_metrics, identity_clean_metrics, bbox_clean_metrics, landmark_clean_metrics]

    missing_before = {
        "attributes": missing_summary(attr_df, "attributes"),
        "identity": missing_summary(identity_df, "identity"),
        "bbox": missing_summary(bbox_df, "bbox"),
        "landmarks": missing_summary(landmark_df, "landmarks"),
    }

    attr_df, attr_fill_changes = fill_missing(attr_df, mode_cols=attr_names)
    identity_df, identity_fill_changes = fill_missing(identity_df, drop_na=True)
    bbox_df, bbox_fill_changes = fill_missing(bbox_df, median_cols=["x1", "y1", "width", "height"])
    landmark_df, landmark_fill_changes = fill_missing(landmark_df, median_cols=landmark_cols[1:])

    missing_after = {
        "attributes": missing_summary(attr_df, "attributes"),
        "identity": missing_summary(identity_df, "identity"),
        "bbox": missing_summary(bbox_df, "bbox"),
        "landmarks": missing_summary(landmark_df, "landmarks"),
    }

    for col in attr_names:
        attr_df[col] = np.where(attr_df[col].astype("int16") >= 0, 1, -1).astype("int8")

    bbox_anomaly_summary = {}
    for col in ["x1", "y1"]:
        negative_count = int((bbox_df[col] < 0).sum())
        if negative_count:
            bbox_df[col] = bbox_df[col].clip(lower=0)
        bbox_anomaly_summary[col] = {"negative_to_zero": negative_count}

    for col in ["width", "height"]:
        invalid_mask = bbox_df[col] <= 0
        invalid_count = int(invalid_mask.sum())
        positive_median = float(bbox_df.loc[bbox_df[col] > 0, col].median())
        if invalid_count:
            bbox_df.loc[invalid_mask, col] = positive_median
        clipped, clip_info = clip_series_iqr(bbox_df[col].astype("float64"), factor=3.0)
        bbox_df[col] = np.rint(clipped).astype("int32")
        bbox_anomaly_summary[col] = {
            "non_positive_replaced": invalid_count,
            "replacement_value": positive_median,
            "iqr_clip_lower": clip_info["lower"],
            "iqr_clip_upper": clip_info["upper"],
            "iqr_clip_changed": clip_info["changed"],
        }

    landmark_anomaly_summary = {}
    for col in landmark_cols[1:]:
        negative_count = int((landmark_df[col] < 0).sum())
        if negative_count:
            landmark_df.loc[landmark_df[col] < 0, col] = float(landmark_df[col].median())
        clipped, clip_info = clip_series_iqr(landmark_df[col].astype("float64"), factor=3.0)
        landmark_df[col] = np.rint(clipped).astype("int16")
        landmark_anomaly_summary[col] = {
            "negative_replaced": negative_count,
            "iqr_clip_lower": clip_info["lower"],
            "iqr_clip_upper": clip_info["upper"],
            "iqr_clip_changed": clip_info["changed"],
        }

    alignment_report = [
        validate_alignment(attr_df, identity_df, "identity"),
        validate_alignment(attr_df, bbox_df, "bbox"),
        validate_alignment(attr_df, landmark_df, "landmarks"),
    ]

    merged_df = attr_df.merge(identity_df, on="image_id", how="left")
    merged_df = merged_df.merge(bbox_df, on="image_id", how="left")
    merged_df = merged_df.merge(landmark_df, on="image_id", how="left")

    for col in attr_names:
        merged_df[col] = ((merged_df[col].astype("int16") + 1) // 2).astype("int8")

    merged_df["identity_id"] = merged_df["identity_id"].fillna(-1).astype("int32")
    merged_df["face_area"] = (merged_df["width"] * merged_df["height"]).astype("int64")
    merged_df["face_area_log1p"] = np.log1p(merged_df["face_area"].astype("float64"))
    merged_df["aspect_ratio"] = (merged_df["width"] / merged_df["height"].replace(0, np.nan)).fillna(1.0)
    merged_df["eye_distance"] = np.sqrt(
        (merged_df["righteye_x"] - merged_df["lefteye_x"]) ** 2 +
        (merged_df["righteye_y"] - merged_df["lefteye_y"]) ** 2
    )
    merged_df["mouth_width"] = np.sqrt(
        (merged_df["rightmouth_x"] - merged_df["leftmouth_x"]) ** 2 +
        (merged_df["rightmouth_y"] - merged_df["leftmouth_y"]) ** 2
    )
    eye_mid_x = (merged_df["lefteye_x"] + merged_df["righteye_x"]) / 2
    eye_mid_y = (merged_df["lefteye_y"] + merged_df["righteye_y"]) / 2
    mouth_mid_x = (merged_df["leftmouth_x"] + merged_df["rightmouth_x"]) / 2
    mouth_mid_y = (merged_df["leftmouth_y"] + merged_df["rightmouth_y"]) / 2
    merged_df["nose_to_eyes"] = np.sqrt((merged_df["nose_x"] - eye_mid_x) ** 2 + (merged_df["nose_y"] - eye_mid_y) ** 2)
    merged_df["nose_to_mouth"] = np.sqrt((merged_df["nose_x"] - mouth_mid_x) ** 2 + (merged_df["nose_y"] - mouth_mid_y) ** 2)
    merged_df["eye_mouth_ratio"] = (merged_df["eye_distance"] / merged_df["mouth_width"].replace(0, np.nan)).fillna(1.0)
    attr_features = [feature for feature in attr_names if feature != "Smiling"]
    merged_df["positive_attr_count"] = merged_df[attr_features].sum(axis=1).astype("int16")
    id_frequency = merged_df.groupby("identity_id").size().rename("id_frequency")
    merged_df = merged_df.merge(id_frequency, left_on="identity_id", right_index=True, how="left")
    merged_df["id_frequency"] = merged_df["id_frequency"].fillna(1).astype("int32")
    merged_df["is_single_image_identity"] = (merged_df["id_frequency"] == 1).astype("int8")

    geo_features = [
        "x1",
        "y1",
        "width",
        "height",
        "face_area",
        "face_area_log1p",
        "aspect_ratio",
        "eye_distance",
        "mouth_width",
        "nose_to_eyes",
        "nose_to_mouth",
        "eye_mouth_ratio",
    ]
    stat_features = ["positive_attr_count", "id_frequency", "is_single_image_identity"]
    candidate_features = attr_features + geo_features + stat_features

    variances = merged_df[candidate_features].var(numeric_only=True)
    low_variance_features = sorted(variances[variances <= 1e-5].index.tolist())
    filtered_features = [feature for feature in candidate_features if feature not in low_variance_features]

    corr_abs = merged_df[filtered_features].corr().abs()
    upper = corr_abs.where(np.triu(np.ones(corr_abs.shape), k=1).astype(bool))
    high_corr_features = sorted([col for col in upper.columns if (upper[col] > 0.95).any()])
    selected_features = [feature for feature in filtered_features if feature not in high_corr_features]

    smiling_corr = merged_df[selected_features].corrwith(merged_df["Smiling"])
    smiling_corr = smiling_corr.reindex(smiling_corr.abs().sort_values(ascending=False).index)

    feature_selection_report = pd.DataFrame(
        {
            "feature": candidate_features,
            "variance": variances.reindex(candidate_features).values,
            "removed_low_variance": [feature in low_variance_features for feature in candidate_features],
            "removed_high_correlation": [feature in high_corr_features for feature in candidate_features],
            "selected": [feature in selected_features for feature in candidate_features],
            "corr_with_smiling": smiling_corr.reindex(candidate_features).values,
        }
    )

    merged_output = PROCESSED_DIR / "celeba_merged_cleaned.csv"
    selected_output = PROCESSED_DIR / "celeba_selected_features.csv"
    feature_list_output = PROCESSED_DIR / "feature_list.txt"
    selected_feature_output = PROCESSED_DIR / "selected_feature_list.txt"
    feature_groups_output = PROCESSED_DIR / "feature_groups.json"
    preprocess_summary_output = PROCESSED_DIR / "preprocess_summary.json"
    selection_report_output = PROCESSED_DIR / "feature_selection_report.csv"

    merged_df.to_csv(merged_output, index=False, encoding="utf-8-sig")
    merged_df[["image_id", "Smiling", *selected_features]].to_csv(selected_output, index=False, encoding="utf-8-sig")
    feature_selection_report.sort_values(["selected", "corr_with_smiling"], ascending=[False, False]).to_csv(
        selection_report_output,
        index=False,
        encoding="utf-8-sig",
    )

    with feature_list_output.open("w", encoding="utf-8") as file:
        file.write("属性特征\n")
        for feature in attr_features:
            file.write(f"{feature}\n")
        file.write("\n几何特征\n")
        for feature in geo_features:
            file.write(f"{feature}\n")
        file.write("\n统计特征\n")
        for feature in stat_features:
            file.write(f"{feature}\n")

    with selected_feature_output.open("w", encoding="utf-8") as file:
        for feature in selected_features:
            file.write(f"{feature}\n")

    feature_groups = {
        "attr_features": attr_features,
        "geo_features": geo_features,
        "stat_features": stat_features,
        "candidate_features": candidate_features,
        "selected_features": selected_features,
    }
    feature_groups_output.write_text(json.dumps(feature_groups, ensure_ascii=False, indent=2), encoding="utf-8")

    summary = {
        "data_dir": str(data_dir),
        "declared_rows": int(declared_rows),
        "loaded_rows": {
            "attributes": int(len(attr_df)),
            "identity": int(len(identity_df)),
            "bbox": int(len(bbox_df)),
            "landmarks": int(len(landmark_df)),
            "merged": int(len(merged_df)),
        },
        "archive_info": archive_info,
        "clean_metrics": clean_metrics,
        "missing_before": missing_before,
        "missing_after": missing_after,
        "fill_changes": {
            "attributes": attr_fill_changes,
            "identity": identity_fill_changes,
            "bbox": bbox_fill_changes,
            "landmarks": landmark_fill_changes,
        },
        "alignment_report": alignment_report,
        "bbox_anomaly_summary": bbox_anomaly_summary,
        "landmark_anomaly_summary": landmark_anomaly_summary,
        "feature_counts": {
            "attr_features": len(attr_features),
            "geo_features": len(geo_features),
            "stat_features": len(stat_features),
            "candidate_features": len(candidate_features),
            "selected_features": len(selected_features),
        },
        "top_smiling_correlations": smiling_corr.head(15).round(6).to_dict(),
        "output_files": {
            "merged": str(merged_output),
            "selected": str(selected_output),
            "feature_list": str(feature_list_output),
            "selected_feature_list": str(selected_feature_output),
            "feature_groups": str(feature_groups_output),
            "selection_report": str(selection_report_output),
        },
    }
    preprocess_summary_output.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    print("预处理完成。")
    print(f"总样本数: {len(merged_df)}")
    print(f"候选特征数: {len(candidate_features)}")
    print(f"筛选后特征数: {len(selected_features)}")
    print(f"输出目录: {PROCESSED_DIR}")
    print(f"已保存: {merged_output.name}")
    print(f"已保存: {selected_output.name}")
    print(f"已保存: {selection_report_output.name}")
    print(f"已保存: {preprocess_summary_output.name}")


if __name__ == "__main__":
    main()
