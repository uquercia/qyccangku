# -*- coding: utf-8 -*-
"""
Week 13: 第9章 人脸属性分析 - 模型训练与调参
实现三种候选算法：
1. 逻辑回归 (Logistic Regression)
2. 随机森林 (Random Forest)
3. 极端随机树 (Extra Trees)
"""

import json
import os
import pickle
import time

import numpy as np
import pandas as pd
from sklearn.ensemble import ExtraTreesClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

# 设置随机种子
RANDOM_STATE = 42
np.random.seed(RANDOM_STATE)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(BASE_DIR)
PROCESSED_DIR = os.path.join(PROJECT_DIR, "processed_data")
MODEL_DIR = os.path.join(BASE_DIR, "models")
os.makedirs(MODEL_DIR, exist_ok=True)


def make_json_safe(value):
    """将 numpy / pandas 类型转换为可序列化对象"""
    if isinstance(value, dict):
        return {k: make_json_safe(v) for k, v in value.items()}
    if isinstance(value, list):
        return [make_json_safe(v) for v in value]
    if isinstance(value, tuple):
        return [make_json_safe(v) for v in value]
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        return float(value)
    if isinstance(value, (np.bool_,)):
        return bool(value)
    return value


def load_selected_features():
    """加载 week12 选出的 52 个特征"""
    feature_file = os.path.join(PROCESSED_DIR, "selected_feature_list.txt")
    with open(feature_file, "r", encoding="utf-8") as file:
        selected_features = [line.strip() for line in file if line.strip()]
    print(f"已加载筛选特征: {len(selected_features)} 个")
    return selected_features


def load_processed_data():
    """加载预处理后的数据"""
    df = pd.read_csv(os.path.join(PROCESSED_DIR, "celeba_merged_cleaned.csv"))
    selected_features = load_selected_features()

    required_columns = ["image_id", "Smiling"] + selected_features
    missing_columns = [column for column in required_columns if column not in df.columns]
    if missing_columns:
        raise ValueError(f"缺少必要列: {missing_columns}")

    print(f"总数据量: {len(df)} 条")

    train_df, temp_df = train_test_split(
        df,
        test_size=0.3,
        random_state=RANDOM_STATE,
        stratify=df["Smiling"]
    )

    val_df, test_df = train_test_split(
        temp_df,
        test_size=0.5,
        random_state=RANDOM_STATE,
        stratify=temp_df["Smiling"]
    )

    print(f"训练集: {len(train_df)} 条")
    print(f"验证集: {len(val_df)} 条")
    print(f"测试集: {len(test_df)} 条")

    split_summary = {
        "random_state": RANDOM_STATE,
        "split_ratio": {"train": 0.70, "val": 0.15, "test": 0.15},
        "row_count": int(len(df)),
        "splits": {
            "train": {"rows": int(len(train_df)), "smiling_positive_rate": float(train_df["Smiling"].mean())},
            "val": {"rows": int(len(val_df)), "smiling_positive_rate": float(val_df["Smiling"].mean())},
            "test": {"rows": int(len(test_df)), "smiling_positive_rate": float(test_df["Smiling"].mean())},
        },
    }

    split_assignments = pd.concat(
        [
            train_df[["image_id"]].assign(split="train"),
            val_df[["image_id"]].assign(split="val"),
            test_df[["image_id"]].assign(split="test"),
        ],
        ignore_index=True,
    )

    return (
        train_df.reset_index(drop=True),
        val_df.reset_index(drop=True),
        test_df.reset_index(drop=True),
        selected_features,
        split_summary,
        split_assignments,
    )


def prepare_selected_features(train_df, val_df, test_df, feature_cols):
    """准备 week12 选出的 52 个结构化特征"""
    X_train = train_df[feature_cols].to_numpy(dtype=np.float32)
    y_train = train_df["Smiling"].to_numpy(dtype=np.int8)

    X_val = val_df[feature_cols].to_numpy(dtype=np.float32)
    y_val = val_df["Smiling"].to_numpy(dtype=np.int8)

    X_test = test_df[feature_cols].to_numpy(dtype=np.float32)
    y_test = test_df["Smiling"].to_numpy(dtype=np.int8)

    print(f"选中特征维度: {X_train.shape[1]}")
    print(f"正样本比例 - 训练集: {y_train.mean():.3f}, 验证集: {y_val.mean():.3f}, 测试集: {y_test.mean():.3f}")

    return X_train, y_train, X_val, y_val, X_test, y_test


