# -*- coding: utf-8 -*-
"""基于实验六模板生成汇总 Word 文档：文件清单 + 环境 + 步骤 + 验证 + 截图。"""
import os, sys, re, zipfile
sys.path.insert(0, r'e:\Java EE期末大作业')
from _annotate_docx import P, H2, TBL, IMG, img_extent

BASE = r'e:\Java EE期末大作业'
SHOT = os.path.join(BASE, r'搭档项目_成绩管理系统\JavaEE成绩管理系统\docs\screenshots')
TPL = os.path.join(BASE, r'reports\_backup_20261208\第6份实验报告-实验六 配对编程与搭档项目首次部署.docx')
OUT = os.path.join(BASE, r'reports\双向部署交付说明-搭档成绩管理系统部署证据（王文冉）.docx')

def TITLE(t):
    return ('<w:p><w:pPr><w:jc w:val="center"/></w:pPr><w:r><w:rPr><w:b/>'
            f'<w:sz w:val="36"/></w:rPr><w:t xml:space="preserve">{t}</w:t></w:r></w:p>')

def SUB(t):
    return ('<w:p><w:pPr><w:jc w:val="center"/></w:pPr><w:r><w:t xml:space="preserve">'
            f'{t}</w:t></w:r></w:p>')

blocks = []
blocks.append(TITLE('「双向部署」交付说明：搭档成绩管理系统部署证据汇编'))
blocks.append(SUB('姓名：王文冉    学号：24110741089    班级：24 软工 2 班    日期：2026-12-08'))
blocks.append(P('说明：本文档汇总「我部署搭档项目」方向所需的全部文件、命令、验证结果与截图。搭档为罗集森（学号 24110741068，24 软工 2 班），项目为「成绩管理系统」，仓库 https://github.com/2683434951-prog/javaee-homework。所有结论均来自本机真实执行，未执行项已明确标注。'))

blocks.append(H2('一、交付文件清单'))
blocks.append(TBL([
    ['文件 / 位置', '说明'],
    ['搭档项目源码（src、sql、pom.xml、web.xml）', 'JavaEE 8 成绩管理系统，javax.servlet 4.0 + JSP/JSTL + 原生 JDBC'],
    ['target/score-management.war', '本机 mvn clean package 构建产物，BUILD SUCCESS'],
    ['src/main/resources/db.properties', '补充的数据库配置（已在 .gitignore，不提交）'],
    ['ScoreServlet.java', '新增 requireRole 角色校验，修复学生越权调用教师接口'],
    ['deploy-local.bat / start-local.bat / stop-local.bat', '适配本机路径的打包部署、启动与停止脚本'],
    ['docs/部署验证记录-本机.md', '部署过程、命令输出与验证结果记录'],
    ['docs/screenshots/deploy_*.png（4 张）', '首页、登录页、健康检查、数据库自检截图'],
    ['实验六 / 七 / 八 DOCX 与 PDF', '已补充搭档项目部署记录与截图（2026-12-08）'],
], [4200, 3972]))

blocks.append(H2('二、本机部署环境'))
blocks.append(TBL([
    ['组件', '版本 / 位置'],
    ['操作系统', 'Windows 11'],
    ['JDK', '21.0.8（D:\\java\\JDK_21）'],
    ['Tomcat', '9.0.121（D:\\java\\Tomcat\\apache-tomcat-9.0.121-windows-x64\\apache-tomcat-9.0.121）'],
    ['MySQL', '8.x，Windows 服务 MySQL，端口 3306'],
    ['Maven', 'IDEA 内置 maven3（mvn.cmd）'],
], [4200, 3972]))

blocks.append(H2('三、部署步骤（本机实际执行）'))
blocks.append(P('（1）初始化数据库：使用搭档仓库自带 tools/InitDb.java 执行 sql/schema.sql（本机 mysql.exe 缺 OpenSSL DLL，无法直接用命令行），输出 schema executed OK、students=6 users=2 scores=10 javaAvg=70.0。'))
blocks.append(P('（2）构建 WAR：mvn -B -DskipTests clean package，输出 BUILD SUCCESS，产物 target/score-management.war。'))
blocks.append(P('（3）部署启动：复制 WAR 到 Tomcat 9 的 webapps/，设置 JAVA_HOME 为 JDK 21 后启动 Tomcat。'))
blocks.append(P('（4）访问验证：http://localhost:8080/score-management/，并按功能与安全用例逐项检查。'))

blocks.append(H2('四、部署前补充与缺陷修复'))
blocks.append(P('补充 db.properties：原压缩包只有 db.properties.example，而 DBUtil 从 classpath 读取 db.properties，缺失会直接报“数据库配置加载失败”，已按模板填入本机账号（该文件在 .gitignore 中，不提交仓库）。'))
blocks.append(P('修复越权：LoginFilter 对 /score 只判断“是否登录”，不区分角色，学生登录后可 POST /score?action=add 录入成绩、GET /score?action=stats 查看统计。已在 ScoreServlet 增加 requireRole 校验，学生访问教师功能返回 403。'))

