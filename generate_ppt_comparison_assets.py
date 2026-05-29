# -*- coding: utf-8 -*-
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib import font_manager
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

from common_utils import get_dataset


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs" / "ppt_comparison_assets"

METHOD_LABELS = {
    "A_pca_svm": "PCA+SVM",
    "B_kmeans_svm": "KMeans+SVM",
    "C_ga_svm": "GA+SVM",
    "D_pso_svm": "PSO+SVM",
    "E_aco_svm": "ACO+SVM",
}

COLORS = {
    "PCA+SVM": "#244496",
    "KMeans+SVM": "#3b66eb",
    "GA+SVM": "#2f9b5e",
    "PSO+SVM": "#ee8b2d",
    "ACO+SVM": "#d64040",
}


def setup_style():
    candidates = [
        "Microsoft YaHei", "SimHei", "SimSun", "Noto Sans CJK SC",
        "Source Han Sans SC", "Arial Unicode MS"
    ]
    installed = {f.name for f in font_manager.fontManager.ttflist}
    for name in candidates:
        if name in installed:
            plt.rcParams["font.sans-serif"] = [name, "Times New Roman", "DejaVu Sans"]
            break
    else:
        plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
    plt.rcParams["font.family"] = "sans-serif"
    plt.rcParams["axes.unicode_minus"] = False
    plt.rcParams["figure.dpi"] = 130


def load_metrics():
    df = pd.read_csv(ROOT / "outputs" / "all_methods_metrics_summary.csv")
    df["Method Label"] = df["Method"].map(METHOD_LABELS)
    return df


def save_table_png(df, path, title, fontsize=11, scale_y=1.45):
    fig_h = max(2.4, 0.42 * len(df) + 1.2)
    fig, ax = plt.subplots(figsize=(11.2, fig_h))
    ax.axis("off")
    ax.set_title(title, fontsize=18, fontweight="bold", color="#244496", pad=12)
    table = ax.table(
        cellText=df.values,
        colLabels=df.columns,
        loc="center",
        cellLoc="center",
        colLoc="center",
    )
    table.auto_set_font_size(False)
    table.set_fontsize(fontsize)
    table.scale(1, scale_y)
    for (r, c), cell in table.get_celld().items():
        cell.set_edgecolor("#d6deef")
        if r == 0:
            cell.set_facecolor("#244496")
            cell.get_text().set_color("white")
            cell.get_text().set_weight("bold")
        elif r % 2 == 0:
            cell.set_facecolor("#f4f7ff")
        else:
            cell.set_facecolor("white")
    fig.tight_layout()
    fig.savefig(path, dpi=300, bbox_inches="tight")
    plt.close(fig)


def add_value_labels(ax, fmt="{:.3f}", dy=0.006, fontsize=9):
    for patch in ax.patches:
        h = patch.get_height()
        if np.isfinite(h):
            ax.text(
                patch.get_x() + patch.get_width() / 2,
                h + dy,
                fmt.format(h),
                ha="center",
                va="bottom",
                fontsize=fontsize,
                color="#333333",
            )


def metrics_tables(df):
    table = df[[
        "Method Label", "Accuracy", "Precision", "Recall", "F1-score", "AUC",
        "Malignant Precision", "Malignant Recall", "Malignant F1-score"
    ]].copy()
    table.columns = [
        "方法", "Accuracy", "Precision", "Recall", "F1", "AUC",
        "恶性Precision", "恶性Recall", "恶性F1"
    ]
    for col in table.columns[1:]:
        table[col] = table[col].map(lambda x: f"{x:.4f}")
    table.to_csv(OUT / "comparison_metrics_table.csv", index=False, encoding="utf-8-sig")
    save_table_png(table, OUT / "comparison_metrics_table.png", "五种方法综合指标对比", fontsize=10.5)

    rank = pd.DataFrame({
        "排名维度": ["总体准确率", "AUC", "恶性召回率", "F1-score", "训练速度"],
        "第1名": [
            df.loc[df["Accuracy"].idxmax(), "Method Label"],
            df.loc[df["AUC"].idxmax(), "Method Label"],
            df.loc[df["Malignant Recall"].idxmax(), "Method Label"],
            df.loc[df["F1-score"].idxmax(), "Method Label"],
            df.loc[df["Train Time(s)"].idxmin(), "Method Label"],
        ],
        "数值": [
            f'{df["Accuracy"].max():.4f}',
            f'{df["AUC"].max():.4f}',
            f'{df["Malignant Recall"].max():.4f}',
            f'{df["F1-score"].max():.4f}',
            f'{df["Train Time(s)"].min():.4f}s',
        ],
        "汇报解读": [
            "整体分类正确率最高",
            "排序区分能力最好",
            "更少漏判恶性样本",
            "Precision与Recall更均衡",
            "运行成本最低",
        ],
    })
    rank.to_csv(OUT / "comparison_rank_table.csv", index=False, encoding="utf-8-sig")
    save_table_png(rank, OUT / "comparison_rank_table.png", "关键结论速览表", fontsize=11)