def compute_metrics(y_true, y_pred, y_score):
    """计算二分类评估指标"""
    return {
        "acc": float(accuracy_score(y_true, y_pred)),
        "f1": float(f1_score(y_true, y_pred)),
        "precision": float(precision_score(y_true, y_pred)),
        "recall": float(recall_score(y_true, y_pred)),
        "auc": float(roc_auc_score(y_true, y_score)),
    }


def get_positive_scores(model, features):
    """统一获取正类得分"""
    if hasattr(model, "predict_proba"):
        return model.predict_proba(features)[:, 1]
    if hasattr(model, "decision_function"):
        scores = model.decision_function(features)
        scores = np.asarray(scores, dtype=np.float64)
        min_score = scores.min()
        max_score = scores.max()
        if max_score == min_score:
            return np.full_like(scores, 0.5, dtype=np.float64)
        return (scores - min_score) / (max_score - min_score)
    raise ValueError("模型不支持概率或决策分数输出")


def evaluate_model(model, X_train, y_train, X_val, y_val, X_test, y_test):
    """在训练/验证/测试集上统一评估模型"""
    train_pred = model.predict(X_train)
    val_pred = model.predict(X_val)
    test_pred = model.predict(X_test)

    train_score = get_positive_scores(model, X_train)
    val_score = get_positive_scores(model, X_val)
    test_score = get_positive_scores(model, X_test)

    return {
        "train": compute_metrics(y_train, train_pred, train_score),
        "val": compute_metrics(y_val, val_pred, val_score),
        "test": compute_metrics(y_test, test_pred, test_score),
    }


def get_feature_ranking(model, feature_cols):
    """提取特征重要性或系数绝对值"""
    if isinstance(model, Pipeline):
        final_model = model.named_steps["model"]
    else:
        final_model = model

    if hasattr(final_model, "coef_"):
        values = np.abs(final_model.coef_[0])
        importance_type = "abs_coef"
    elif hasattr(final_model, "feature_importances_"):
        values = final_model.feature_importances_
        importance_type = "feature_importance"
    else:
        return None

    ranking = pd.DataFrame({
        "feature": feature_cols,
        "importance": values,
        "importance_type": importance_type,
    }).sort_values("importance", ascending=False)
    return ranking.reset_index(drop=True)


def save_feature_ranking(model, feature_cols, file_name):
    """保存特征排序结果"""
    ranking = get_feature_ranking(model, feature_cols)
    if ranking is None:
        return None
    output_path = os.path.join(BASE_DIR, file_name)
    ranking.to_csv(output_path, index=False, encoding="utf-8-sig")
    return output_path


def is_better_result(candidate_metrics, best_metrics):
    """按照验证集 F1 -> AUC -> Accuracy 选择更优模型"""
    if best_metrics is None:
        return True
    candidate_key = (candidate_metrics["val"]["f1"], candidate_metrics["val"]["auc"], candidate_metrics["val"]["acc"])
    best_key = (best_metrics["val"]["f1"], best_metrics["val"]["auc"], best_metrics["val"]["acc"])
    return candidate_key > best_key


def print_metrics(label, metrics):
    """打印单个数据集评估结果"""
    print(
        f"  {label} - Accuracy: {metrics['acc']:.4f}, F1-Score: {metrics['f1']:.4f}, "
        f"Precision: {metrics['precision']:.4f}, Recall: {metrics['recall']:.4f}, AUC: {metrics['auc']:.4f}"
    )


