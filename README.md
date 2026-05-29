# 乳腺癌诊断的模式识别方法对比

模式识别课程作业：基于 Breast Cancer Wisconsin Diagnostic Dataset，用 5 种不同思路完成乳腺癌二分类诊断，并比较加噪声后的模型表现。

## 数据与任务

- 数据来源：`sklearn.datasets.load_breast_cancer()`
- 样本数：569
- 原始特征：30 个细胞核形态数值特征
- 类别：恶性 `malignant`、良性 `benign`
- 任务：二分类模式识别

## 数据预处理

统一在 `common_utils.py` 的 `get_dataset()` 中完成：

- 分层划分训练集/测试集，比例 80/20
- 中位数缺失值填补，只在训练集上拟合
- 加入测量噪声：`0.35 * training feature std`
- 追加 30 个随机无关噪声特征
- 最终特征数：60

预处理摘要见 `outputs/preprocessing_summary.csv`。

## 五种方法

| 文件 | 方法 | 核心思想 |
|---|---|---|
| `A_pca_svm.py` | PCA + SVM | PCA 保留 95% 方差后用 RBF-SVM 分类 |
| `B_kmeans_svm.py` | KMeans + SVM | 将样本到聚类中心的距离作为补充特征 |
| `C_ga_svm.py` | GA + SVM | 遗传算法搜索特征子集 |
| `D_pso_svm.py` | PSO + SVM | 粒子群同时优化特征子集、C 和 gamma |
| `E_aco_svm.py` | ACO + SVM | 蚁群算法根据信息素选择特征子集 |

## 运行方式

```bash
pip install -r requirements.txt
python run_all_methods.py
```

如果本机默认 `python` 不是 3.11，可使用：

```bash
py -3.11 run_all_methods.py
```

## 结果

总结果表：

- `outputs/all_methods_metrics_summary.csv`

总对比图：

- `outputs/all_methods_metrics_comparison.png`

中文汇报 PPT：

- `outputs/模式识别_乳腺癌诊断_第十四小组.pptx`

当前加噪声后的 Accuracy：

| 方法 | Accuracy | AUC | Malignant Recall |
|---|---:|---:|---:|
| PCA + SVM | 0.9561 | 0.9888 | 0.9524 |
| KMeans + SVM | 0.9474 | 0.9914 | 0.9286 |
| GA + SVM | 0.9298 | 0.9828 | 0.9048 |
| PSO + SVM | 0.9123 | 0.9848 | 0.9762 |
| ACO + SVM | 0.9474 | 0.9828 | 0.9524 |

## 小组信息

第十四小组：吴亚豪、徐校、丁关茗、张泽锦、戴承乾。

