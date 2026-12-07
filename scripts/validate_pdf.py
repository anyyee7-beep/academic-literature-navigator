#!/usr/bin/env python3
"""Validate saved PDF link destinations, bookmarks, and sample original-page pixels."""
import argparse,json,sys
from pathlib import Path
import fitz

def validate(pdf,plan,all_pages=False):
    m=json.loads(plan.read_text(encoding='utf-8')); errors=[]; checks=0; rendered=0
    with fitz.open(pdf) as doc:
        if doc.page_count!=m['total_pages']: errors.append('总页数不一致')
        if doc.get_toc()!=m['expected_bookmarks']: errors.append('书签结构或目标页不一致')
        for e in m['expected_links']:
            checks+=1; p=e['page']-1
            if p>=doc.page_count:errors.append(f'链接起始页不存在: {p+1}');continue
            matches=[l for l in doc[p].get_links() if all(abs(a-b)<1 for a,b in zip(l['from'],e['rect']))]
            good=any((l['kind']==fitz.LINK_GOTO and l.get('page')==e['target']-1) if e['kind']=='goto' else (l['kind']==fitz.LINK_URI and l.get('uri')==e['target']) for l in matches)
            if not good:errors.append(f'第{p+1}页链接目标错误: {e["target"]}')
        for i in range(min(doc.page_count,m['guide_pages'])):
            pix=doc[i].get_pixmap(matrix=fitz.Matrix(.7,.7),alpha=False)
            if not pix.samples: errors.append(f'导航页{i+1}渲染失败')
        for q in m['papers']:
            if q['status']!='fulltext':continue
            try:
                with fitz.open(q['source_pdf']) as src:
                    if src.page_count!=q['source_pages'] or q['end_page']-q['start_page']+1!=src.page_count:errors.append(q['id']+' 原文页数不符');continue
                    inds=range(src.page_count) if all_pages else sorted({0,src.page_count-1})
                    for i in inds:
                        a=src[i].get_pixmap(matrix=fitz.Matrix(1,1),alpha=False);b=doc[q['start_page']-1+i].get_pixmap(matrix=fitz.Matrix(1,1),alpha=False);rendered+=1
                        if (a.width,a.height,a.samples)!=(b.width,b.height,b.samples):errors.append(f'{q["id"]} 原文第{i+1}页渲染存在差异（需人工复核）')
            except Exception as e:errors.append(q['id']+': '+str(e))
    return {'passed':not errors,'total_pages':m['total_pages'],'guide_pages':m['guide_pages'],'papers':len(m['papers']),'fulltext':sum(q['status']=='fulltext' for q in m['papers']),'links_checked':checks,'bookmarks':len(m['expected_bookmarks']),'original_pages_pixel_checked':rendered,'all_original_pages_checked':all_pages,'external_url_note':'仅校验链接写入目标，不证明网页可访问或文献真实性；需独立检索核验。','errors':errors}

def main():
    a=argparse.ArgumentParser();a.add_argument('pdf',type=Path);a.add_argument('plan',type=Path);a.add_argument('--all-pages',action='store_true');a.add_argument('--report',type=Path);ns=a.parse_args();r=validate(ns.pdf,ns.plan,ns.all_pages);data=json.dumps(r,ensure_ascii=False,indent=2);print(data)
    if ns.report:ns.report.write_text(data,encoding='utf-8')
    sys.exit(0 if r['passed'] else 1)
if __name__=='__main__':main()
