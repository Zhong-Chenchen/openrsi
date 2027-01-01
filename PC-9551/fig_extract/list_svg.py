import xml.etree.ElementTree as ET,re,sys
f=sys.argv[1]
root=ET.parse(f).getroot(); ns={'s':'http://www.w3.org/2000/svg'}
for i,e in enumerate(root.iter('{http://www.w3.org/2000/svg}path')):
 st=e.attrib.get('style',''); d=e.attrib.get('d','')
 if 'stroke:' in st and ('stroke:none' not in st):
  color=re.search(r'stroke:rgb\(([^)]*)\)',st); lw=re.search(r'stroke-width:([^;]+)',st); tr=e.attrib.get('transform','')
  print(i, 'len',len(d),'nM',d.count('M'),'nL',d.count('L'),'color',color.group(1) if color else '?','lw',lw.group(1) if lw else '?','tr',tr,'start',d[:100])
