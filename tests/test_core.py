"""Fast regression checks (~30 s): python -m pytest -q   (run from the repo root)"""
import sys,json,numpy as np; sys.path.insert(0,'sim')
from emfem import *; import v1_analytic as v1, mech
from design import DES,NT
def test_field_vs_exact():
    m=Motor(slotless=True,mag='radial',mur=1.0,alpha=.8,stator=v1.IDEAL,rotor=v1.IDEAL,p=2,Q=6,g=.3e-3,hs1=.3e-3,nt=480); m.Rsi_y=m.Rso-m.hy_s; m.solve(0)
    e=np.where(m.lay==np.unique(m.lay[m.er==3])[1])[0]; r=np.hypot(m.xc,m.yc)[e].mean(); th=np.arctan2(m.yc,m.xc)[e]
    B=m.Bx[e]*np.cos(th)+m.By[e]*np.sin(th); F=2*abs((B*np.exp(-2j*th)*m.A[e]).sum()/m.A[e].sum()); assert abs(F/abs(v1.analytic(m,r)[1])-1)<.01
def test_winding_factor_12s10p(): assert abs(Motor(**DES,nt=240).kw-.9659)<1e-3
def test_torque_two_ways():
    m=Motor(**DES,nt=240); m.offset(); NI=m.NI_for_J(14e6); T=m.T_at(NI,range(0,8,2)).mean(); assert abs(T/(1.5*m.p*m.psi*NI)-1)<.03
def test_getdp_agreement(): assert abs(json.load(open('results/v2_getdp.json'))['torque_err_pct'])<1
def test_static_vs_virtual_work():
    q=np.array(mech.POSES['pinch']); J,phi=mech.jac(*q); h=1e-6
    def tip(q): a=np.cumsum([q[0],q[1],.5*q[1]]); return np.array([(mech.Lp*np.cos(a)).sum(),(mech.Lp*np.sin(a)).sum()])
    N=np.array([(tip(q+h*e)-tip(q-h*e))/2/h for e in np.eye(2)]).T; assert np.allclose(J,N,atol=1e-7)
def test_sim_force_balance():
    for f in('force_30_motor','force_60_motor','force_60_latch','force_75_latch'):
        r=json.load(open(f'results/dyn_{f}.json')); assert abs(r['mean_N']/r['static_check_N']-1)<.03; assert abs(r['mean_N']/r['target_N']-1)<.05
def test_cad_clean():
    c=json.load(open('results/cad.json')); assert c['interferences_mm3']==[] and c['screw_retracted_end_mm']<c['cavity_end_mm']
def test_round2_latch_and_cable():
    for c in('nominal','worst','cable','cable_worst'):
        r=json.load(open(f'results/r2_c_{c}.json')); assert abs(r['loss_pct'])<5 and r['after_1s_N']>=57
    assert json.load(open('results/r2_c_worst_v1.json'))['loss_pct']>5      # the old latch must still fail
def test_round2_3d_flux():
    a,b=(json.load(open(f'results/r2_c1_{k}_240.json'))['psi_phi'] for k in('3dfinez','2d')); assert .873<a/b<=1
def test_g16():
    g=json.load(open('results/g_final.json')); c=json.load(open('results/cad_g16.json')); L=lambda f:json.load(open(f'results/g16_{f}.json'))
    assert c['interferences_mm3']==[] and c['length_mm']<=41.5 and c['screw_retracted_end_mm']<c['cavity_end_mm']
    assert g['P60_loss_W']<=6.5 and g['P60']>=.95 and g['peak_N']['p10']>57 and g['screw']['p0_GPa_screw']<=4.2 and g['gear']['contact_MPa']<1200
    assert abs(L('v2_getdp')['torque_err_pct'])<2 and L('dyn_speed')['close_95pct_s']<=.22
    for f,t in(('dyn_force_60_latch',60),('dyn_force_75_latch',75)): assert abs(L(f)['mean_N']/t-1)<.05
    for k in('worst','cable','cable_worst'): assert abs(L('r2_c_'+k)['loss_pct'])<5 and L('r2_c_'+k)['after_1s_N']>=57
