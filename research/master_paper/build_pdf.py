"""Generate the manuscript with ReportLab from Pandoc's AST.
No TeX installation or browser required. Equations rendered with MathText.
Run figures.py then build_pdf.py [output.pdf].
"""
from pathlib import Path
import subprocess,sys,json,html,re,hashlib,os
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT,TA_RIGHT,TA_CENTER
from reportlab.platypus import BaseDocTemplate,PageTemplate,Frame,Paragraph,Spacer,PageBreak,KeepTogether,LongTable,TableStyle,Image,Flowable
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.pagesizes import A4
from PIL import Image as PILImage
from matplotlib.mathtext import math_to_image
from matplotlib.font_manager import FontProperties
import matplotlib
matplotlib.use('Agg')
R=Path(__file__).resolve().parent
os.chdir(R)
OUT=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else R/'Armenia_Strategic_Autonomy_Master_Paper.pdf'
OUT.parent.mkdir(exist_ok=True,parents=True)
cache=R/'render_cache';cache.mkdir(exist_ok=True)
ast=json.loads(subprocess.check_output(['pandoc','Armenia_Master_Paper.md','-t','json']))
base=Path('/usr/share/fonts/truetype')
for name,f in [('Serif','LiberationSerif-Regular.ttf'),('SerifB','LiberationSerif-Bold.ttf'),('SerifI','LiberationSerif-Italic.ttf'),('SerifBI','LiberationSerif-BoldItalic.ttf'),('Sans','LiberationSans-Regular.ttf'),('SansB','LiberationSans-Bold.ttf'),('SansI','LiberationSans-Italic.ttf'),('Mono','LiberationMono-Regular.ttf')]:
 pdfmetrics.registerFont(TTFont(name,str(base/'liberation'/f)))
pdfmetrics.registerFontFamily('Serif',normal='Serif',bold='SerifB',italic='SerifI',boldItalic='SerifBI')
pdfmetrics.registerFontFamily('Sans',normal='Sans',bold='SansB',italic='SansI',boldItalic='SansB')
pdfmetrics.registerFont(TTFont('DejaVu',str(base/'dejavu/DejaVuSans.ttf')))
W,H=A4; M=58; FW=W-2*M; FH=H-122
NAVY=colors.HexColor('#163750'); BLUE=colors.HexColor('#235d83'); TXT=colors.HexColor('#24303a'); MUTED=colors.HexColor('#576b79')
S={}
def style(n,**k):
 defaults=dict(fontName='Serif',fontSize=11,leading=15,textColor=TXT,spaceAfter=7,allowWidows=0,allowOrphans=0)
 defaults.update(k);S[n]=ParagraphStyle(n,**defaults)
style('body')
style('head1',fontName='SerifB',fontSize=22,leading=25,textColor=NAVY,spaceBefore=15,spaceAfter=10,keepWithNext=True)
style('head2',fontName='SerifB',fontSize=15,leading=18,textColor=NAVY,spaceBefore=12,spaceAfter=6,keepWithNext=True)
style('head3',fontName='SerifB',fontSize=12,leading=15,textColor=NAVY,spaceBefore=8,spaceAfter=5,keepWithNext=True)
style('caption',fontName='Sans',fontSize=9,leading=12,textColor=MUTED,spaceAfter=8)
style('cell',fontName='Sans',fontSize=9,leading=11.6,spaceAfter=0,allowWidows=1,allowOrphans=1)
style('cellR',fontName='Sans',fontSize=9,leading=11.6,spaceAfter=0,alignment=TA_RIGHT,allowWidows=1,allowOrphans=1)
style('th',fontName='SansB',fontSize=9,leading=11.6,textColor=NAVY,spaceAfter=0)
style('thR',fontName='SansB',fontSize=9,leading=11.6,textColor=NAVY,spaceAfter=0,alignment=TA_RIGHT)
style('small',fontName='Sans',fontSize=9.4,leading=13,textColor=MUTED)
style('cover_title',fontName='SerifB',fontSize=38,leading=40,textColor=NAVY,spaceAfter=20)
style('cover_sub',fontName='Serif',fontSize=19,leading=24,textColor=BLUE,spaceAfter=38)
style('cover_author',fontName='SansB',fontSize=16,leading=20,textColor=BLUE,spaceAfter=8)
style('toc0',fontName='SansB',fontSize=10.4,leading=14,textColor=NAVY,spaceBefore=5)
style('toc1',fontName='Sans',fontSize=9.3,leading=12,textColor=TXT,leftIndent=18)
def esc(t):return html.escape(t,quote=True)
failed=[]
def eq(tex,display=False):
 key=hashlib.sha256((str(display)+tex).encode()).hexdigest()[:18];fn=cache/(key+'.png')
 if not fn.exists():
  try:
   tx=' '.join(tex.split())
   tx=re.sub(r'\\(mathcal|mathbb|mathbf|mathrm|bar|widetilde) ([A-Za-z0-9])',r'\\\1{\2}',tx)
   tx=tx.replace(r'\tfrac12',r'\frac{1}{2}').replace(r'\Big\{',r'\left\{').replace(r'\Big\}',r'\right\}')
   math_to_image('$'+tx+'$',str(fn),prop=FontProperties(size=12 if display else 10.6),dpi=300,format='png',color='#24303a')
  except Exception as e:
   failed.append((tex,str(e)));return None
 with PILImage.open(fn) as im: a,b=im.size
 a=a*72/300;b=b*72/300
 if display and a>FW-10:b*= (FW-10)/a;a=FW-10
 return str(fn),a,b
