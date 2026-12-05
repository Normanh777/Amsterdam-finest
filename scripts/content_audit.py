#!/usr/bin/env python3
"""Lightweight Markdown content quality diagnostics; not an AI detector."""
import argparse
import json
import re
from collections import Counter
from pathlib import Path

PATTERNS = [
    'in today\'s fast-paced world', 'look no further', 'whether you\'re',
    'nestled in the heart', 'hidden gem', 'something for everyone',
    'in het bruisende hart', 'voor ieder wat wils', 'ontdek de magie',
    'een verborgen parel', 'of je nu', 'een onvergetelijke ervaring',
]
WORD_RE = re.compile(r"[\wÀ-ÿ]+(?:['’-][\wÀ-ÿ]+)*", re.UNICODE)

def check(path, keyword):
    raw=path.read_text(encoding='utf-8')
    body=re.sub(r'^---\n.*?\n---\n', '', raw, flags=re.S)
    body=re.sub(r'```.*?```', '', body, flags=re.S)
    body=re.sub(r'\[[^]]+\]\([^)]*\)', ' ', body)
    words=[w.casefold() for w in WORD_RE.findall(body)]
    wc=len(words)
    findings=[]
    if wc < 200: findings.append('Short page: assess whether content fully answers intent (not a mandatory word count).')
    if not re.search(r'^#\s+\S+',body,re.M): findings.append('Missing Markdown H1.')
    if len(re.findall(r'^#\s+',body,re.M))>1: findings.append('Multiple Markdown H1 headings: check hierarchy.')
    lowered=body.casefold()
    phrases=[p for p in PATTERNS if p in lowered]
    if phrases: findings.append('Generic/possibly formulaic phrases: '+', '.join(phrases))
    top=[{'term':t,'count':n,'percent':round(100*n/wc,2) if wc else 0} for t,n in Counter(w for w in words if len(w)>=5).most_common(10)]
    result={'path':str(path),'word_count':wc,'top_terms':top,'notes':findings}
    if keyword:
        terms=[w.casefold() for w in WORD_RE.findall(keyword)]
        n=sum(words[i:i+len(terms)]==terms for i in range(len(words)-len(terms)+1)) if terms else 0
        result['target_keyword']={'phrase':keyword,'count':n,'density_percent':round(100*n/wc,2) if wc else 0,'note':'Informational diagnostic; Google has no optimal keyword density.'}
    return result

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('paths',nargs='*',default=['content'])
    parser.add_argument('--keyword',default='')
    parser.add_argument('--output',default='content-audit.json')
    args=parser.parse_args()
    paths=[]
    for arg in args.paths:
        p=Path(arg)
        if p.is_file() and p.suffix.lower()=='.md': paths.append(p)
        elif p.is_dir(): paths.extend(p.rglob('*.md'))
    results=[check(p,args.keyword) for p in sorted(set(paths))]
    Path(args.output).write_text(json.dumps({'files_analyzed':len(results),'results':results},indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(f'Analyzed {len(results)} Markdown files. Report: {args.output}')

if __name__=='__main__': main()
