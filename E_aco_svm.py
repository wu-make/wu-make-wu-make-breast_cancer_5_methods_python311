# -*- coding: utf-8 -*-
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
from common_utils import *
def fit_score(mask,Xa,Xv,ya,yv):
    if mask.sum()==0: return 0
    m=Pipeline([('scaler',StandardScaler()),('svm',SVC(kernel='rbf',C=1,gamma='scale',probability=False,random_state=RANDOM_STATE))]); m.fit(Xa[:,mask],ya); acc=accuracy_score(yv,m.predict(Xv[:,mask])); return .98*acc+.02*(1-mask.sum()/len(mask))
def aco(Xtr,ytr,ants=12,iters=10):
    rng=np.random.default_rng(RANDOM_STATE); n=Xtr.shape[1]; Xa,Xv,ya,yv=train_test_split(Xtr,ytr,test_size=.25,stratify=ytr,random_state=RANDOM_STATE); ph=np.full(n,.5); best=None; bf=-1; hist=[]; phhist=[]
    for it in range(iters):
        masks=[]; fits=[]
        for a in range(ants):
            mask=rng.random(n)<ph
            if mask.sum()==0: mask[rng.integers(0,n)]=True
            masks.append(mask); fits.append(fit_score(mask,Xa,Xv,ya,yv))
        fits=np.array(fits); masks=np.array(masks,dtype=bool); idx=int(fits.argmax())
        if fits[idx]>bf: bf=float(fits[idx]); best=masks[idx].copy()
        ph=.8*ph; ph[masks[idx]]+=.2*fits[idx]; ph[best]+=.2*bf; ph=np.clip(ph,.05,.95); hist.append(bf); phhist.append(ph.copy()); print(f'ACO iteration {it+1:02d}/{iters}, best_fitness={bf:.4f}, selected={best.sum()}, mean_pheromone={ph.mean():.4f}')
    return best,hist,np.array(phhist),ph
def main():
    out=ensure_dir('outputs/E_aco_svm'); X,y,Xtr,Xte,ytr,yte,fn,tn=get_dataset(); mask,hist,phhist,ph=aco(Xtr,ytr); selected_csv(out,'E_aco_svm',fn,mask); conv_plot(hist,out,'E_aco_svm')
    plt.figure(figsize=(8,5)); plt.plot(phhist.mean(1),marker='o',label='Mean pheromone'); plt.plot(phhist.max(1),marker='^',label='Max pheromone'); plt.plot(phhist.min(1),marker='v',label='Min pheromone'); plt.xlabel('Iteration'); plt.ylabel('Pheromone'); plt.title('ACO Pheromone Evolution'); plt.legend(); plt.grid(alpha=.3); plt.tight_layout(); plt.savefig(out/'E_aco_svm_pheromone_curve.png',dpi=300); plt.close(); pd.DataFrame({'feature_index':np.arange(len(fn)),'feature_name':fn,'final_pheromone':ph,'selected':mask}).to_csv(out/'E_aco_svm_pheromone_values.csv',index=False,encoding='utf-8-sig')
    model=Pipeline([('scaler',StandardScaler()),('svm',SVC(kernel='rbf',C=1,gamma='scale',probability=True,random_state=RANDOM_STATE))]); evaluate(model,Xtr[:,mask],Xte[:,mask],ytr,yte,out,'E_aco_svm'); detection_plot(model,Xtr,Xte,yte,fn,out,'E_aco_svm',mask=mask); print('Selected features:',fn[mask])
if __name__=='__main__': main()
