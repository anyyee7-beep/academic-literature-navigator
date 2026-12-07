from pathlib import Path
import fitz
root=Path(__file__).resolve().parent.parent/'examples'/'papers';root.mkdir(parents=True,exist_ok=True)
for name,n in [('C01',2),('E01',3)]:
    f=root/(name+'.pdf')
    if f.exists(): continue
    doc=fitz.open()
    for i in range(n):
        p=doc.new_page();p.insert_text((55,80),f'SYNTHETIC TEST PAPER {name} - page {i+1}',fontsize=17);p.insert_text((55,130),'Not a real publication. For link and merge testing only.',fontsize=12)
    doc.save(f);doc.close()
print('Demo papers generated.')
