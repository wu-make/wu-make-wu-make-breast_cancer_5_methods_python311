# -*- coding: utf-8 -*-
import subprocess, sys
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from common_utils import preprocessing_summary
scripts=['A_pca_svm.py','B_kmeans_svm.py','C_ga_svm.py','D_pso_svm.py','E_aco_svm.py']
for s in scripts:
    print('\n'+'#'*80+'\nRunning '+s+'\n'+'#'*80)
    subprocess.run([sys.executable,s],check=True)
Path('outputs').mkdir(exist_ok=True)
pd.DataFrame([preprocessing_summary()]).to_csv('outputs/preprocessing_summary.csv',index=False,encoding='utf-8-sig')
rows=[]
for s in scripts:
    method=Path(s).stem
    f=Path('outputs')/method/f'{method}_metrics.csv'
    d=pd.read_csv(f); d.insert(0,'Method',method); rows.append(d)
if rows:
    sm=pd.concat(rows,ignore_index=True); sm.to_csv('outputs/all_methods_metrics_summary.csv',index=False,encoding='utf-8-sig'); print(sm[['Method','Accuracy','Precision','Recall','F1-score','AUC']])
    plot_df=sm.set_index('Method')[['Accuracy','Precision','Recall','F1-score','AUC']]
    ax=plot_df.plot(kind='bar',figsize=(10,5.6),ylim=(0.75,1.02),rot=20)
    ax.set_ylabel('Score')
    ax.set_title('Five Methods Performance Comparison')
    ax.grid(axis='y',alpha=.3)
    ax.legend(loc='upper center',bbox_to_anchor=(.5,1.16),ncol=5,fontsize=8,frameon=False)
    plt.tight_layout()
    plt.savefig('outputs/all_methods_metrics_comparison.png',dpi=300)
    plt.close()