def feature_tables():
    _, _, Xtr, _, ytr, _, _, _ = get_dataset()
    pca_components = PCA(n_components=.95, random_state=42).fit(
        StandardScaler().fit_transform(Xtr)
    ).n_components_

    rows = [
        {"方法": "PCA+SVM", "进入SVM的特征/成分数": int(pca_components), "噪声特征数": "-", "说明": "PCA保留95%累计方差"},
        {"方法": "KMeans+SVM", "进入SVM的特征/成分数": Xtr.shape[1] + 2, "噪声特征数": "30", "说明": "原特征+2个聚类距离"},
    ]
    for method in ["C_ga_svm", "D_pso_svm", "E_aco_svm"]:
        path = ROOT / "outputs" / method / f"{method}_selected_features.csv"
        sel = pd.read_csv(path)
        noise_count = int(sel["selected_feature_name"].astype(str).str.startswith("random_noise_").sum())
        rows.append({
            "方法": METHOD_LABELS[method],
            "进入SVM的特征/成分数": len(sel),
            "噪声特征数": noise_count,
            "说明": "智能优化选择特征子集",
        })

    table = pd.DataFrame(rows)
    table.to_csv(OUT / "feature_complexity_table.csv", index=False, encoding="utf-8-sig")
    save_table_png(table, OUT / "feature_complexity_table.png", "特征规模与噪声特征对比", fontsize=10.5)
    return table


def plot_core_metrics(df):
    plot = df.set_index("Method Label")[["Accuracy", "F1-score", "AUC"]]
    ax = plot.plot(kind="bar", figsize=(10.2, 5.4), color=["#244496", "#2f9b5e", "#8a63be"], rot=0)
    ax.set_title("核心分类指标对比", fontsize=18, fontweight="bold", color="#244496", pad=14)
    ax.set_ylabel("Score")
    ax.set_xlabel("")
    ax.set_ylim(0.88, 1.01)
    ax.grid(axis="y", alpha=.25)
    ax.legend(loc="upper center", bbox_to_anchor=(.5, -.10), ncol=3, frameon=False)
    add_value_labels(ax, dy=.003, fontsize=8)
    plt.tight_layout()
    plt.savefig(OUT / "core_metrics_grouped_bar.png", dpi=300, bbox_inches="tight")
    plt.close()


def plot_malignant_metrics(df):
    plot = df.set_index("Method Label")[["Malignant Precision", "Malignant Recall", "Malignant F1-score"]]
    ax = plot.plot(kind="bar", figsize=(10.4, 5.4), color=["#3b66eb", "#d64040", "#ee8b2d"], rot=0)
    ax.set_title("恶性类别指标对比：关注漏诊风险", fontsize=18, fontweight="bold", color="#244496", pad=14)
    ax.set_ylabel("Score")
    ax.set_xlabel("")
    ax.set_ylim(0.78, 1.01)
    ax.grid(axis="y", alpha=.25)
    ax.legend(["恶性Precision", "恶性Recall", "恶性F1"], loc="upper center", bbox_to_anchor=(.5, -.10), ncol=3, frameon=False)
    add_value_labels(ax, dy=.004, fontsize=8)
    plt.tight_layout()
    plt.savefig(OUT / "malignant_metrics_grouped_bar.png", dpi=300, bbox_inches="tight")
    plt.close()


def plot_scatter(df):
    fig, ax = plt.subplots(figsize=(8.6, 5.4))
    for _, row in df.iterrows():
        label = row["Method Label"]
        ax.scatter(row["Accuracy"], row["AUC"], s=900 * row["Malignant Recall"],
                   color=COLORS[label], alpha=.78, edgecolor="white", linewidth=1.5)
        ax.text(row["Accuracy"] + .001, row["AUC"] + .0004, label, fontsize=11, weight="bold")
    ax.set_title("Accuracy-AUC二维对比\n气泡越大表示恶性召回率越高", fontsize=17, fontweight="bold", color="#244496")
    ax.set_xlabel("Accuracy")
    ax.set_ylabel("AUC")
    ax.set_xlim(df["Accuracy"].min() - .01, df["Accuracy"].max() + .015)
    ax.set_ylim(df["AUC"].min() - .004, df["AUC"].max() + .004)
    ax.grid(alpha=.25)
    plt.tight_layout()
    plt.savefig(OUT / "accuracy_auc_bubble.png", dpi=300, bbox_inches="tight")
    plt.close()


