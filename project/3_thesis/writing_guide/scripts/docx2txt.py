import zipfile, re, sys
from xml.etree import ElementTree as ET
W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
z=zipfile.ZipFile(sys.argv[1]); root=ET.fromstring(z.read('word/document.xml'))
body=root.find(W+'body'); out=[]
def ptext(p):
    t=''.join((n.text or '') for n in p.iter() if n.tag in (W+'t',))
    if p.find('.//'+W+'drawing') is not None or p.find('.//{urn:schemas-microsoft-com:vml}imagedata') is not None: t='[IMAGE] '+t
    if p.find('.//{http://schemas.openxmlformats.org/officeDocument/2006/math}oMath') is not None: t+=' [EQUATION]'
    st=p.find(W+'pPr/'+W+'pStyle'); s=st.get(W+'val') if st is not None else ''
    return s,t
for el in body:
    if el.tag==W+'p':
        s,t=ptext(el)
        if t.strip(): out.append((f'<{s}> ' if s and s.lower().startswith(('heading','caption','title')) else '')+t)
    elif el.tag==W+'tbl':
        out.append('[TABLE]')
        for r in el.findall(W+'tr'):
            out.append(' | '.join(''.join(x.text or '' for x in c.iter(W+'t')) for c in r.findall(W+'tc')))
        out.append('[/TABLE]')
open(sys.argv[2],'w',encoding='utf-8').write('\n'.join(out))