def train_logistic_regression(X_train, y_train, X_val, y_val, X_test, y_test, feature_cols):
    """算法1: 逻辑回归 + 初步调参"""
    print("\n" + "=" * 60)
    print("算法1: 逻辑回归 (Logistic Regression)")
    print("=" * 60)

    initial_hyperparams = {
        "scaler": "StandardScaler",
        "C": 1.0,
        "max_iter": 1000,
        "class_weight": "balanced",
        "solver": "lbfgs",
    }
    candidate_params = [
        {"C": 0.5, "max_iter": 1000, "class_weight": "balanced", "solver": "lbfgs"},
        {"C": 1.0, "max_iter": 1000, "class_weight": "balanced", "solver": "lbfgs"},
        {"C": 2.0, "max_iter": 1200, "class_weight": "balanced", "solver": "lbfgs"},
    ]

    print("\n初始超参数配置:")
    print(json.dumps(initial_hyperparams, ensure_ascii=False, indent=2))

    best_model = None
    best_metrics = None
    best_params = None
    best_train_time = None
    tuning_rows = []

    for idx, params in enumerate(candidate_params, start=1):
        print(f"\n尝试参数组 {idx}/{len(candidate_params)}: {params}")
        model = Pipeline(
            steps=[
                ("scaler", StandardScaler()),
                ("model", LogisticRegression(random_state=RANDOM_STATE, **params)),
            ]
        )
        start_time = time.time()
        model.fit(X_train, y_train)
        train_time = time.time() - start_time
        metrics = evaluate_model(model, X_train, y_train, X_val, y_val, X_test, y_test)

        print_metrics("训练集", metrics["train"])
        print_metrics("验证集", metrics["val"])
        print_metrics("测试集", metrics["test"])
        print(f"  训练时间: {train_time:.2f}秒")

        tuning_rows.append({
            "model_name": "Logistic Regression",
            "candidate_index": idx,
            "params_json": json.dumps(make_json_safe(params), ensure_ascii=False),
            "val_f1": metrics["val"]["f1"],
            "val_auc": metrics["val"]["auc"],
            "val_acc": metrics["val"]["acc"],
            "test_f1": metrics["test"]["f1"],
            "test_auc": metrics["test"]["auc"],
            "test_acc": metrics["test"]["acc"],
            "train_time": train_time,
        })

        if is_better_result(metrics, best_metrics):
            best_model = model
            best_metrics = metrics
            best_params = params
            best_train_time = train_time

    with open(os.path.join(MODEL_DIR, "logistic_regression_pipeline.pkl"), "wb") as file:
        pickle.dump(best_model, file)
    with open(os.path.join(MODEL_DIR, "scaler_lr.pkl"), "wb") as file:
        pickle.dump(best_model.named_steps["scaler"], file)
    with open(os.path.join(MODEL_DIR, "lr_model.pkl"), "wb") as file:
        pickle.dump(best_model.named_steps["model"], file)

    feature_path = save_feature_ranking(best_model, feature_cols, "logistic_regression_feature_weights.csv")

    print("\n逻辑回归最优参数:")
    print(best_params)

    return {
        "model_name": "Logistic Regression",
        "initial_hyperparams": initial_hyperparams,
        "best_hyperparams": best_params,
        "train_acc": best_metrics["train"]["acc"],
        "val_acc": best_metrics["val"]["acc"],
        "test_acc": best_metrics["test"]["acc"],
        "train_f1": best_metrics["train"]["f1"],
        "val_f1": best_metrics["val"]["f1"],
        "test_f1": best_metrics["test"]["f1"],
        "train_precision": best_metrics["train"]["precision"],
        "val_precision": best_metrics["val"]["precision"],
        "test_precision": best_metrics["test"]["precision"],
        "train_recall": best_metrics["train"]["recall"],
        "val_recall": best_metrics["val"]["recall"],
        "test_recall": best_metrics["test"]["recall"],
        "train_auc": best_metrics["train"]["auc"],
        "val_auc": best_metrics["val"]["auc"],
        "test_auc": best_metrics["test"]["auc"],
        "train_time": best_train_time,
        "feature_ranking_file": feature_path,
        "model_file": os.path.join(MODEL_DIR, "logistic_regression_pipeline.pkl"),
    }, tuning_rows


