"""Scalar-loop replication and independent simulation check of the closure audit."""
import json
import numpy as np


def main():
    z=np.load('sources/pc8619/d.npz')
    table=z['budget']; dk=float(z['dk']); target=int(z['shells'][10])
    e=[float(sum(row)/len(row)) for row in table[:,0,:].T]
    lin=[float(sum(row)/len(row)) for row in table[:,2,:].T]
    cub=[float(sum(row)/len(row)) for row in table[:,3,:].T]
    flux=float(sum(table[:,1,target])/len(table))
    total=sum(e)*dk
    actual=(cub[target]-cub[target-1])/dk
    predicted=-4*total*e[target]  # beta=1/2, E_total=sum E(k) dk
    qna_work=sum(-4*total*e[j]*dk for j in range(target+1))
    predicted_flux=-(lin[target]+qna_work)/3.5
    measured_budget=-(lin[target]+cub[target])/3.5
    first,last=int(z['shells'][1]),int(z['shells'][-2])
    flux_change=float((table[:,1,last]-table[:,1,first]).mean())
    qna_change=-(lin[last]-lin[first]+sum(-4*total*e[j]*dk for j in range(first+1,last+1)))/3.5
    # Separate data, different solver, physical shells of width one.
    other=np.load('results/strong384-fixed.npz')
    E=other['energy'].mean(axis=0); C=other['cubic'].mean(axis=0)
    A=other['adv'].mean(axis=0); L=other['linear'].mean(axis=0)
    shell=3; qna_other=-4*sum(E)*E[shell]
    lo,hi=2,7
    actual_increment=sum(A[lo+1:hi+1])/3.5
    budget_increment=-sum((L+C)[lo+1:hi+1])/3.5
    qna_increment=-sum((L-4*sum(E)*E)[lo+1:hi+1])/3.5
    report={'archived_d_target_shell':target,'energy':total,'shell_ratio':actual/predicted,
            'actual_flux':flux,'measured_budget_flux':measured_budget,
            'qna_budget_flux':predicted_flux,'direct_flux_change':flux_change,
            'boundary_matched_qna_flux_change':qna_change,
            'qna_over_direct_flux_change':qna_change/flux_change,
            'independent_N384_shell3':{'cubic_over_qna':float(C[shell]/qna_other),
             'positive_low_flux_without_lambda':float(sum(A[:shell+1])/3.5),
             'measured_budget_flux':float(-sum(L[:shell+1]+C[:shell+1])/3.5),
             'qna_budget_flux':float(-sum(L[:shell+1]-4*sum(E)*E[:shell+1])/3.5)},
            'independent_N384_increment_shells_3_to_7':{
             'direct':float(actual_increment),'measured_budget':float(budget_increment),
             'qna_budget':float(qna_increment),'qna_over_direct':float(qna_increment/actual_increment)}}
    print(json.dumps(report,indent=2))
    assert abs(actual/predicted-0.7175407046317108)<1e-11
    assert abs(flux-0.14542474415783452)<1e-11
    assert abs(predicted_flux-9.173753112248644)<1e-10
    assert abs(qna_change/flux_change-26.53583375991496)<1e-9
    assert .65 < C[shell]/qna_other < .70
    assert 30 < qna_increment/actual_increment < 50
    print('PASS scalar-loop archived-data check and separate DNS closure comparison')

if __name__=='__main__': main()