def plot_time(df):
    x = np.arange(len(df))
    fig, ax = plt.subplots(figsize=(9.6, 5.0))
    bars = ax.bar(x, df["Train Time(s)"], color=[COLORS[m] for m in df["Method Label"]])
    ax.set_yscale("log")
    ax.set_xticks(x)
    ax.set_xticklabels(df["Method Label"])
    ax.set_ylabel("Train Time(s), log scale")
    ax.set_title("训练耗时对比：KMeans步骤成本最高", fontsize=18, fontweight="bold", color="#244496")
    ax.grid(axis="y", alpha=.25)
    for bar, val in zip(bars, df["Train Time(s)"]):
        ax.text(bar.get_x() + bar.get_width() / 2, val * 1.15, f"{val:.4f}s",
                ha="center", va="bottom", fontsize=9)
    plt.tight_layout()
    plt.savefig(OUT / "training_time_log_bar.png", dpi=300, bbox_inches="tight")
    plt.close()


def plot_features(feature_df):
    fig, ax = plt.subplots(figsize=(9.6, 5.0))
    colors = [COLORS[m] for m in feature_df["方法"]]
    bars = ax.bar(feature_df["方法"], feature_df["进入SVM的特征/成分数"], color=colors)
    ax.set_title("进入SVM的特征/成分数量对比", fontsize=18, fontweight="bold", color="#244496")
    ax.set_ylabel("Feature / Component Count")
    ax.grid(axis="y", alpha=.25)
    for bar, val in zip(bars, feature_df["进入SVM的特征/成分数"]):
        ax.text(bar.get_x() + bar.get_width() / 2, val + 1, str(val), ha="center", fontsize=10)
    plt.tight_layout()
    plt.savefig(OUT / "feature_complexity_bar.png", dpi=300, bbox_inches="tight")
    plt.close()


def plot_radar(df):
    radar = df[["Method Label", "Accuracy", "AUC", "F1-score", "Malignant Recall", "Train Time(s)"]].copy()
    max_time = radar["Train Time(s)"].max()
    min_time = radar["Train Time(s)"].min()
    radar["Speed"] = 1 - (radar["Train Time(s)"] - min_time) / (max_time - min_time + 1e-12)
    metrics = ["Accuracy", "AUC", "F1-score", "Malignant Recall", "Speed"]
    labels = ["准确率", "AUC", "F1", "恶性召回", "速度"]
    angles = np.linspace(0, 2 * np.pi, len(metrics), endpoint=False).tolist()
    angles += angles[:1]

    fig, ax = plt.subplots(figsize=(7.2, 6.2), subplot_kw={"polar": True})
    for _, row in radar.iterrows():
        values = [row[m] for m in metrics]
        values += values[:1]
        label = row["Method Label"]
        ax.plot(angles, values, label=label, color=COLORS[label], linewidth=2)
        ax.fill(angles, values, color=COLORS[label], alpha=.08)
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(labels, fontsize=11)
    ax.set_ylim(0, 1)
    ax.set_yticks([.8, .9, 1.0])
    ax.set_yticklabels(["0.8", "0.9", "1.0"], fontsize=8)
    ax.set_title("综合雷达图：性能与速度的平衡", fontsize=17, fontweight="bold", color="#244496", pad=20)
    ax.legend(loc="upper center", bbox_to_anchor=(.5, -.05), ncol=5, frameon=False, fontsize=9)
    plt.tight_layout()
    plt.savefig(OUT / "overall_radar.png", dpi=300, bbox_inches="tight")
    plt.close()


def main():
    setup_style()
    OUT.mkdir(parents=True, exist_ok=True)
    df = load_metrics()
    metrics_tables(df)
    feature_df = feature_tables()
    plot_core_metrics(df)
    plot_malignant_metrics(df)
    plot_scatter(df)
    plot_time(df)
    plot_features(feature_df)
    plot_radar(df)
    print(f"Comparison assets saved to: {OUT}")


if __name__ == "__main__":
    main()