def train_random_forest(X_train, y_train, X_val, y_val, X_test, y_test, feature_cols):
    """算法2: 随机森林 + 初步调参"""
    print("\n" + "=" * 60)
    print("算法2: 随机森林 (Random Forest)")
    print("=" * 60)

    initial_hyperparams = {
        "n_estimators": 120,
        "max_depth": 10,
        "min_samples_split": 10,
        "min_samples_leaf": 5,
        "class_weight": "balanced_subsample",
        "n_jobs": -1,
    }
    candidate_params = [
        {"n_estimators": 120, "max_depth": 10, "min_samples_split": 10, "min_samples_leaf": 5, "class_weight": "balanced_subsample", "n_jobs": -1},
        {"n_estimators": 180, "max_depth": 14, "min_samples_split": 8, "min_samples_leaf": 3, "class_weight": "balanced_subsample", "n_jobs": -1},
    ]

    print("\n初始超参数配置:")
    print(json.dumps(initial_hyperparams, ensure_ascii=False, indent=2))

    best_model = None
    best_metrics = None
    best_params = None
    best_train_time = None
    tuning_rows = []

    for idx, params in enumerate(candidate_params, start=1):
        print(f"\n尝试参数组 {idx}/{len(candidate_params)}: {params}")
        model = RandomForestClassifier(random_state=RANDOM_STATE, **params)
        start_time = time.time()
        model.fit(X_train, y_train)
        train_time = time.time() - start_time
        metrics = evaluate_model(model, X_train, y_train, X_val, y_val, X_test, y_test)

        print_metrics("训练集", metrics["train"])
        print_metrics("验证集", metrics["val"])
        print_metrics("测试集", metrics["test"])
        print(f"  训练时间: {train_time:.2f}秒")

        tuning_rows.append({
            "model_name": "Random Forest",
            "candidate_index": idx,
            "params_json": json.dumps(make_json_safe(params), ensure_ascii=False),
            "val_f1": metrics["val"]["f1"],
            "val_auc": metrics["val"]["auc"],
            "val_acc": metrics["val"]["acc"],
            "test_f1": metrics["test"]["f1"],
            "test_auc": metrics["test"]["auc"],
            "test_acc": metrics["test"]["acc"],
            "train_time": train_time,
        })

        if is_better_result(metrics, best_metrics):
            best_model = model
            best_metrics = metrics
            best_params = params
            best_train_time = train_time

    with open(os.path.join(MODEL_DIR, "rf_model.pkl"), "wb") as file:
        pickle.dump(best_model, file)

    feature_path = save_feature_ranking(best_model, feature_cols, "random_forest_feature_importance.csv")

    print("\n随机森林最优参数:")
    print(best_params)

    return {
        "model_name": "Random Forest",
        "initial_hyperparams": initial_hyperparams,
        "best_hyperparams": best_params,
        "train_acc": best_metrics["train"]["acc"],
        "val_acc": best_metrics["val"]["acc"],
        "test_acc": best_metrics["test"]["acc"],
        "train_f1": best_metrics["train"]["f1"],
        "val_f1": best_metrics["val"]["f1"],
        "test_f1": best_metrics["test"]["f1"],
        "train_precision": best_metrics["train"]["precision"],
        "val_precision": best_metrics["val"]["precision"],
        "test_precision": best_metrics["test"]["precision"],
        "train_recall": best_metrics["train"]["recall"],
        "val_recall": best_metrics["val"]["recall"],
        "test_recall": best_metrics["test"]["recall"],
        "train_auc": best_metrics["train"]["auc"],
        "val_auc": best_metrics["val"]["auc"],
        "test_auc": best_metrics["test"]["auc"],
        "train_time": best_train_time,
        "feature_ranking_file": feature_path,
        "model_file": os.path.join(MODEL_DIR, "rf_model.pkl"),
    }, tuning_rows


