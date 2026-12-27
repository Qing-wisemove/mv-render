# -*- coding: utf-8 -*-
"""把时刻（moments）、打点规则（rules）、个别镜头参数写进 工程/cues.json。重复跑结果一样。"""
import io, json, pathlib

root = pathlib.Path(__file__).resolve().parent.parent / '工程'
C = json.load(io.open(root / 'cues.json', encoding='utf8'))


def F(color, amt): return {"fx": "flash", "color": color, "amt": amt}
def Pn(amt): return {"fx": "punch", "amt": amt}
def Sh(amt): return {"fx": "shake", "amt": amt}


big = [
    ("bar1", "点灯", [F("#ffb561", .5), Pn(.05)], "黑暗里烛火点着，纸鱼灯从里面亮起来"),
    ("bar3", "满城亮灯", [Pn(.04)], "切到全景：全城的灯从左到右亮起来，题字写上去"),
    ("line2@阔气", "金光", [F("#ffd27a", .28), Pn(.03)], "公子一行的金灯金光四溅，他和纸鱼灯被挤到角落"),
    ("line4@鱼", "沙里的鱼", [F("#ffb561", .35), Pn(.05)], "切到俯看的沙面：沙纹如水，一条红鲤在沙里游"),
    ("bar17", "银河", [Pn(.035)], "镜头上摇，没有灯的沙丘上空整条银河亮出来"),
    ("line6@放弃", "火又亮了", [F("#ffb561", .4), Pn(.04)], "几乎被风吹灭的烛火重新旺起来，照亮了他"),
    ("line7@真心", "一颗真心", [F("#e8432e", .3), Pn(.04)], "满街的灯暗下去，只剩那盏红鱼灯像心跳一样一下一下亮"),
    ("line10@决心", "红线缠满", [F("#ff6a3c", .35), Pn(.04)], "灯骨上缠满红线，火光一振，他把灯举过头顶"),
    ("bar29", "鱼灯活了", [F("#ffd6e2", .7), Pn(.08), Sh(10)], "鱼灯炸成一条巨大的光之锦鲤游过全城，满城灯树一瞬开成桃花"),
    ("line12@所有", "给出所有", [F("#ffd27a", .25), Pn(.03)], "鳞全给出去了，锦鲤只剩一副发光的灯骨和一苗火"),
    ("bar33", "星图", [F("#ffd27a", .26), Pn(.06)], "金线啪地把落下的光连成一张规整的星图"),
    ("line13@理性思索", "星图开花", [F("#ffb3c8", .3), Pn(.03)], "直线弯了、发芽，整张星图长成一枝开花的桃枝"),
    ("bar36", "星轨合拢", [F("#cfe0ff", .22), Pn(.03)], "星轨合拢成一圈圈同心圆，月亮落下，那苗火没变"),
    ("line16@放弃", "重新点着", [F("#ffb561", .45), Pn(.04)], "重新糊好的鱼灯点着了，满屋亮起来"),
    ("line17@真心", "还是那盏灯", [F("#e8432e", .3), Pn(.04)], "翻成浪的人海暗下去，还是那盏红鱼灯在跳"),
    ("bar45", "门闩滑开", [F("#ffb561", .3), Pn(.03)], "切回门里：门闩滑开，门开了一掌宽，光落在她身上"),
    ("bar46", "舞龙冲散", [Pn(.05), Sh(8)], "舞龙灯的队伍和鼓冲进巷子，金龙把两个人隔开"),
    ("line20@决心", "龙尾过去", [F("#ffd27a", .2), Pn(.03)], "龙尾过去，雨里两人隔着湿漉漉的巷子面对面"),
    ("bar50", "鱼龙共舞", [F("#ffd6e2", .7), Pn(.08), Sh(10)], "雨点变成花瓣，一鱼一龙腾空在天上缠绕，全城的灯离开屋檐跟着游"),
    ("line22@所有", "碰到了火", [F("#ffb561", .3), Pn(.03)], "他捧上只剩竹骨和火的灯，她的手碰到了那苗火"),
    ("line23@理性思索", "窗棂开花", [F("#ffb3c8", .3), Pn(.03)], "几何的窗棂弯成枝条、开出花，星图散成花瓣"),
    ("line24@没有看错", "点亮她的灯", [F("#ff9ebb", .45), Pn(.04)], "她那盏从没亮过的灯被他的火点亮了"),
    ("bar58", "日出", [F("#ff8a4a", .4), Pn(.05)], "红日从河面升起，满河荷花灯被映得通红"),
    ("bar62", "鲤鱼出水", [F("#ffffff", .3), Pn(.04)], "一条真鲤鱼跃出水面，打碎了倒影"),
    ("bar63", "鱼跃龙门", [F("#ffe0ea", .7), Pn(.08), Sh(10)], "粉白的锦鲤高高跃过院门，两扇门打开，花瓣如暴雨，两人跑出来"),
    ("bar66", "换了", [F("#ffe0ea", .3), Pn(.04)], "两只手在画面正中交换：鱼灯到了她手里，桃枝到了他手里"),
]
small = [
    ("bar4", "烟花", []), ("bar8", "桥那头", [Pn(.02)]), ("bar12", "朋友", [Pn(.02)]),
    ("line1@不是我本领", "灯歪了", [Pn(.015)]), ("line3@追随", "灯指着她", [Pn(.015)]), ("line5@不懂你", "流星", [Pn(.015)]),
    ("line8@选择权", "搁在栏杆上", [Pn(.015)]), ("line9@努力", "追着船跑", [Pn(.02)]),
    ("line11@困惑", "退一步", [Pn(.015)]), ("line12@我乐意", "第一片鳞", [Pn(.02)]), ("line13@脑细胞", "连线", [Pn(.015)]),
    ("line14@没有看错", "她转向火", [Pn(.02)]), ("bar37", "星轨散开", []),
    ("line15@不懂你", "金灯一盏盏灭", [Pn(.02)]), ("line18@选择权", "门外", [Pn(.02)]),
    ("line19@努力", "往回挤", [Pn(.02)]), ("bar48", "第一眼", [Pn(.02)]), ("bar49", "对望", []),
    ("line21@困惑", "灯群", [Pn(.015)]), ("line22@我乐意", "捧出去", [Pn(.02)]), ("bar54", "放掉星图", [Pn(.03)]),
    ("bar57", "并肩", [Pn(.03)]), ("line25@红", "通红", [Pn(.02)]), ("line26@桃花", "原来是桃树", [Pn(.02)]),
    ("line26@笑春风", "笑得直抖", [Pn(.02)]), ("line27@桃花", "倒影里的桃枝", [Pn(.02)]), ("line27@太主动", "挠头", [Pn(.02)]),
    ("line28@困惑", "跑出来", [Pn(.015)]), ("line29@给你", "手", [Pn(.03)]), ("line29@所有", "落花", [Pn(.02)]),
    ("bar67", "纸鸢", [Pn(.03)]), ("line30@理性思索", "放线", [Pn(.02)]),
    ("bar69.2", "夏", [F("#fff3a0", .16)]), ("bar69.4", "秋", [F("#ffb070", .16)]), ("bar70.2", "冬", [F("#ffffff", .18)]), ("bar70.3", "又是春", [F("#ffd6e2", .18)]),
    ("line31@没有看错", "第三盏灯", [Pn(.02)]), ("bar71", "吃茶", []), ("bar77", "灯灭", []),
]
C['moments'] = [{"at": a, "name": n, "big": True, "fx": fx, "what": w} for a, n, fx, w in big] + [{"at": a, "name": n, "fx": fx} for a, n, fx in small]
C['rules'] = [
    {"on": "bar", "fx": "punch", "amt": .018, "from": "bar9", "to": "bar28"},
    {"on": "bar", "fx": "punch", "amt": .03, "from": "bar30", "to": "bar36"},
    {"on": "bar", "fx": "punch", "amt": .018, "from": "bar38", "to": "bar49"},
    {"on": "bar", "fx": "punch", "amt": .03, "from": "bar51", "to": "bar58"},
    {"on": "bar", "fx": "punch", "amt": .022, "from": "bar59", "to": "bar62"},
    {"on": "bar", "fx": "punch", "amt": .03, "from": "bar64", "to": "bar71"},
    {"on": "bar", "fx": "punch", "amt": .012, "from": "bar72", "to": "bar77", "scale": False},
]
CAM = {
    'spark': {"from": {"zoom": 1.1}, "to": {"zoom": 1.0}, "ease": "out2"},
    'her': {"from": {"zoom": 1.0}, "to": {"zoom": 1.1, "x": -60}, "ease": "inOut2"},
    'poets': {"from": {"zoom": 1.09, "y": 30}, "to": {"zoom": 1.0, "y": 0}, "ease": "out2"},
    'friends': {"from": {"zoom": 1.0}, "to": {"zoom": 1.09, "x": -50}, "ease": "inOut2"},
    'wind': {"from": {"zoom": 1.0}, "to": {"zoom": 1.1, "y": 24}, "ease": "inOut2"},
    'choice': {"from": {"zoom": 1.0}, "to": {"zoom": 1.1}, "ease": "inOut2"},
    'charts': {"from": {"zoom": 1.0}, "to": {"zoom": 1.08}, "ease": "inOut2"},
    'end': {"from": {"zoom": 1.0}, "to": {"zoom": 1.06}, "ease": "inOut2"},
    'gifts': {"from": {"zoom": 1.07}, "to": {"zoom": 1.0}, "ease": "out2"},
    'rebuild': {"from": {"zoom": 1.0}, "to": {"zoom": 1.08}, "ease": "inOut2"},
}
for sh in C['shots']:
    sc = sh['scene']
    if sc == 'puzzled': sh['params'] = {"bloom": .3}
    if sc == 'trails': sh['cam'] = {"from": {"zoom": 1}, "to": {"zoom": 1.26, "y": -70}, "ease": "inOut3"}
    if sc == 'tea': sh['params'] = {"bloom": .4}
    if sc == 'leap': sh['in'] = 'cut'
    # 偏静的镜头给一点缓推，别让画面停住
    if sc in CAM and not (sc == 'crowdsea'): sh['cam'] = CAM[sc]
    if sc == 'her': sh['inDur'] = 1
    if sc == 'gifts': sh['in'] = 'cut'; sh.pop('inDur', None)   # 一年过去：镜头里自己暗下去再亮起来
    if sc == 'tea': sh['inDur'] = 1
json.dump(C, io.open(root / 'cues.json', 'w', encoding='utf8', newline='\n'), ensure_ascii=False, indent=1)
print('moments', len(C['moments']), 'big', sum(1 for m in C['moments'] if m.get('big')))