def inline(xs,table=False):
 out=[]
 for x in xs:
  t=x['t'];c=x.get('c')
  if t=='Str': 
   # explicit unicode math glyph fallback when needed
   sx=esc(c)
   for ch in ['≥','≤','≈','×','→','−','–','—','²','¹','³','⁻','∞']:
    sx=sx.replace(ch,f'<font name="DejaVu">{ch}</font>')
   out.append(sx)
  elif t in ('Space','SoftBreak'):out.append(' ')
  elif t=='LineBreak':out.append('<br/>')
  elif t=='Strong':out.append('<b>'+inline(c,table)+'</b>')
  elif t=='Emph':out.append('<i>'+inline(c,table)+'</i>')
  elif t=='Code':out.append('<font name="Mono" size="8.1" color="#31556e">'+esc(c[1])+'</font>')
  elif t=='Math':
   e=eq(c[1])
   if e and not table:
    f,w,h=e
    if h>12: w*=12/h;h=12
    out.append(f'<img src="{esc(f)}" width="{w:.3f}" height="{h:.3f}" valign="middle"/>')
   else:out.append('<font name="Mono" size="8.8">'+esc(c[1])+'</font>')
  elif t=='Link':
   out.append(f'<link href="{esc(c[2][0])}" color="#235d83">'+inline(c[1])+'</link>')
  elif t=='Quoted':out.append('“'+inline(c[1])+'”')
  elif t=='RawInline':out.append(esc(c[1]) if c[0]!='tex' else esc(c[1].replace('\\','')))
  elif t=='Image':out.append(inline(c[1]))
  else:raise ValueError(t)
 return ''.join(out)
def plain(xs):
 return re.sub('<[^>]+>','',inline(xs))
def npquant(v):
 v=sorted(v);return max(v[0],v[int((len(v)-1)*.8)],v[0]*.85)
def cell_text(c):
 return '<br/>'.join(inline(b['c'],True) for b in c[4] if b['t'] in ('Para','Plain'))
class Doc(BaseDocTemplate):
 def __init__(self,path):
  super().__init__(str(path),pagesize=A4,leftMargin=M,rightMargin=M,topMargin=60,bottomMargin=62,title='Dependent Growth and Strategic Autonomy',author='Harutyun Hakobyan',subject='Integrated master working paper, 27 December 2026')
  self.addPageTemplates(PageTemplate(id='main',frames=[Frame(M,62,FW,FH,leftPadding=0,rightPadding=0,topPadding=0,bottomPadding=0)],onPage=self.decorate))
 def decorate(self,c,d):
  c.saveState()
  if d.page==1:
   c.setFillColor(BLUE);c.rect(M-15,145,5,H-290,fill=1,stroke=0)
  else:
   c.setStrokeColor(colors.HexColor('#cbd7df'));c.line(M,H-39,W-M,H-39);c.line(M,42,W-M,42)
   c.setFont('Sans',8);c.setFillColor(MUTED);c.drawString(M,H-31,'DEPENDENT GROWTH AND STRATEGIC AUTONOMY');c.drawRightString(W-M,H-31,'WORKING PAPER')
   c.drawString(M,30,'27 DECEMBER 2026');c.drawRightString(W-M,30,str(d.page))
  c.restoreState()
 def afterFlowable(self,f):
  if isinstance(f,Paragraph) and hasattr(f,'toc_level'):
   text=f.toc_text;key=f.toc_key
   self.canv.bookmarkPage(key)
   self.canv.addOutlineEntry(text,key,level=f.toc_level,closed=False)
   self.notify('TOCEntry',(f.toc_level,text,self.page,key))
