# -*- coding: utf-8 -*-
from pathlib import Path
import numpy as np, matplotlib.pyplot as plt
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.svm import SVC
from common_utils import *
def main():
    out=ensure_dir('outputs/A_pca_svm'); X,y,Xtr,Xte,ytr,yte,fn,tn=get_dataset()
    model=Pipeline([('scaler',StandardScaler()),('pca',PCA(n_components=.95,random_state=RANDOM_STATE)),('svm',SVC(kernel='rbf',C=1,gamma='scale',probability=True,random_state=RANDOM_STATE))])
    evaluate(model,Xtr,Xte,ytr,yte,out,'A_pca_svm')
    Xs=StandardScaler().fit_transform(X); p=PCA(n_components=2,random_state=RANDOM_STATE); X2=p.fit_transform(Xs); plt.figure(figsize=(7,5))
    for lab in np.unique(y): plt.scatter(X2[y==lab,0],X2[y==lab,1],s=28,alpha=.75,label=tn[lab])
    plt.xlabel(f'PC1 ({p.explained_variance_ratio_[0]*100:.2f}% variance)'); plt.ylabel(f'PC2 ({p.explained_variance_ratio_[1]*100:.2f}% variance)'); plt.title('PCA 2D Scatter Plot'); plt.legend(); plt.grid(alpha=.3); plt.tight_layout(); plt.savefig(out/'A_pca_svm_pca_scatter.png',dpi=300); plt.close()
    pca=model.named_steps['pca']; cum=np.cumsum(pca.explained_variance_ratio_); plt.figure(figsize=(7,5)); plt.plot(range(1,len(cum)+1),cum,marker='o'); plt.xlabel('Number of Principal Components'); plt.ylabel('Cumulative Explained Variance Ratio'); plt.title('PCA Cumulative Explained Variance'); plt.grid(alpha=.3); plt.tight_layout(); plt.savefig(out/'A_pca_svm_pca_cumulative_variance.png',dpi=300); plt.close()
    detection_plot(model,Xtr,Xte,yte,fn,out,'A_pca_svm'); print('PCA retained components:',pca.n_components_,'variance:',sum(pca.explained_variance_ratio_))
if __name__=='__main__': main()