def train_extra_trees(X_train, y_train, X_val, y_val, X_test, y_test, feature_cols):
    """算法3: 极端随机树 + 初步调参"""
    print("\n" + "=" * 60)
    print("算法3: 极端随机树 (Extra Trees)")
    print("=" * 60)

    initial_hyperparams = {
        "n_estimators": 160,
        "max_depth": None,
        "min_samples_split": 10,
        "min_samples_leaf": 2,
        "class_weight": "balanced_subsample",
        "n_jobs": -1,
    }
    candidate_params = [
        {"n_estimators": 160, "max_depth": None, "min_samples_split": 10, "min_samples_leaf": 2, "class_weight": "balanced_subsample", "n_jobs": -1},
        {"n_estimators": 220, "max_depth": 18, "min_samples_split": 6, "min_samples_leaf": 1, "class_weight": "balanced_subsample", "n_jobs": -1},
    ]

    print("\n初始超参数配置:")
    print(json.dumps(initial_hyperparams, ensure_ascii=False, indent=2))

    best_model = None
    best_metrics = None
    best_params = None
    best_train_time = None
    tuning_rows = []

    for idx, params in enumerate(candidate_params, start=1):
        print(f"\n尝试参数组 {idx}/{len(candidate_params)}: {params}")
        model = ExtraTreesClassifier(random_state=RANDOM_STATE, **params)
        start_time = time.time()
        model.fit(X_train, y_train)
        train_time = time.time() - start_time
        metrics = evaluate_model(model, X_train, y_train, X_val, y_val, X_test, y_test)

        print_metrics("训练集", metrics["train"])
        print_metrics("验证集", metrics["val"])
        print_metrics("测试集", metrics["test"])
        print(f"  训练时间: {train_time:.2f}秒")

        tuning_rows.append({
            "model_name": "Extra Trees",
            "candidate_index": idx,
            "params_json": json.dumps(make_json_safe(params), ensure_ascii=False),
            "val_f1": metrics["val"]["f1"],
            "val_auc": metrics["val"]["auc"],
            "val_acc": metrics["val"]["acc"],
            "test_f1": metrics["test"]["f1"],
            "test_auc": metrics["test"]["auc"],
            "test_acc": metrics["test"]["acc"],
            "train_time": train_time,
        })

        if is_better_result(metrics, best_metrics):
            best_model = model
            best_metrics = metrics
            best_params = params
            best_train_time = train_time

    with open(os.path.join(MODEL_DIR, "extra_trees_model.pkl"), "wb") as file:
        pickle.dump(best_model, file)

    feature_path = save_feature_ranking(best_model, feature_cols, "extra_trees_feature_importance.csv")

    print("\n极端随机树最优参数:")
    print(best_params)

    return {
        "model_name": "Extra Trees",
        "initial_hyperparams": initial_hyperparams,
        "best_hyperparams": best_params,
        "train_acc": best_metrics["train"]["acc"],
        "val_acc": best_metrics["val"]["acc"],
        "test_acc": best_metrics["test"]["acc"],
        "train_f1": best_metrics["train"]["f1"],
        "val_f1": best_metrics["val"]["f1"],
        "test_f1": best_metrics["test"]["f1"],
        "train_precision": best_metrics["train"]["precision"],
        "val_precision": best_metrics["val"]["precision"],
        "test_precision": best_metrics["test"]["precision"],
        "train_recall": best_metrics["train"]["recall"],
        "val_recall": best_metrics["val"]["recall"],
        "test_recall": best_metrics["test"]["recall"],
        "train_auc": best_metrics["train"]["auc"],
        "val_auc": best_metrics["val"]["auc"],
        "test_auc": best_metrics["test"]["auc"],
        "train_time": best_train_time,
        "feature_ranking_file": feature_path,
        "model_file": os.path.join(MODEL_DIR, "extra_trees_model.pkl"),
    }, tuning_rows