doc=Doc(OUT)
story=[Spacer(1,115),Paragraph('Dependent Growth and<br/>Strategic Autonomy',S['cover_title']),Paragraph('Trade networks, commercial sophistication, productive capabilities, institutional shocks and the cost of adjustment: evidence from Armenia',S['cover_sub']),Paragraph('Harutyun Hakobyan',S['cover_author']),Paragraph('27 December 2026  |  Master working paper · v1.0',S['small']),Spacer(1,35),Paragraph('Research programme on Armenia’s political economy<br/>Preliminary research · Not peer reviewed',S['small']),PageBreak(),Paragraph('Contents',S['head1'])]
toc=TableOfContents();toc.levelStyles=[S['toc0'],S['toc1']];toc.dotsMinLevel=0;story +=[toc,PageBreak()]
sec=0;sub=0;fig=0;tab=0;head=0;last_break=True;parent_numbered=False
for b in ast['blocks']:
 t=b['t'];c=b.get('c')
 if t=='RawBlock':
  if 'newpage' in c[1] and not last_break:story.append(PageBreak());last_break=True
  continue
 if t=='Header':
  level,attr,vals=c;isnum='unnumbered' not in attr[1]
  title=inline(vals)
  if level==1:
   sub=0;parent_numbered=isnum
   if isnum: sec+=1;title=f'{sec}. '+title
  elif level==2 and isnum and parent_numbered and sec:sub+=1;title=f'{sec}.{sub} '+title
  p=Paragraph(title,S['head'+str(min(level,3))]);head+=1;p.toc_level=min(1,level-1);p.toc_text=p.getPlainText();p.toc_key='section'+str(head)
  story.append(p)
 elif t in ('Para','Plain'):
  if len(c)==1 and c[0]['t']=='Math' and c[0]['c'][0]['t']=='DisplayMath':
   tex=c[0]['c'][1];e=eq(tex,True)
   if e:
    f,w,h=e;im=Image(f,width=w,height=h,hAlign='CENTER');story.append(KeepTogether([Spacer(1,4),im,Spacer(1,6)]))
   else: story.append(Paragraph(esc(tex),S['small']))
  else:story.append(Paragraph(inline(c),S['body']))
 elif t=='OrderedList':
  for i,item in enumerate(c[1],start=c[0][0]):
   for j,bb in enumerate(item):
    story.append(Paragraph((str(i)+'. ' if j==0 else '')+inline(bb['c']),S['body']))
 elif t=='Figure':
  fig+=1
  caption=' '.join(inline(z['c']) for z in c[1][1]);path=R/c[2][0]['c'][0]['c'][2][0];png=cache/(path.stem+'.png')
  if not png.exists():subprocess.run(['pdftoppm','-png','-r','210','-singlefile',str(path),str(png.with_suffix(''))],check=True)
  with PILImage.open(png) as im:w,h=im.size
  w2=min(FW-15,445);h2=w2*h/w
  if h2>250:w2*=250/h2;h2=250
  story.append(KeepTogether([Spacer(1,4),Image(str(png),width=w2,height=h2,hAlign='CENTER'),Spacer(1,4),Paragraph(f'<b>Figure {fig}.</b> '+caption,S['caption'])]))
 elif t=='Table':
  tab+=1
  specs=c[2];n=len(specs);rows=c[3][1]+[row for part in c[4] for row in part[2]+part[3]]+c[5][1]
  align=[a[0]['t']=='AlignRight' for a in specs];raw=[[cell_text(x) for x in row[1]] for row in rows]
  # infer widths using original alignment and maximum approximate label length; give prose columns more room
  lens=[]
  for j in range(n):
   vs=[len(re.sub('<[^>]+>','',row[j])) for row in raw];lens.append(min(90,max(11,npquant(vs))))
  minw=[43 if a else 57 for a in align]
  if n>=8:minw=[40 if a else 52 for a in align]
  # weighting based on lengths and alignment
  weight=[(1.0 if a else 1.15)*max(8,v)**0.78 for a,v in zip(align,lens)]
  if sum(minw)>FW: minw=[FW/n*.65]*n
  extra=FW-sum(minw);widths=[m+extra*w/sum(weight) for m,w in zip(minw,weight)]
  data=[]
  for r,row in enumerate(raw):
   data.append([Paragraph(v,S[('thR' if align[j] else 'th') if r==0 else ('cellR' if align[j] else 'cell')]) for j,v in enumerate(row)])
  table=LongTable(data,colWidths=widths,repeatRows=1,hAlign='LEFT',splitByRow=1)
  table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e6eef4')),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5),('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),('LINEBELOW',(0,0),(-1,0),.7,colors.HexColor('#8ba3b4')),('LINEBELOW',(0,1),(-1,-1),.3,colors.HexColor('#dce5eb')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f6f8fa')])]))
  label=Paragraph(f'<b>Table {tab}.</b>',S['caption']);story.append(label)
  story.append(table);story.append(Spacer(1,8))
 else:raise ValueError(t)
 last_break=False
doc.multiBuild(story)
print('Wrote',OUT,'figures',fig,'tables',tab,'failed equations',len(failed))
for x in failed:print('MATH ERROR',x)
