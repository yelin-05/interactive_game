# -*- coding: utf-8 -*-
"""直接编辑 docx 的 OOXML：追加章节（标题/正文/表格/图片）并替换过时表述。"""
import zipfile, re, os, shutil, struct, sys
from xml.sax.saxutils import escape

H2_STYLE = '21'          # 标题 2 的 styleId
TBL_STYLE = 'a3'         # Normal Table
IMG_W = 5700000          # 图片宽度（EMU），约 6.2 英寸
MAX_H = 6400000

def P(text, center=False):
    jc = '<w:jc w:val="center"/>' if center else ''
    ppr = f'<w:pPr>{jc}</w:pPr>' if jc else ''
    return f'<w:p>{ppr}<w:r><w:t xml:space="preserve">{escape(text)}</w:t></w:r></w:p>'

def H2(text):
    return (f'<w:p><w:pPr><w:pStyle w:val="{H2_STYLE}"/></w:pPr>'
            f'<w:r><w:t xml:space="preserve">{escape(text)}</w:t></w:r></w:p>')

def IMG(rid, did, cx, cy):
    return (
        '<w:p><w:pPr><w:jc w:val="center"/></w:pPr><w:r><w:drawing>'
        f'<wp:inline distT="0" distB="0" distL="0" distR="0">'
        f'<wp:extent cx="{cx}" cy="{cy}"/><wp:effectExtent l="0" t="0" r="0" b="0"/>'
        f'<wp:docPr id="{did}" name="Picture {did}"/>'
        '<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
        '<a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
        '<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">'
        f'<pic:nvPicPr><pic:cNvPr id="{did}" name="Picture {did}"/><pic:cNvPicPr/></pic:nvPicPr>'
        f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
        '<pic:spPr><a:xfrm><a:off x="0" y="0"/>'
        f'<a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
        '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic>'
        '</a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>'
    )