def write_experiment_methods(split_summary, selected_features, results):
    """输出实验方法章节初稿"""
    result_by_name = {result["model_name"]: result for result in results}
    output_path = os.path.join(BASE_DIR, "实验方法章节.txt")
    content = f"""第9章 Week13 实验方法章节（初稿）

一、任务定义

本实验针对 CelebA 数据集中的 Smiling 标签开展二分类建模任务，目标是根据 Week12 预处理阶段得到的结构化人脸属性与几何特征，对样本是否微笑进行自动识别。该任务属于典型的监督学习二分类问题，标签取值为 0（不微笑）和 1（微笑）。

二、数据来源与特征输入

实验使用的数据来源于 Week12 生成的 processed_data/celeba_merged_cleaned.csv。经过前期的数据清洗、异常值处理、特征工程和特征选择后，最终从候选特征中保留了 {len(selected_features)} 个入模特征。这些特征由 39 个人脸属性特征、若干几何测量特征以及统计特征共同组成，能够从面部结构、表情相关几何比例和人物属性等多个维度刻画微笑状态。

三、数据划分策略

为了保证模型评估的公平性与可复现性，本实验使用固定随机种子 {split_summary['random_state']} 对全量样本进行了分层抽样划分。划分比例为训练集 70%、验证集 15%、测试集 15%。其中训练集用于模型拟合，验证集用于候选模型比较与初步调参，测试集仅用于最终泛化性能评估。由于采用了基于 Smiling 标签的 stratify 分层采样，因此三个子集中的正样本比例保持基本一致：训练集为 {split_summary['splits']['train']['smiling_positive_rate']:.4f}，验证集为 {split_summary['splits']['val']['smiling_positive_rate']:.4f}，测试集为 {split_summary['splits']['test']['smiling_positive_rate']:.4f}。

四、候选算法选择依据

结合当前任务的数据特点，本实验选择了 3 种适合结构化表格数据的候选机器学习算法。

1. 逻辑回归（Logistic Regression）
逻辑回归适合处理二分类任务，训练速度快、可解释性强，能够作为结构化数据任务的重要线性基线模型。由于本任务中存在大量 0/1 属性特征和连续几何特征，逻辑回归可以用于检验特征空间是否接近线性可分。

2. 随机森林（Random Forest）
随机森林通过多棵决策树的集成能够学习非线性边界和特征交互关系，对异常值和复杂特征关系有较好的鲁棒性。同时，该模型支持输出特征重要性，有利于后续解释哪些属性和几何特征对微笑识别贡献最大。

3. 极端随机树（Extra Trees）
极端随机树同样属于树集成模型，但在节点划分上引入了更强的随机性，通常训练速度较快、泛化能力较好。将其作为第三个候选算法，可以与随机森林形成同类模型的对照，并观察更强随机化策略对验证集和测试集性能的影响。

五、模型训练与初步调参方案

本实验未直接采用大规模网格搜索，而是遵循“先建立强基线、再进行轻量级验证集调参”的原则，对每个模型设置少量候选参数组，并以验证集 F1-Score 作为主要选择指标，在验证集 F1 相同的情况下再参考 AUC 和 Accuracy。

逻辑回归的初始配置为 StandardScaler + LogisticRegression(C=1.0, max_iter=1000, class_weight='balanced', solver='lbfgs')，并围绕正则化强度 C 做了 3 组候选尝试。

随机森林的初始配置为 RandomForestClassifier(n_estimators=120, max_depth=10, min_samples_split=10, min_samples_leaf=5, class_weight='balanced_subsample')，并进一步尝试了更高树数和更深树深度的参数组合。

极端随机树的初始配置为 ExtraTreesClassifier(n_estimators=160, max_depth=None, min_samples_split=10, min_samples_leaf=2, class_weight='balanced_subsample')，同时测试了更大树数与更小叶节点约束的参数组合。

六、评估指标

为了全面衡量模型表现，本实验同时记录 Accuracy、Precision、Recall、F1-Score 和 ROC-AUC。其中，F1-Score 兼顾了精确率和召回率，适合作为二分类比较时的主要指标；ROC-AUC 用于评价模型排序能力和阈值无关性能；Accuracy 则反映总体分类正确率。

七、当前实验结果概述

根据本轮训练结果，3 个候选算法均已完成训练、验证与测试。各模型的详细指标、最优参数、候选参数搜索记录以及数据划分明细，均已分别输出到 model_results.csv、tuning_results.csv、hyperparameter_records.json 和 data_split_assignments.csv 中。当前验证集表现最优的模型为 {max(results, key=lambda item: item['val_f1'])['model_name']}。其中，逻辑回归验证集 F1 为 {result_by_name['Logistic Regression']['val_f1']:.4f}，随机森林验证集 F1 为 {result_by_name['Random Forest']['val_f1']:.4f}，极端随机树验证集 F1 为 {result_by_name['Extra Trees']['val_f1']:.4f}。

八、方法章节可延展方向

后续在正式实验报告中，可以在本节基础上继续补充混淆矩阵、ROC 曲线、特征重要性可视化，以及误分类样本分析等内容，从而形成更加完整的实验方法与结果分析章节。
"""
    with open(output_path, "w", encoding="utf-8") as file:
        file.write(content)
    return output_path

