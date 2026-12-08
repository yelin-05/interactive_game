import zipfile, re, sys, os
import xml.etree.ElementTree as ET

BASE = r'e:\Java EE期末大作业'
docs = [
    (os.path.join(BASE, r'reports\第6份实验报告-实验六 配对编程与搭档项目首次部署.docx'),
     ['五、补充记录（2026-12-08）', '图 6-补4'], []),
    (os.path.join(BASE, r'reports\第7份实验报告-实验七 双向部署确认与部署加固.docx'),
     ['十、补充记录（2026-12-08）', '图 7-补4', '我部署搭档项目', '已完成'], ['双向部署尚未执行']),
    (os.path.join(BASE, r'reports\第8份实验报告-实验八 GitHub最终提交与课程总结.docx'),
     ['十、补充记录（2026-12-08）', '图 8-补2'], ['尚未实际执行']),
]
ok = True
for path, must, forbidden in docs:
    name = os.path.basename(path)
    print('=====', name)
    try:
        z = zipfile.ZipFile(path)
        bad = z.testzip()
        print('  zip_ok =', bad is None)
        xml = z.read('word/document.xml').decode('utf-8')
        root = ET.fromstring(xml)
        print('  xml_ok = True')
        text = ''.join(t.text or '' for t in root.iter() if t.tag.endswith('}t'))
        for m in must:
            hit = m in text
            print(f'  must[{m}] = {hit}')
            ok = ok and hit
        for f in forbidden:
            hit = f in text
            print(f'  forbidden[{f}] = {hit}')
            ok = ok and not hit
        rels = z.read('word/_rels/document.xml.rels').decode('utf-8')
        embeds = re.findall(r'r:embed="(rId\d+)"', xml)
        relmap = dict(re.findall(r'Id="(rId\d+)"[^>]*Target="([^"]+)"', rels))
        missing = [e for e in embeds if e not in relmap]
        print('  drawings =', len(embeds), 'missing_rel =', missing)
        ok = ok and not missing
        miss_file = [relmap[e] for e in embeds
                     if 'media/' in relmap.get(e, '') and ('word/' + relmap[e]) not in z.namelist()]
        print('  missing_media =', miss_file)
        ok = ok and not miss_file
        media = [n for n in z.namelist() if n.startswith('word/media/')]
        print('  media_files =', len(media), media[-4:])
    except Exception as e:
        print('  ERR', e)
        ok = False
print('\nALL_OK =', ok)
