from docx import Document
import os, json
files = {
 'plan': r'C:\Users\liuhaozhe\Desktop\web项目开发计划书.docx',
 'srs': r'C:\Users\liuhaozhe\Desktop\需求规格说明书(1).docx',
 'design': r'C:\Users\liuhaozhe\Desktop\设计规格说明书_云原生医院门诊预约挂号系统（四天口径）.docx',
}
outdir = r'C:\Users\liuhaozhe\Doubao\chats\2026-12-28\new-chat\hospital-appointment-cloud\docs\_extracted'
os.makedirs(outdir, exist_ok=True)
for key,path in files.items():
    d=Document(path)
    lines=[]
    # iterate body elements in order is complex; paragraphs + tables separately sufficient
    for i,p in enumerate(d.paragraphs):
        t=p.text.strip()
        if t:
            lines.append(t)
    lines.append('\n\n========== TABLES ==========')
    for ti,tb in enumerate(d.tables):
        lines.append(f'\n--- T{ti} {len(tb.rows)}x{len(tb.columns)} ---')
        for row in tb.rows:
            lines.append(' | '.join(c.text.strip().replace('\n',' / ') for c in row.cells))
    out=os.path.join(outdir,key+'.txt')
    open(out,'w',encoding='utf-8').write('\n'.join(lines))
    print(key, len(d.paragraphs), len(d.tables), out)
