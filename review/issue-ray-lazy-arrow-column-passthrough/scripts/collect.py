from pathlib import Path
import json,statistics,sys,re
base='84cebb667bbdf770efe56dece268ee2f2c2b1c14'
candidates={'dedup':'093cdde6866f5b48bc86e640cb1079d1f77aaf85','arrow':'594175b18999005a05c0495744d09126cbefa3ce'}
scenarios={'dedup':['kill','healthy','wall','redis'],'arrow':['emb-mapper','emb-filter','blob-mapper','blob-filter','lance']}
def collect(suite, input_dir):
    names=scenarios[suite]
    rows={name:{} for name in names}
    order=(input_dir/'order.log').read_text().splitlines()
    paths=[(f'r{n}-{tree}-{name}',tree,name) for n in (1,2,3) for tree in ('base',suite) for name in names]
    times=[s.split() for s in order if '/results/' in s]
    assert len(times)==len(paths)==len(list(input_dir.glob('*.jsonl')))
    for (stem,tree,name),ts in zip(paths,times):
        assert ts[1].endswith('/'+suite+'/'+stem) and ts[2]==(base if tree=='base' else candidates[suite])
        line=(input_dir/(stem+'.jsonl')).read_text()
        assert line in (input_dir/(stem+'.log')).read_text()
        v=json.loads(line)
        assert v.pop('tree')=='dj-'+tree
        if name in ('kill','healthy','redis'):
            assert v['mode']==('healthy' if name=='healthy' else 'kill')
            assert v['killed']==(name!='healthy')
            assert v['distinct_expected']==v['distinct_kept']+v['docs_lost']==10000
            assert v['rows_kept']==v['dups_kept']+v['distinct_kept']
        elif name=='wall':
            assert len(v['all'])==5 and statistics.median(v['all'])==v['median_s']
        elif name!='lance':
            assert v['shape']+'-'+v['op']==name
        rows[name].setdefault(tree,[]).append(v)
    for name in names:
        for metric in rows[name]['base'][0]:
            if metric in ('all','mode','shape','op'): continue
            row=[]
            for tree in ('base',suite):
                vals=[r[metric] for r in rows[name][tree]]
                assert len(vals)==3
                if all(type(v) in (int,float) for v in vals):
                    row.append((statistics.median(vals),f'{min(vals)}–{max(vals)}'))
                else:
                    row.append((', '.join(f'{v} × {vals.count(v)}' for v in dict.fromkeys(vals)),'—'))
            yield name,metric,row
if __name__=='__main__':
    for s in sys.argv[1:] or candidates:
        for n,f,row in collect(s,Path('results')/s):
            print(n,f,*row)
