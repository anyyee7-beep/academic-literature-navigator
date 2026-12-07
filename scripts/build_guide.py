#!/usr/bin/env python3
"""Build a self-contained literature PDF. All inputs are local and explicitly declared."""
import argparse, json, re, sys, hashlib
from pathlib import Path
from urllib.parse import urlsplit
import fitz

W,H=595.28,841.89
NAVY=(.075,.18,.235); TEAL=(.035,.43,.43); INK=(.12,.19,.24); MUTED=(.32,.39,.42); LIGHT=(.94,.96,.96); WHITE=(1,1,1)
FONT=fitz.Font('cjk'); FONTNAME='GuideCJK'
LEVELS={'core':'优先精读','reference':'重点参考','supplement':'补充阅读'}
STATUS={'fulltext':'已收录全文','online':'仅在线入口','unavailable':'暂未取得全文'}

def require(ok,msg):
    if not ok: raise ValueError(msg)

def lines(s,size,width):
    out=[]
    for para in str(s).split('\n'):
        buf=''; length=0
        for c in para:
            n=FONT.text_length(c,fontsize=size)
            if buf and length+n>width:
                out.append(buf.rstrip()); buf=''; length=0
            if not buf and c==' ': continue
            buf+=c; length+=n
        out.append(buf.rstrip())
    return out

def txt(p,x,y,s,size=12,color=INK,width=500,maxlines=None):
    ls=lines(s,size,width)
    require(maxlines is None or len(ls)<=maxlines,f'第{p.number+1}页文字超出区域：{str(s)[:70]}，请精简或调整模板')
    p.insert_font(fontname=FONTNAME,fontbuffer=FONT.buffer)
    for i,line in enumerate(ls):
        p.insert_text((x,y+i*size*1.42),line,fontname=FONTNAME,fontsize=size,color=color)
    return y+len(ls)*size*1.42

def rect(p,r,fill,stroke=None): p.draw_rect(fitz.Rect(r),color=stroke,fill=fill,width=.6)
def header(p,tag,title):
    rect(p,(0,0,W,108),NAVY); txt(p,42,30,tag,10,(.65,.82,.82),510,1); txt(p,42,66,title,24,WHITE,510,2)
    p.draw_line((42,797),(553,797),color=(.8,.84,.85)); txt(p,42,818,'LITERATURE READING GUIDE',9,MUTED,300,1);txt(p,510,818,f'{p.number+1:02}',10,MUTED,45,1)

def load(path):
    m=json.loads(path.read_text(encoding='utf-8-sig')); require(isinstance(m,dict),'清单必须是 JSON 对象'); require(isinstance(m.get('title'),str) and m['title'].strip(),'缺少 title'); ps=m.get('papers'); require(isinstance(ps,list) and ps,'papers 必须为非空数组'); ids=set()
    for p in ps:
        require(isinstance(p,dict),'每篇文献必须为对象')
        for k in ('id','title','authors','journal','year','language','priority','status','evidence','reading_focus','research_use'):
            require(isinstance(p.get(k),str) and p[k].strip(),f'{p.get("id","?")} 缺少非空字符串 {k}')
        i=p['id']; require(re.fullmatch(r'[A-Za-z0-9_-]{1,24}',i) and i not in ids,f'重复或无效 ID: {i}'); ids.add(i)
        require(p['language'] in ('zh','en'),f'{i}: language 需为 zh/en'); require(p['priority'] in LEVELS,f'{i}: priority 无效'); require(p['status'] in STATUS,f'{i}: status 无效')
        require(p['evidence'] in ('fulltext','abstract','metadata'),f'{i}: evidence 无效'); require(p['evidence']!='fulltext' or p['status']=='fulltext',f'{i}: 无全文不得宣称已精读全文')
        for k in ('source_url','doi','citation','method','findings','limitations','pdf_path','verification_note'):
            require(k not in p or isinstance(p[k],str),f'{i}: {k} 必须为字符串')
        u=p.get('source_url',''); require(not u or (urlsplit(u).scheme in ('http','https') and bool(urlsplit(u).netloc)),f'{i}: source_url 必须为 HTTP(S) URL')
        if p['status']=='fulltext':
            require(bool(p.get('pdf_path')),f'{i}: fulltext 缺 pdf_path'); f=(path.parent/p['pdf_path']).resolve(); require(f.is_file(),f'{i}: PDF 不存在：{f}'); p['_file']=f
            with fitz.open(f) as src: require(src.is_pdf and not src.needs_pass and src.page_count>0,f'{i}: PDF 无效、加密或空文件'); p['_pages']=src.page_count
        else:
            require(not p.get('pdf_path'),f'{i}: 非全文状态不得填写 pdf_path'); require(p['status']!='online' or bool(u),f'{i}: online 缺少来源链接'); p['_pages']=0
    return m

