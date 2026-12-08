"""Review queue from the actual published source records. No automated originality certification."""
import argparse,json,re,unicodedata
from collections import defaultdict,Counter
from pathlib import Path
from blog_articles import load
def norm(t):
    return re.sub(r'\s+',' ',unicodedata.normalize('NFKC',t).casefold()).strip()
def grams(t):
    t=re.sub(r'[\W_]+','',norm(t))
    return {t[i:i+5] for i in range(len(t)-4)}
def report(posts):
    rows=[]; paragraphs=defaultdict(list)
    for p in posts:
        for lang in p['locales']:
            d=p[lang];slug=p['slug']
            fields=[('problem',d['problem']),('alternative',d['alternative']),('limits',d['limits'])]+[(f'step_{i+1}',v[1]) for i,v in enumerate(d['steps'])]
            flags=[]
            sources=[r for r in p.get('sources',[]) if r.get('locale',lang)==lang]
            if not sources:flags.append('no_primary_source_link')
            if norm(d['description'])==norm(d['problem']):flags.append('description_repeated_as_problem')
            if not p.get('verification'):flags.append('no_reproducible_fixture_documented')
            row={'slug':slug,'locale':lang,'flags':flags,'source_urls':[r['url'] for r in sources],'similar_paragraphs':[],'accuracy_review':'not certified','originality_review':'not certified'}
            rows.append(row)
            for k,v in fields:
                if len(norm(v))>=60:paragraphs[lang].append((row,k,grams(v),norm(v)))
    for lang,parts in paragraphs.items():
        index=defaultdict(list)
        for i,(row,key,g,t) in enumerate(parts):
            counts=Counter(j for x in g for j in index[x])
            for j,overlap in counts.items():
                other,k,h,z=parts[j]
                if row['slug']==other['slug']:continue
                score=overlap/(len(g)+len(h)-overlap) if g or h else 0
                if score>=.72:
                    row['similar_paragraphs'].append({'other':other['slug'],'field':key,'other_field':k,'jaccard':round(score,3)})
                    other['similar_paragraphs'].append({'other':row['slug'],'field':k,'other_field':key,'jaccard':round(score,3)})
            for x in g:index[x].append(i)
    for r in rows:
        if r['similar_paragraphs']:r['flags'].append('cross_article_similarity_review')
    return {'method':'NFKC normalization and character 5-gram Jaccard >= 0.72; signals for review only, does not compare external websites or certify truth','total':len(rows),'flags':dict(Counter(f for r in rows for f in r['flags'])),'rows':rows}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--report',required=True);a=p.parse_args()
    r=report(load());out=Path(a.report);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
    print('ABREDA_EDITORIAL_SUMMARY',json.dumps({k:v for k,v in r.items() if k!='rows'},ensure_ascii=False))
