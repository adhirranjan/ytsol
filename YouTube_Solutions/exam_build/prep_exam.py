"""Set up an exam work folder: page PNGs, text.txt, past_exams.txt, lecture_pdfs.txt.

  python prep_exam.py <work dir>   (from the BooksScanned root; edit the PDF name below per exam)
"""
import fitz,re,sys,glob,os,json,html
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
S=sys.argv[1]
d=fitz.open('ExamPapers/RT6-20261214-AnswerKey-Question-Paper.pdf')
txt=''
for i,p in enumerate(d,1):
    p.get_pixmap(dpi=150).save(f'{S}/pages/p{i:02d}.png')
    t=p.get_text(); txt+=f'--- page {i}\n{t}'
    print(i,re.findall(r'Q (\d+):',t), p.rect.width,p.rect.height)
open(S+'/text.txt','w',encoding='utf-8').write(txt)
clean=lambda x: re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',x))).strip()
out=[]
for f in sorted(glob.glob('YouTube_Solutions/ExamPapers_YouTube_Solutions/*.html')):
    ex=os.path.basename(f).split('-')[0]; s=open(f,encoding='utf-8').read()
    s=re.sub(r'<!--r-->.*?<!--/r-->\n?','',s,flags=re.S); n=0
    for tr in re.findall(r'<tr(?![^>]*solnrow)[^>]*>(.*?)</tr>',s,flags=re.S):
        tds=re.findall(r'<td[^>]*>(.*?)</td>',tr,flags=re.S)
        if len(tds)<6: continue
        a=re.search(r'<a\b[^>]*?href="(https://(?:www\.)?youtu[^"]+watch[^"]+|https://youtu\.be[^"]+)"[^>]*>(.*?)</a>',tr,flags=re.S)
        m='exact' if 'badge exact' in tr else 'similar'
        num=re.search(r'\d+',clean(tds[0])); out.append(f"{ex} · Q{num and num[0]} | {clean(tds[1])[:700]} || ANS: {clean(tds[-2])} || VID: {a and a[1]} [{m}] {clean(a[2]) if a else ''} || BOOKREF: {clean(tds[-1])}"); n+=1
    print(ex,n)
open(S+'/past_exams.txt','w',encoding='utf-8').write('\n'.join(out))
pd=[p.replace('\\','/') for v in ('PhyV*','ChemV*','MathV*') for p in glob.glob(v+'/**/*.pdf',recursive=True)]
open(S+'/lecture_pdfs.txt','w',encoding='utf-8').write('\n'.join(sorted(pd))); print('pdfs',len(pd))
