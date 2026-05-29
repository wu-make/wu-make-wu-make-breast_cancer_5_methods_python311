# -*- coding: utf-8 -*-
import numpy as np, pandas as pd
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
from common_utils import *
def decode(pos,n):
    mask=pos[:n]>.5
    if mask.sum()==0: mask[np.argmax(pos[:n])]=True
    return mask,10**pos[n],10**pos[n+1]
def score(pos,Xa,Xv,ya,yv,n):
    mask,C,gamma=decode(pos,n); m=Pipeline([('scaler',StandardScaler()),('svm',SVC(kernel='rbf',C=C,gamma=gamma,probability=False,random_state=RANDOM_STATE))]); m.fit(Xa[:,mask],ya); acc=accuracy_score(yv,m.predict(Xv[:,mask])); return .98*acc+.02*(1-mask.sum()/n)
def opt(Xtr,ytr,particles=10,iters=10):
    rng=np.random.default_rng(RANDOM_STATE); n=Xtr.shape[1]; Xa,Xv,ya,yv=train_test_split(Xtr,ytr,test_size=.25,stratify=ytr,random_state=RANDOM_STATE); dim=n+2
    lo=np.r_[np.zeros(n),[-2,-4]]; hi=np.r_[np.ones(n),[3,1]]; pos=rng.uniform(lo,hi,(particles,dim)); vel=rng.normal(0,.1,(particles,dim)); pbest=pos.copy(); pfit=np.array([score(p,Xa,Xv,ya,yv,n) for p in pos]); gbest=pbest[pfit.argmax()].copy(); gfit=float(pfit.max()); hist=[gfit]
    for i in range(iters):
        vel=.72*vel+1.49*rng.random((particles,dim))*(pbest-pos)+1.49*rng.random((particles,dim))*(gbest-pos); pos=np.clip(pos+vel,lo,hi); fit=np.array([score(p,Xa,Xv,ya,yv,n) for p in pos]); imp=fit>pfit; pfit[imp]=fit[imp]; pbest[imp]=pos[imp]
        if pfit.max()>gfit: gfit=float(pfit.max()); gbest=pbest[pfit.argmax()].copy()
        hist.append(gfit); mask,C,gamma=decode(gbest,n); print(f'PSO iteration {i+1:02d}/{iters}, best_fitness={gfit:.4f}, selected={mask.sum()}, C={C:.4f}, gamma={gamma:.6f}')
    return gbest,hist
def main():
    out=ensure_dir('outputs/D_pso_svm'); X,y,Xtr,Xte,ytr,yte,fn,tn=get_dataset(); best,hist=opt(Xtr,ytr); mask,C,gamma=decode(best,Xtr.shape[1]); selected_csv(out,'D_pso_svm',fn,mask); conv_plot(hist,out,'D_pso_svm'); pd.DataFrame([{'best_C':C,'best_gamma':gamma,'selected_feature_count':int(mask.sum())}]).to_csv(out/'D_pso_svm_best_params.csv',index=False,encoding='utf-8-sig')
    model=Pipeline([('scaler',StandardScaler()),('svm',SVC(kernel='rbf',C=C,gamma=gamma,probability=True,random_state=RANDOM_STATE))]); evaluate(model,Xtr[:,mask],Xte[:,mask],ytr,yte,out,'D_pso_svm'); detection_plot(model,Xtr,Xte,yte,fn,out,'D_pso_svm',mask=mask); print('Selected features:',fn[mask])
if __name__=='__main__': main()
