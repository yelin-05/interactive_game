import zipfile, os, sys

p = r'e:\Java EE期末大作业\reports\第8份实验报告-实验八 GitHub最终提交与课程总结.docx'
old = '现有部署结论仅覆盖个人项目本机 WAR 部署。'
new = '现有部署结论覆盖个人项目本机 WAR 部署与搭档项目本机部署。'

with zipfile.ZipFile(p) as z:
    infos = z.infolist()
    data = {i.filename: z.read(i.filename) for i in infos}
xml = data['word/document.xml'].decode('utf-8')
n = xml.count(old)
print('hit', n)
if n == 1:
    data['word/document.xml'] = xml.replace(old, new).encode('utf-8')
    os.remove(p)
    with zipfile.ZipFile(p, 'w', zipfile.ZIP_DEFLATED) as z:
        for i in infos:
            z.writestr(i, data[i.filename])
    print('patched')
else:
    sys.exit(1)