def queue(expected,p,r,kind,target):
    expected.append({'page':p.number+1,'rect':list(r),'kind':kind,'target':target})

def button(p,x,y,w,label,expected,kind,target):
    r=(x,y,x+w,y+32); rect(p,r,TEAL if kind=='goto' else LIGHT); txt(p,x+10,y+21,label,11,WHITE if kind=='goto' else TEAL,w-20,1); queue(expected,p,r,kind,target)

def build(manifest,output):
    m=load(manifest); ps=m['papers']; out=fitz.open(); exp=[]; toc=[]; directory={}; cards={}; full={};
    p=out.new_page(width=W,height=H); rect(p,(0,0,W,510),NAVY); txt(p,45,59,'RESEARCH LITERATURE / READING GUIDE',12,(.65,.82,.82),505,1); txt(p,45,145,m['title'],30,WHITE,505,7); txt(p,45,403,'期刊论文阅读导览',20,WHITE,505,1);txt(p,45,466,f'{len(ps)} 篇文献',31,WHITE,505,1)
    nums=[('中文',sum(x['language']=='zh' for x in ps)),('英文',sum(x['language']=='en' for x in ps)),('收录全文',sum(x['status']=='fulltext' for x in ps))]
    for j,(label,num) in enumerate(nums):
        x=45+170*j;txt(p,x,583,str(num),32,TEAL,150,1);txt(p,x,612,label,13,MUTED,150,1)
    txt(p,45,677,'点击目录题名进入阅读卡片；点击全文按钮跳转至同一 PDF 中的论文原文。',13,INK,505,3);txt(p,45,738,'外部链接需要联网；全文可离线阅读。文献核验和获取状态见各卡片。',11,MUTED,505,3)
    toc.append([1,'封面',1])
    # Allocate directory pages (8 entries per page) before assigning card numbers.
    groups=[]
    for lang,label in [('zh','中文文献导航'),('en','英文文献导航')]:
        group=[x for x in ps if x['language']==lang]
        for j in range(0,len(group),8): groups.append((label,group[j:j+8]))
    first_card=2+len(groups)
    for idx,q in enumerate(ps): cards[q['id']]=first_card+idx
    for label,items in groups:
        p=out.new_page(width=W,height=H); header(p,'CONTENTS / INDEX',label); toc.append([1,label,p.number+1]);txt(p,42,135,'点击任意题名，进入对应阅读卡片。',11,MUTED,510,1)
        for j,q in enumerate(items):
            directory[q['id']]=p.number+1; y=155+j*77; r=(42,y,553,y+69);rect(p,r,LIGHT if j%2==0 else WHITE); txt(p,51,y+17,q['id'],10,TEAL,60,1);txt(p,112,y+18,q['title'],12,INK,393,3);txt(p,520,y+18,str(cards[q['id']]),10,TEAL,31,1);queue(exp,p,r,'goto',cards[q['id']])
    first_full=first_card+len(ps); cur=first_full
    for q in ps:
        if q['_pages']: full[q['id']]=cur; cur+=q['_pages']
    toc.append([1,'逐篇阅读卡片',first_card])
    for q in ps:
        p=out.new_page(width=W,height=H); header(p,'READING CARD / '+q['id'],LEVELS[q['priority']]); toc.append([2,q['id']+' '+q['title'],p.number+1]);
        y=txt(p,42,143,q['title'],20,INK,510,4)+5
        y=txt(p,42,y,f"{q['authors']} · {q['journal']} · {q['year']}" + (' · '+q['citation'] if q.get('citation') else ''),11,MUTED,510,4)+7
        y=txt(p,42,y,STATUS[q['status']]+'  |  证据：'+{'fulltext':'全文','abstract':'摘要','metadata':'书目信息'}[q['evidence']],11,TEAL,510,1)+6
        for label,key in [('精读抓手','reading_focus'),('研究用途','research_use'),('方法及变量','method'),('主要发现','findings'),('局限与核验','limitations'),('核验说明','verification_note'),('DOI','doi')]:
            if q.get(key):
                y=txt(p,42,y,label,11,TEAL,510,1); y=txt(p,42,y,q[key],12,INK,510,7)+6
        require(y<=731,f"{q['id']} 卡片超过一页，请压缩文字（不要截断）")
        if q['id'] in full: button(p,42,750,150,'打开论文 PDF',exp,'goto',full[q['id']])
        elif q.get('source_url'): button(p,42,750,150,'论文页面（在线）',exp,'uri',q['source_url'])
        else: txt(p,42,771,'暂无可用全文入口',11,MUTED,150,1)
        if q.get('source_url'): button(p,204,750,145,'出版来源',exp,'uri',q['source_url'])
        button(p,402,750,151,'返回目录',exp,'goto',directory[q['id']])
    if full: toc.append([1,'论文 PDF 原文',first_full])
    mapping=[]
    for q in ps:
        entry={'id':q['id'],'title':q['title'],'status':q['status'],'card_page':cards[q['id']],'directory_page':directory[q['id']],'source_url':q.get('source_url',''),'evidence':q['evidence']}
        if q['_pages']:
            start=out.page_count+1; require(start==full[q['id']],f'{q["id"]}: 页码计算错误')
            with fitz.open(q['_file']) as src: out.insert_pdf(src,links=True,annots=True)
            entry.update(start_page=start,end_page=out.page_count,source_pdf=str(q['_file']),source_pages=q['_pages']);toc.append([2,q['id']+' '+q['title'],start])
        mapping.append(entry)
    for e in exp:
        p=out[e['page']-1]; link={'kind':fitz.LINK_GOTO if e['kind']=='goto' else fitz.LINK_URI,'from':fitz.Rect(e['rect'])}
        if e['kind']=='goto': link.update(page=e['target']-1,to=fitz.Point(0,0))
        else: link['uri']=e['target']
        p.insert_link(link)
    out.set_toc(toc);out.set_metadata({'title':m['title']+' | 文献阅读导览','creator':'academic-literature-navigator','subject':'Interactive literature guide'}); output.parent.mkdir(parents=True,exist_ok=True)
    require(not output.exists(),'输出文件已存在，请更换文件名或明确删除后重试')
    out.save(output,garbage=4,deflate=True);out.close()
    plan={'pdf':str(output.resolve()),'title':m['title'],'guide_pages':first_full-1,'total_pages':cur-1,'papers':mapping,'expected_links':exp,'expected_bookmarks':toc}
    plan_path=output.with_suffix('.navigation.json'); plan_path.write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf-8')
    return plan_path

def main():
    a=argparse.ArgumentParser();a.add_argument('manifest',type=Path);a.add_argument('output',type=Path);ns=a.parse_args()
    try:
        plan=build(ns.manifest.resolve(),ns.output.resolve()); print(f'已构建: {ns.output}\n导航清单: {plan}')
    except Exception as e: print(f'构建失败: {e}',file=sys.stderr);sys.exit(1)
if __name__=='__main__':main()
