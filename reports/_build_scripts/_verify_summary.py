import zipfile, re, os
import xml.etree.ElementTree as ET

p = r'e:\Java EE期末大作业\reports\双向部署交付说明-搭档成绩管理系统部署证据（王文冉）.docx'
z = zipfile.ZipFile(p)
print('zip_ok =', z.testzip() is None)
xml = z.read('word/document.xml').decode('utf-8')
root = ET.fromstring(xml)
print('xml_ok = True')
text = ''.join(t.text or '' for t in root.iter() if t.tag.endswith('}t'))
for k in ['「双向部署」交付说明', '一、交付文件清单', '五、验证结果', '图 4 数据库/DAO 自检']:
    print(f'must[{k}] =', k in text)
rels = z.read('word/_rels/document.xml.rels').decode('utf-8')
embeds = re.findall(r'r:embed="(rId\d+)"', xml)
relmap = dict(re.findall(r'Id="(rId\d+)"[^>]*Target="([^"]+)"', rels))
print('drawings =', len(embeds), 'missing_rel =', [e for e in embeds if e not in relmap])
print('missing_media =', [relmap[e] for e in embeds if ('word/' + relmap.get(e, '')) not in z.namelist()])
print('media =', [n for n in z.namelist() if n.startswith('word/media/')])
print('paras =', xml.count('<w:p>') + xml.count('<w:p '))
print('tables =', xml.count('<w:tbl>'))