blocks.append(H2('五、验证结果（真实 HTTP 响应与页面）'))
blocks.append(TBL([
    ['检查项', '结果', '说明'],
    ['健康检查 GET /health', '200', 'status=UP，db=UP，version=1.0'],
    ['数据库/DAO 自检 GET /test', '200', '2024001 的 Java 85、数据库原理 78'],
    ['首页 GET /', '200', '中文显示正常'],
    ['教师登录 teacher/123456', '通过', '跳转教师工作台'],
    ['教师录入 2024006 / Java程序设计 / 88', '通过', '提示“录入成功”'],
    ['录入后统计 Java 程序设计', '通过', '平均分由 70.0 变为 73.0'],
    ['学生登录 2024001/123456', '通过', '跳转学生中心'],
    ['学生查成绩 GET /score?action=list', '200', '显示 85 / 78，个人平均 81.5'],
    ['学生越权统计 GET /score?action=stats', '403', '角色校验生效'],
    ['学生越权录分 POST /score?action=add', '403', '角色校验生效'],
    ['未登录访问 GET /score?action=list', '302', '跳转登录页'],
], [2600, 1000, 5472]))

blocks.append(H2('六、部署截图'))
for fn, cap in [
    ('deploy_home.png', '图 1 部署后首页（http://localhost:8080/score-management/）'),
    ('deploy_login.png', '图 2 登录页'),
    ('deploy_health.png', '图 3 健康检查 /health：status=UP，db=UP'),
    ('deploy_test.png', '图 4 数据库/DAO 自检 /test：2024001 成绩读取正常'),
]:
    blocks.append(('img', os.path.join(SHOT, fn)))
    blocks.append(P(cap, center=True))

blocks.append(H2('七、业务页面截图（项目原有）'))
for fn, cap in [
    ('home.png', '图 5 首页'),
    ('login.png', '图 6 登录页'),
    ('student_scores.png', '图 7 学生成绩列表'),
    ('teacher_add.png', '图 8 教师录入成绩'),
    ('teacher_stats.png', '图 9 教师统计'),
]:
    blocks.append(('img', os.path.join(SHOT, fn)))
    blocks.append(P(cap, center=True))

blocks.append(H2('八、结论'))
blocks.append(P('搭档项目在本机构建成功、部署成功，功能与安全校验全部通过，双向部署中“我部署搭档项目”方向已完成；“搭档部署我的项目”方向仍待搭档反馈。Docker Compose 与外部设备访问未执行。'))

with zipfile.ZipFile(TPL) as z:
    infos = z.infolist()
    data = {i.filename: z.read(i.filename) for i in infos}
rels = data['word/_rels/document.xml.rels'].decode('utf-8')
used = [int(x) for x in re.findall(r'Id="rId(\d+)"', rels)]
rid = (max(used) + 1) if used else 1
did = 9301
media = []
out = []
for b in blocks:
    if isinstance(b, tuple) and b[0] == 'img':
        cx, cy = img_extent(b[1])
        media.append((f'media/summary{len(media)+1}.png', b[1]))
        out.append(IMG(f'rId{rid}', did, cx, cy))
        rid += 1
        did += 1
    else:
        out.append(b)
frag = ''.join(out)

xml = data['word/document.xml'].decode('utf-8')
body_start = xml.index('<w:body>') + len('<w:body>')
sect = xml.rindex('<w:sectPr')
xml = xml[:body_start] + frag + xml[sect:]
data['word/document.xml'] = xml.encode('utf-8')

add = ''
for i, (name, path) in enumerate(media):
    add += ('<Relationship Id="rId%d" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="%s"/>' % (rid - len(media) + i, name))
    with open(path, 'rb') as f:
        data['word/' + name] = f.read()
data['word/_rels/document.xml.rels'] = rels.replace('</Relationships>', add + '</Relationships>').encode('utf-8')

ct = data['[Content_Types].xml'].decode('utf-8')
if 'Extension="png"' not in ct:
    ct = ct.replace('<Default Extension="xml"', '<Default Extension="png" ContentType="image/png"/><Default Extension="xml"', 1)
data['[Content_Types].xml'] = ct.encode('utf-8')

if os.path.exists(OUT):
    os.remove(OUT)
existing = [i.filename for i in infos]
with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('[Content_Types].xml', data['[Content_Types].xml'])
    for i in infos:
        if i.filename == '[Content_Types].xml':
            continue
        z.writestr(i, data[i.filename])
    for name, _ in media:
        if 'word/' + name not in existing:
            z.writestr('word/' + name, data['word/' + name])
print('built', OUT, 'images', len(media), 'bytes', os.path.getsize(OUT))

