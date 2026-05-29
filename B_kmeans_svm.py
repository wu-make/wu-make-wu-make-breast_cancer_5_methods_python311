# -*- coding: utf-8 -*-
from pathlib import Path
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score, adjusted_rand_score
from sklearn.svm import SVC
from common_utils import *
class KMeansSVM(BaseEstimator,ClassifierMixin):
    def __init__(self): pass
    def fit(self,X,y):
        self.scaler=StandardScaler().fit(X); Xs=self.scaler.transform(X); self.km=KMeans(n_clusters=2,n_init=10,random_state=RANDOM_STATE).fit(Xs); Z=np.c_[Xs,self.km.transform(Xs)]; self.svm=SVC(kernel='rbf',C=1,gamma='scale',probability=True,random_state=RANDOM_STATE).fit(Z,y); self.classes_=self.svm.classes_; return self
    def predict(self,X): Xs=self.scaler.transform(X); return self.svm.predict(np.c_[Xs,self.km.transform(Xs)])
    def predict_proba(self,X): Xs=self.scaler.transform(X); return self.svm.predict_proba(np.c_[Xs,self.km.transform(Xs)])
def main():
    out=ensure_dir('outputs/B_kmeans_svm'); X,y,Xtr,Xte,ytr,yte,fn,tn=get_dataset(); model=KMeansSVM(); evaluate(model,Xtr,Xte,ytr,yte,out,'B_kmeans_svm')
    Xs=StandardScaler().fit_transform(Xtr); km=KMeans(n_clusters=2,n_init=10,random_state=RANDOM_STATE).fit(Xs); labels=km.labels_; sil=silhouette_score(Xs,labels); ari=adjusted_rand_score(ytr,labels); p=PCA(n_components=2,random_state=RANDOM_STATE); X2=p.fit_transform(Xs); c2=p.transform(km.cluster_centers_)
    plt.figure(figsize=(7,5));
    for c in np.unique(labels): plt.scatter(X2[labels==c,0],X2[labels==c,1],s=28,alpha=.75,label=f'Cluster {c}')
    plt.scatter(c2[:,0],c2[:,1],s=180,marker='X',label='Centers'); plt.title(f'K-means Clustering\nSilhouette={sil:.4f}, ARI={ari:.4f}'); plt.legend(); plt.grid(alpha=.3); plt.tight_layout(); plt.savefig(out/'B_kmeans_svm_cluster_plot.png',dpi=300); plt.close(); pd.DataFrame([{'silhouette_score':sil,'adjusted_rand_index':ari}]).to_csv(out/'B_kmeans_svm_cluster_metrics.csv',index=False,encoding='utf-8-sig')
    detection_plot(model,Xtr,Xte,yte,fn,out,'B_kmeans_svm')
if __name__=='__main__': main()