def test_screw_plan():
    import sys,csv; sys.path.insert(0,'test_plan'); import screw_test as S
    p=json.load(open('test_plan/plan.json')); assert p['go_below_mu']<p['stop_above_mu'] and all(e['err95']<.003 for e in p['rig_error'].values())
    r=S.fit(list(csv.DictReader(open('test_plan/example.csv'))))['EXAMPLE_made_up']; assert abs(r['run']['mu']-.024)<.002 and abs(r['run']['lead_mm']/.702-1)<.03 and abs(r['breakaway']['mu']-.0336)<.003
def test_screw_geometry():
    import screw_geo as S
    d=json.load(open('results/screw_final.json')); g=d['geometry']; assert g['starts']%g['n']==0 and abs(g['lead']/.702-1)<.005
    assert min(S.screw_gap(g,i) for i in range(3))>0 and S.nut_gap(g)>0 and d['stress_80N']['screw']['p0_GPa']<4.2
    bad=S.geo(7,.75,.13,3.,starts=1); assert min(S.screw_gap(bad,i) for i in range(7))<-.05      # the old layout must fail
def test_low_cost():
    L=lambda f:json.load(open(f'results/lc_{f}.json')); c,g,h,m,t=map(L,('close','grip','hold','mc','heat'))
    assert c['close95_s']<=.6 and c['max_rpm']<=20001 and L('speedworst')['close95_s']<=.6
    assert all(abs(g[x]['hand_N']/g[x]['tip_N']-1)<.05 for x in g) and h['30']['P_W']<1 and abs(h['30']['tip_N']/h['30']['before_hold_N']-1)<.02
    assert m['8A driver']['P30']>=.95 and m['6A driver']['P30']<.95        # the small controller misses the force limit: keep saying so
    assert t['nominal']['T50']<100
def test_first_test_analysis():
    import sys; sys.path[:0]=['test_plan','sim']; import lc_test as T
    r=T.fit(json.load(open('test_plan/lc_example.json'))); assert abs(r['torque_factor']-.8)<.02 and abs(r['screw_friction']-.15)<.01 and abs(r['kv_check']-3000)<20 and abs(r['winding_rise_C']-32.6)<2
    for mu in(.1,.2): assert abs(T.mu_from(T.lift_T(mu,50.),50.)-mu)<.003
def test_budget():
    b=json.load(open('results/lc_budget_R14.json')); assert b['strong_gearbox']['P30']>=.95 and b['close_s']<.64 and b['gearbox_59mNm']['p50']<11
def test_cheapest():
    L=lambda n:json.load(open(f'results/lc_cheap_{n}.json')); assert .84<L('15_2_22_5')['P30']<.95 and L('15_2_22_5')['close_s']<.7 and L('15_2_22_2.5')['p50']<20
def test_5k_version():
    L=lambda f:json.load(open(f'results/lc5k_{f}.json')); c,g,h,m,t=map(L,('close','grip','hold','mc','heat')); k=json.load(open('results/lc_cad.json'))
    assert .6<c['close95_s']<.7 and c['max_rpm']<=20001 and L('speedworst')['close95_s']<.7
    assert all(abs(g[x]['hand_N']/g[x]['tip_N']-1)<.05 for x in g) and h['30']['P_W']<1 and abs(h['30']['tip_N']/h['30']['before_hold_N']-1)<.02
    assert m['5A driver']['P30']<.95<=m['6A driver']['P30'] and m['5A driver']['gearbox59_p50']<12 and t['nominal']['T50']<100
    assert k['overlaps']==[] and k['length']<100 and k['palm']['thickness']<=35 and k['palm']['width']<=90 and k['palm']['min_gap_mm']>0