def TBL(rows, widths):
    total = sum(widths)
    grid = ''.join(f'<w:gridCol w:w="{w}"/>' for w in widths)
    sides = ['top', 'left', 'bottom', 'right', 'insideH', 'insideV']
    borders = '<w:tblBorders>' + ''.join(
        f'<w:{s} w:val="single" w:sz="4" w:space="0" w:color="auto"/>' for s in sides) + '</w:tblBorders>'
    trs = ''
    for r in rows:
        tcs = ''
        for c, w in zip(r, widths):
            tcs += (f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/></w:tcPr>{P(c)}</w:tc>')
        trs += f'<w:tr>{tcs}</w:tr>'
    return (f'<w:tbl><w:tblPr><w:tblStyle w:val="{TBL_STYLE}"/><w:tblW w:w="{total}" w:type="dxa"/>'
            f'<w:jc w:val="center"/>{borders}</w:tblPr><w:tblGrid>{grid}</w:tblGrid>{trs}</w:tbl><w:p/>')

def png_size(path):
    with open(path, 'rb') as f:
        head = f.read(24)
    if head[:8] != b'\x89PNG\r\n\x1a\n':
        return None
    w, h = struct.unpack('>II', head[16:24])
    return w, h

def img_extent(path):
    sz = png_size(path)
    if not sz:
        return IMG_W, IMG_W * 9 // 16
    w, h = sz
    cy = int(IMG_W * h / w)
    if cy > MAX_H:
        cy = MAX_H
        cx = int(MAX_H * w / h)
        return cx, cy
    return IMG_W, cy


def build_blocks(blocks, start_rid, start_did, media_prefix, media_list):
    rid, did, out = start_rid, start_did, []
    for b in blocks:
        kind = b[0]
        if kind == 'h2':
            out.append(H2(b[1]))
        elif kind == 'p':
            out.append(P(b[1]))
        elif kind == 'cap':
            out.append(P(b[1], center=True))
        elif kind == 'tbl':
            out.append(TBL(b[1], b[2]))
        elif kind == 'img':
            path = b[1]
            cx, cy = img_extent(path)
            name = f'media/{media_prefix}{len(media_list)+1}.png'
            media_list.append((name, path))
            out.append(IMG(f'rId{rid}', did, cx, cy))
            rid += 1
            did += 1
    return ''.join(out), rid, did

def apply_docx(src, dst, replacements, blocks, media_prefix):
    with zipfile.ZipFile(src) as z:
        infos = z.infolist()
        data = {i.filename: z.read(i.filename) for i in infos}
    xml = data['word/document.xml'].decode('utf-8')
    for old, new in replacements:
        n = xml.count(old)
        if n != 1:
            raise SystemExit(f'替换命中次数异常({n})：{old[:40]}')
        xml = xml.replace(old, new)

    rels = data['word/_rels/document.xml.rels'].decode('utf-8')
    used = [int(x) for x in re.findall(r'Id="rId(\d+)"', rels)]
    next_rid = (max(used) + 1) if used else 1
    media_list = []
    frag, _, _ = build_blocks(blocks, next_rid, 9201, media_prefix, media_list)

    idx = xml.rfind('<w:sectPr')
    if idx < 0:
        raise SystemExit('未找到 sectPr')
    xml = xml[:idx] + frag + xml[idx:]
    data['word/document.xml'] = xml.encode('utf-8')

    add_rel = ''
    for i, (name, path) in enumerate(media_list):
        rid = next_rid + i
        add_rel += (f'<Relationship Id="rId{rid}" '
                    'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" '
                    f'Target="{name}"/>')
        with open(path, 'rb') as f:
            data['word/' + name] = f.read()
    rels = rels.replace('</Relationships>', add_rel + '</Relationships>')
    data['word/_rels/document.xml.rels'] = rels.encode('utf-8')

    ct = data['[Content_Types].xml'].decode('utf-8')
    if 'Extension="png"' not in ct:
        ct = ct.replace('<Default Extension="xml"',
                        '<Default Extension="png" ContentType="image/png"/><Default Extension="xml"', 1)
    data['[Content_Types].xml'] = ct.encode('utf-8')

    if os.path.exists(dst):
        os.remove(dst)
    existing = [i.filename for i in infos]
    with zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', data['[Content_Types].xml'])
        for i in infos:
            if i.filename == '[Content_Types].xml':
                continue
            z.writestr(i, data[i.filename])
        for name, _ in media_list:
            key = 'word/' + name
            if key not in existing:
                z.writestr(key, data[key])
    return len(media_list)

def fix_row(xml, key, status_old, status_new, ev_old, ev_new):
    for m in re.finditer(r'<w:tr\b.*?</w:tr>', xml, re.S):
        row = m.group(0)
        if key in row:
            new = row.replace(f'>{status_old}</w:t>', f'>{status_new}</w:t>', 1)
            assert ev_old in new, '证据文本未找到'
            new = new.replace(ev_old, escape(ev_new), 1)
            return xml[:m.start()] + new + xml[m.end():]
    raise SystemExit('未找到表格行：' + key)


# ---------------- 规格定义 ----------------
BASE = r'e:\Java EE期末大作业'
SHOT = os.path.join(BASE, r'搭档项目_成绩管理系统\JavaEE成绩管理系统\docs\screenshots')
R6 = os.path.join(BASE, r'reports\第6份实验报告-实验六 配对编程与搭档项目首次部署.docx')
R7 = os.path.join(BASE, r'reports\第7份实验报告-实验七 双向部署确认与部署加固.docx')
R8 = os.path.join(BASE, r'reports\第8份实验报告-实验八 GitHub最终提交与课程总结.docx')

TABLE_HEAD = ['检查项', '结果', '说明']
TABLE_W = [3200, 900, 4972]

REP7 = [
    ('Docker Compose、搭档部署和外部设备访问未执行。',
     'Docker Compose 与外部设备访问未执行，搭档项目已于 2026-12-08 在本机完成部署。'),
    ('双向部署尚未执行。', '其中“我部署搭档项目”已完成（见第十节补充记录）。'),
    ('现有验证结论限定于个人项目本机 WAR 部署；双向部署、Docker 与外部访问未执行。已取得搭档罗集森仓库并进行信息核对，双向部署仍待完成。',
     '个人项目本机 WAR 部署与搭档项目本机部署均已通过（后者见第十节）；Docker 与外部设备访问未执行，仅“搭档部署我的项目”方向仍待搭档反馈。'),
]

BLOCKS7 = [
    ('h2', '十、补充记录（2026-12-08）：搭档项目本机部署已执行'),
    ('p', '上述“未执行”为本报告 2026-11-24 成文时的状态。2026-12-08 已在本人电脑上实际完成“我部署搭档项目”方向：取得搭档罗集森（24110741068）的「成绩管理系统」源码，在本机独立 Tomcat 9.0.121 上完成数据库初始化、WAR 构建、部署与访问验证，并保留命令输出与页面截图。'),
    ('p', '1. 本机环境：Windows 11；JDK 21.0.8（D:\\java\\JDK_21）；Tomcat 9.0.121；MySQL 8（Windows 服务 MySQL，端口 3306）；Maven（IDEA 内置）。搭档项目采用 javax.servlet 4.0 + JSP/JSTL + 原生 JDBC，打包为 WAR，符合课程 JavaEE 8 基线。'),
    ('p', '2. 执行步骤：（1）使用搭档仓库自带 tools/InitDb.java 执行 sql/schema.sql 初始化数据库，输出 schema executed OK、students=6 users=2 scores=10 javaAvg=70.0；（2）mvn -B -DskipTests clean package，输出 BUILD SUCCESS，产物 target/score-management.war；（3）复制 WAR 到 Tomcat 9 的 webapps/ 并启动（JAVA_HOME 指向 JDK 21）；（4）访问 http://localhost:8080/score-management/。'),
    ('p', '3. 部署前补充与缺陷修复：（1）原压缩包只有 db.properties.example，而 DBUtil 从 classpath 读取 db.properties，缺失会直接报“数据库配置加载失败”，已按模板补充 db.properties（该文件在 .gitignore 中，不提交仓库）；（2）LoginFilter 对 /score 只判断是否登录、不区分角色，学生登录后可 POST /score?action=add 录入成绩、GET /score?action=stats 查看统计；已在 ScoreServlet 增加 requireRole 校验，学生访问教师功能返回 403。'),
    ('p', '4. 验证结果（真实 HTTP 响应与页面）：'),
    ('tbl', [
        TABLE_HEAD,
        ['健康检查 GET /health', '200', 'status=UP，db=UP，version=1.0'],
        ['数据库/DAO 自检 GET /test', '200', '打印 2024001 的 Java 85、数据库原理 78'],
        ['首页 GET /', '200', '中文显示正常'],
        ['教师登录 teacher/123456', '通过', '跳转教师工作台'],
        ['教师录入 2024006 / Java程序设计 / 88', '通过', '提示“录入成功”'],
        ['录入后统计 Java 程序设计', '通过', '平均分由 70.0 变为 73.0'],
        ['学生登录 2024001/123456', '通过', '跳转学生中心'],
        ['学生查成绩 GET /score?action=list', '200', '显示 85 / 78，个人平均 81.5'],
        ['学生越权统计 GET /score?action=stats', '403', '角色校验生效'],
        ['学生越权录分 POST /score?action=add', '403', '角色校验生效'],
        ['未登录访问 GET /score?action=list', '302', '跳转登录页'],
    ], TABLE_W),
    ('p', '5. 部署截图如下。'),
    ('img', os.path.join(SHOT, 'deploy_home.png')),
    ('cap', '图 7-补1 搭档项目部署后首页（http://localhost:8080/score-management/）'),
    ('img', os.path.join(SHOT, 'deploy_login.png')),
    ('cap', '图 7-补2 登录页'),
    ('img', os.path.join(SHOT, 'deploy_health.png')),
    ('cap', '图 7-补3 健康检查 /health：status=UP，db=UP'),
    ('img', os.path.join(SHOT, 'deploy_test.png')),
    ('cap', '图 7-补4 数据库/DAO 自检 /test：2024001 成绩读取正常'),
    ('p', '综上，实验七“双向部署”中“我部署搭档项目”方向已由“未执行”转为“已完成”，并有命令输出与截图证据；“搭档部署我的项目”方向仍需搭档反馈后补充。'),
]

BLOCKS6 = [
    ('h2', '五、补充记录（2026-12-08）：搭档项目本机首次部署实录'),
    ('p', '本报告 2026-11-24 成文时完成的是结对、仓库与材料交换。2026-12-08 已在本人电脑上完成搭档罗集森（24110741068）「成绩管理系统」的首次实际部署，过程与结果如下。'),
    ('p', '1. 环境与项目：Windows 11、JDK 21.0.8、Tomcat 9.0.121、MySQL 8；项目为 javax.servlet 4.0 + JSP/JSTL + 原生 JDBC 的 WAR 工程，仓库 https://github.com/2683434951-prog/javaee-homework。'),
    ('p', '2. 执行步骤：用 tools/InitDb.java 执行 sql/schema.sql 初始化数据库（students=6、users=2、scores=10）；mvn -B -DskipTests clean package 生成 target/score-management.war；复制到 Tomcat 9 的 webapps/ 后启动；访问 http://localhost:8080/score-management/。'),
    ('p', '3. 首次部署发现的问题与修复：补充缺失的 db.properties；在 ScoreServlet 增加角色校验，修复学生可调用教师接口的越权问题，越权请求返回 403。'),
    ('p', '4. 验证结果：'),
    ('tbl', [
        TABLE_HEAD,
        ['健康检查 /health', '200', 'status=UP，db=UP'],
        ['数据库/DAO 自检 /test', '200', '2024001 的 Java 85、数据库原理 78'],
        ['教师登录与录入', '通过', '录入 2024006 / Java 88 成功'],
        ['录入后统计', '通过', 'Java 平均分 70.0 变为 73.0'],
        ['学生登录与查成绩', '通过', '85 / 78，平均 81.5'],
        ['学生越权访问教师功能', '403', '统计与录分均被拒绝'],
    ], TABLE_W),
    ('p', '5. 部署截图：'),
    ('img', os.path.join(SHOT, 'deploy_home.png')),
    ('cap', '图 6-补1 搭档项目部署后首页'),
    ('img', os.path.join(SHOT, 'deploy_login.png')),
    ('cap', '图 6-补2 登录页'),
    ('img', os.path.join(SHOT, 'deploy_health.png')),
    ('cap', '图 6-补3 健康检查 /health：status=UP，db=UP'),
    ('img', os.path.join(SHOT, 'deploy_test.png')),
    ('cap', '图 6-补4 数据库/DAO 自检 /test'),
    ('p', '结论：搭档项目在本机构建成功、部署成功，功能与安全校验全部通过，实验六的“搭档项目首次部署”已真实完成。'),
]

REP8 = [
    ('尚未实际执行，实验六与实验七中的部署执行相关内容仍为待完成。',
     '中“我部署搭档项目”已于 2026-12-08 在本机完成并通过检查（见第十节补充记录），“搭档部署我的项目”方向仍待搭档反馈。'),
    ('双向部署与公网访问未执行（已取得搭档罗集森仓库并完成信息核对），现有验证结论限定于本机 WAR 部署。',
     '公网访问未执行；“我部署搭档项目”已于 2026-12-08 在本机完成并通过检查（见第十节），现有验证结论覆盖本机 WAR 部署与搭档项目本机部署。'),
    ('八份报告内嵌图片数量为 2、2、4、4、6、0、2、8；',
     '八份报告均已内嵌运行截图，其中实验六、七、八补充了搭档项目部署截图；'),
]

BLOCKS8 = [
    ('h2', '十、补充记录（2026-12-08）：双向部署“我部署搭档项目”已完成'),
    ('p', '2026-12-08 已在本人电脑上完成对搭档罗集森「成绩管理系统」的本机部署与验证：用 tools/InitDb.java 初始化数据库（students=6、users=2、scores=10），mvn 打包生成 score-management.war，部署到 Tomcat 9.0.121；/health 返回 status=UP、db=UP。教师登录、成绩录入（2024006 / Java 88，平均分 70.0 变为 73.0）、学生查成绩（85 / 78，平均 81.5）均实测通过；学生越权访问教师统计与录分返回 403，未登录访问返回 302 跳转登录页。'),
    ('p', '部署过程中发现并修复两处问题：一是原包缺少 db.properties 导致应用无法启动，已按模板补充；二是 LoginFilter 只判断登录、不区分角色，学生可调用教师接口，已在 ScoreServlet 增加角色校验。截图如下。'),
    ('img', os.path.join(SHOT, 'deploy_home.png')),
    ('cap', '图 8-补1 搭档项目部署后首页'),
    ('img', os.path.join(SHOT, 'deploy_health.png')),
    ('cap', '图 8-补2 搭档项目健康检查 /health：status=UP，db=UP'),
    ('p', '至此，“双向部署”中“我部署搭档项目”方向已完成；“搭档部署我的项目”方向仍待搭档反馈。'),
]

ROW7 = dict(key='我部署搭档项目', status_old='未执行', status_new='已完成',
            ev_old='搭档仓库已取得：https://github.com/2683434951-prog/javaee-homework（成绩管理系统），尚未本机 clone 部署',
            ev_new='2026-12-08 在本机（Windows 11 + JDK 21 + Tomcat 9.0.121 + MySQL 8）完成部署，/health 返回 status=UP,db=UP；登录、录分、统计与越权拦截实测通过（见第十节，截图 7-补1～4）')

def fix_row_file(path, row):
    with zipfile.ZipFile(path) as z:
        infos = z.infolist()
        data = {i.filename: z.read(i.filename) for i in infos}
    xml = data['word/document.xml'].decode('utf-8')
    xml = fix_row(xml, row['key'], row['status_old'], row['status_new'], row['ev_old'], row['ev_new'])
    data['word/document.xml'] = xml.encode('utf-8')
    os.remove(path)
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        for i in infos:
            z.writestr(i, data[i.filename])

def apply_all(check_only):
    backup = os.path.join(BASE, 'reports', '_backup_20261208')
    os.makedirs(backup, exist_ok=True)
    jobs = [(R6, [], BLOCKS6, 'r6deploy'),
            (R7, REP7, BLOCKS7, 'r7deploy'),
            (R8, REP8, BLOCKS8, 'r8deploy')]
    out = []
    for src, reps, blocks, prefix in jobs:
        name = os.path.basename(src)
        if check_only:
            with zipfile.ZipFile(src) as z:
                xml = z.read('word/document.xml').decode('utf-8')
            for old, _ in reps:
                out.append(f'{name} :: 命中 {xml.count(old)} :: {old[:36]}')
            if src == R7:
                found = any(ROW7['ev_old'] in m.group(0)
                            for m in re.finditer(r'<w:tr\b.*?</w:tr>', xml, re.S))
                out.append(f'{name} :: 表格行证据命中 {int(found)}')
            continue
        if not os.path.exists(os.path.join(backup, name)):
            shutil.copy2(src, os.path.join(backup, name))
        tmp = src + '.tmp'
        n = apply_docx(src, tmp, reps, blocks, prefix)
        if src == R7:
            fix_row_file(tmp, ROW7)
        os.replace(tmp, src)
        out.append(f'{name} :: 追加图片 {n} 张')
    return out

if __name__ == '__main__':
    for line in apply_all('--check' in sys.argv):
        print(line)