def main():
    """主函数"""
    print("=" * 60)
    print("Week 13: 第9章 人脸属性分析 - 模型训练")
    print("=" * 60)

    print("\n加载预处理数据...")
    train_df, val_df, test_df, selected_features, split_summary, split_assignments = load_processed_data()

    split_assignments.to_csv(os.path.join(BASE_DIR, "data_split_assignments.csv"), index=False, encoding="utf-8-sig")
    with open(os.path.join(BASE_DIR, "split_summary.json"), "w", encoding="utf-8") as file:
        json.dump(make_json_safe(split_summary), file, ensure_ascii=False, indent=2)

    print("\n准备筛选特征...")
    X_train, y_train, X_val, y_val, X_test, y_test = prepare_selected_features(
        train_df, val_df, test_df, selected_features
    )

    results = []
    tuning_rows = []

    result_lr, tuning_lr = train_logistic_regression(X_train, y_train, X_val, y_val, X_test, y_test, selected_features)
    results.append(result_lr)
    tuning_rows.extend(tuning_lr)

    result_rf, tuning_rf = train_random_forest(X_train, y_train, X_val, y_val, X_test, y_test, selected_features)
    results.append(result_rf)
    tuning_rows.extend(tuning_rf)

    result_et, tuning_et = train_extra_trees(X_train, y_train, X_val, y_val, X_test, y_test, selected_features)
    results.append(result_et)
    tuning_rows.extend(tuning_et)

    print("\n" + "=" * 60)
    print("模型性能汇总")
    print("=" * 60)

    for result in results:
        print(f"\n{result['model_name']}: ")
        print(f"  验证集 Accuracy: {result['val_acc']:.4f}")
        print(f"  测试集 Accuracy: {result['test_acc']:.4f}")
        print(f"  验证集 F1-Score: {result['val_f1']:.4f}")
        print(f"  测试集 F1-Score: {result['test_f1']:.4f}")
        print(f"  验证集 AUC: {result['val_auc']:.4f}")
        print(f"  测试集 AUC: {result['test_auc']:.4f}")
        print(f"  训练时间: {result['train_time']:.2f}秒")

    results_df = pd.DataFrame(
        [
            {
                **{key: value for key, value in result.items() if key not in {"initial_hyperparams", "best_hyperparams"}},
                "initial_hyperparams": json.dumps(make_json_safe(result["initial_hyperparams"]), ensure_ascii=False),
                "best_hyperparams": json.dumps(make_json_safe(result["best_hyperparams"]), ensure_ascii=False),
            }
            for result in results
        ]
    )
    results_df = results_df.sort_values(["val_f1", "val_auc", "val_acc"], ascending=False)
    results_df.to_csv(os.path.join(BASE_DIR, "model_results.csv"), index=False, encoding="utf-8-sig")

    tuning_df = pd.DataFrame(tuning_rows)
    tuning_df.to_csv(os.path.join(BASE_DIR, "tuning_results.csv"), index=False, encoding="utf-8-sig")

    hyperparameter_records = {
        result["model_name"]: {
            "initial_hyperparams": result["initial_hyperparams"],
            "best_hyperparams": result["best_hyperparams"],
            "selection_metric": "验证集F1-Score",
        }
        for result in results
    }
    with open(os.path.join(BASE_DIR, "hyperparameter_records.json"), "w", encoding="utf-8") as file:
        json.dump(make_json_safe(hyperparameter_records), file, ensure_ascii=False, indent=2)

    methods_path = write_experiment_methods(split_summary, selected_features, results)

    best_model = max(results, key=lambda item: (item["val_f1"], item["val_auc"], item["val_acc"]))

    print("\n结果文件已输出:")
    print(f"  - {os.path.join(BASE_DIR, 'model_results.csv')}")
    print(f"  - {os.path.join(BASE_DIR, 'tuning_results.csv')}")
    print(f"  - {os.path.join(BASE_DIR, 'hyperparameter_records.json')}")
    print(f"  - {os.path.join(BASE_DIR, 'split_summary.json')}")
    print(f"  - {os.path.join(BASE_DIR, 'data_split_assignments.csv')}")
    print(f"  - {methods_path}")

    print("\n最佳候选模型:")
    print(f"  {best_model['model_name']} | 验证集 F1={best_model['val_f1']:.4f} | 测试集 F1={best_model['test_f1']:.4f}")

    print("\n" + "=" * 60)
    print("训练完成！")
    print("=" * 60)

if __name__ == "__main__":
    main()
