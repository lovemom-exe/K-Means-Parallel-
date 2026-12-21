"""Generate the Phase K teaching figure only from complete uninstrumented trials."""
from pathlib import Path
import statistics as st
from phase_k import B, load, sha, require


def series(d):
    doc=load(d/'done.json');result=[]
    for j in range(1,doc['n']+1):
        mark=load(d/f'ok-{j}.json');f=d/mark['file'];r=load(f)
        require(sha(f)==mark['sha'] and not r['warmup'] and r['rc']==0 and r['result']==load(f.with_suffix('.stdout')),'record')
        result.append(r['result']['timing_ms']['compute'])
    require(len(result)>=5 and st.median(result)==doc['compute']['median'],'median')
    return result


def draw():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import numpy as np
    navy='#142e46';teal='#067a71';muted='#536b80';gold='#b84c19';line='#c7d5e0'
    plt.rcParams.update({'font.family':'DejaVu Sans','text.color':navy,'axes.labelcolor':muted,
                         'xtick.color':muted,'ytick.color':navy,'font.size':11})
    fig=plt.figure(figsize=(13.6,7.3),facecolor='#fbfcfd');ax=fig.add_axes([.155,.21,.315,.55]);bx=fig.add_axes([.658,.21,.3,.55]);
    fig.text(.036,.94,'NHÓM 89     /     K-MEANS     •     PHASE K                                      ROCKY   /   SIFT100K   /   K = 8   /   D = 128',size=10,weight='bold',color=teal)
    fig.text(.035,.866,'P12 Hybrid: kết quả thay đổi khi đổi cách chạy',size=23,weight='bold')
    fig.text(.035,.802,'Mặt nạ CPU · 2 lần cập nhật',size=14,weight='bold');fig.text(.538,.802,'Bỏ một kỹ thuật · 4 lần cập nhật',size=14,weight='bold')
    choices=[('8 · 8 lõi',0),('8 · CPU 8–15',2),('8 · 4 lõi + SMT',3),('16 · close',1),('16 · spread',4),('8 · không pin',6),('16 · không pin',5)]
    factors=[('Gốc · tile 128',0),('Bỏ pragma SIMD',1),('Tách gán và cộng',2),('Cấp lại buffer',3),('Bỏ ép căn 64 B',4),('Merge tuần tự',5),('Tile một điểm',6),('Đọc generic',7)]
    for plot,group,labels in ((ax,'affinity',choices),(bx,'ablate',factors)):
        plot.set_facecolor('#fbfcfd');plot.spines[:].set_visible(False);plot.grid(axis='x',color='#e1e8ee');plot.set_axisbelow(True)
        plot.tick_params(axis='both',length=0,pad=7);plot.set_yticks(range(len(labels)),[k for k,_ in labels],fontsize=10)
        vals=[series(B/group/f'{i:03d}') for _,i in labels];lo=min(map(min,vals));hi=max(map(max,vals));span=hi-lo
        for y,v in enumerate(vals):
            med=st.median(v);col=teal if y==0 or (plot==ax and y==3) else gold if plot==bx and y==1 else navy
            plot.hlines(y,min(v),max(v),color=line,lw=2)
            plot.scatter(v,[y]*len(v),s=19,c=col,alpha=.44,zorder=2);plot.scatter([med],[y],s=74,c=col,marker='D',edgecolors='white',zorder=3)
            plot.text(hi+.05*span,y,f'{med:.2f}'.replace('.',','),va='center',weight='bold',size=10,color=col)
        plot.set_xlim(lo-.055*span,hi+.3*span);plot.set_ylim(len(labels)-.4,-.6);plot.set_xlabel('Thời gian compute (ms)',labelpad=9)
    fig.text(.035,.085,'Mỗi chấm là một lượt đo; hình thoi và số bên phải là trung vị. Bỏ warmup. Trái: 10 lượt/cấu hình. Phải: 5 lượt/cấu hình, P = 8.',size=10,color=muted)
    fig.text(.035,.046,'Hai biểu đồ có số vòng và thang đo khác nhau. Đây không phải thời gian hội tụ hoặc so sánh với bản tuần tự.',size=10,color=muted)
    fig.savefig(B/'reports/phase-k.png',dpi=150);plt.close(fig)


if __name__=='__main__':draw()
