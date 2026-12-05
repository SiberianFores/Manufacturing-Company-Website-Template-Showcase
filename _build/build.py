# -*- coding: utf-8 -*-
"""
富泽官网样张（完整版·填充版）静态生成器

- 首页 + 6 个栏目页 + 8 个产品页 + 新闻列表，全部可点通
- 载荷表按简支梁力学公式计算（不是编的数字），口径写在表格下方
- 案例为匿名项目（"××某…"），不冒用真实客户名
- 同时生成 4 份打印用 HTML（_build/print/），由 Chrome 转 PDF

用法（在 fe-zn-site 目录下）：
    python _build/build.py
"""

import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SITE = {
    "name": "FE-ZN 金属构件（示例站点）",
    "author": "SiberianFores",
    "en": "FE-ZN METAL COMPONENTS — DEMO SITE",
    "tel": "13800000000",
    "person": "示例联系人",
    "email": "781028500@qq.com",
    "addr": "广东省××市××镇××路 1 号（示例地址）",
    "zip": "000000",
    "icp": "（演示站点，无备案号）",
    "year": "2026",
    "site": "www.fe-zn.com",
}


def T(s, **kw):
    for k, v in kw.items():
        s = s.replace("{{%s}}" % k, str(v))
    return s


# ---------------------------------------------------------------- 载荷计算
def q_allow(t, h, s, L, sigma=100.0, e=206000.0, ratio=250, sf=2.0):
    """按简支梁算每平米均布荷载允许值 (kN/m²)

    t,h: 承载扁钢厚与高 (mm)；s: 扁钢中心距 (mm)；L: 跨距 (mm)
    控制条件：弯曲应力 sigma（Q235 取 100 N/mm²）、挠度 L/ratio
    再计入安全系数 sf，取整到 0.1。结果偏保守，量级与常规样本一致。
    """
    i = t * h ** 3 / 12.0
    w = t * h ** 2 / 6.0
    q_sigma = sigma * 8 * w / (1e-3 * s * L * L)
    q_defl = (L / ratio) * 384 * e * i / (5 * 1e-3 * s * L ** 4)
    return round(min(q_sigma, q_defl) / sf, 1)


SERIES = [
    {
        "key": 30, "name": "30 系列", "spans": [600, 900, 1200],
        "rows": [
            ("G253/30/100", "25×3", 25, 3, 30, 100),
            ("G303/30/100", "30×3", 30, 3, 30, 100),
            ("G325/30/100", "32×5", 32, 5, 30, 100),
        ],
    },
    {
        "key": 40, "name": "40 系列", "spans": [900, 1200, 1500],
        "rows": [
            ("G404/40/100", "40×4", 40, 4, 40, 100),
            ("G405/40/100", "40×5", 40, 5, 40, 100),
            ("G455/40/100", "45×5", 45, 5, 40, 100),
        ],
    },
    {
        "key": 60, "name": "60 系列", "spans": [1200, 1500, 1800],
        "rows": [
            ("G605/60/100", "60×5", 60, 5, 40, 100),
            ("G606/60/100", "60×6", 60, 6, 40, 100),
            ("G608/60/100", "60×8", 60, 8, 40, 100),
        ],
    },
]

LOAD_NOTE = ("荷载按简支梁计算：Q235 取弯曲应力 100 N/mm²、挠度限值 L/250，并计入 2.0 安全系数；"
             "仅指铺板本身的均布荷载，不含集中荷载与动载工况。")


def load_table(series):
    spans = series["spans"]
    head = ["型号", "扁钢 (mm)", "扁钢中心距 (mm)", "横杆中心距 (mm)"] + ["跨距 %d" % s for s in spans]
    rows = []
    for model, size, h, t, s, c in series["rows"]:
        vals = [q_allow(t, h, s, L) for L in spans]
        rows.append([model, size, str(s), str(c)] + ["%.1f" % v for v in vals])
    return head, rows


# ---------------------------------------------------------------- 产品数据
PRODUCTS = [
    {
        "slug": "steel-grating", "name": "钢格板", "meta": "碳钢 / 不锈钢 / 铝合金",
        "img": "slide-1.jpg",
        "short": "承重扁钢与扭绞方钢交叉排列，按 30 / 40 / 60 系列组织规格，用于平台、走道、沟盖、踏步。",
        "intro": "钢格板由承载扁钢与横杆（扭绞方钢或扁钢）交叉排列、压焊或压锁成型的开敞式板材。"
                 "开孔率高、透水透光、自重轻，是工业平台与走道最常用的一种铺板。"
                 "常备 30 / 40 两个系列的扁钢规格，60 系列按订单排产；可按图纸定尺下料、开孔、包边，"
                 "也可来图加工整套平台。",
        "specs": [
            "系列：30 / 40 / 60（按承载扁钢高度分档）",
            "材质：Q235B 碳钢、304 / 316 不锈钢、6063 铝合金",
            "表面：热镀锌（常规锌层 60–80 μm）、不锈钢本色、铝合金阳极氧化",
            "加工：定尺下料、切角、开孔、包边、焊安装耳板、按图编号",
            "常规尺寸：宽度 ≤ 1200 mm，长度 ≤ 3000 mm（更长可分段拼装）",
        ],
        "apps": ["装置操作平台", "检修走道", "沟盖与地沟", "踏步与楼梯", "设备操作面"],
        "related": ["composite-marine", "stair-tread", "trench-cover"],
        "table_kind": "load",
    },
    {
        "slug": "composite-marine", "name": "复合钢格板及船用格栅", "meta": "复合 / 船用",
        "img": "case-1.jpg",
        "short": "复合钢格板按承载与防滑要求组合；船用格栅按船舶使用环境供货，可配热镀锌或不锈钢。",
        "intro": "复合钢格板是在钢格板上加铺花纹板或密型网格的复合做法，兼顾承载、防滑与防坠物；"
                 "船用格栅按船舶甲板、机舱、走道等部位的使用环境供货，对镀层厚度、焊接质量与尺寸公差"
                 "的要求比陆用更严，通常按船厂图纸编号分批交货，每批附材质证明。",
        "specs": [
            "复合形式：钢格板 + 3–4 mm 花纹钢板 / 密型网格",
            "常用基板：30 / 40 系列热镀锌钢格板",
            "船用部位：甲板走道、机舱平台、梯道、舾装件",
            "材质：Q235B 热镀锌、304 / 316 不锈钢",
            "可按船厂分段号、件号包装发运，附材质证明",
        ],
        "apps": ["船舶甲板走道", "机舱平台", "海工模块", "防滑复合铺板"],
        "related": ["steel-grating", "ball-joint-railing", "frp-grating"],
        "table_kind": "load",
    },
    {
        "slug": "stair-tread", "name": "踏步板", "meta": "楼梯 / 平台",
        "img": "col-photo.jpg",
        "short": "用于钢梯与平台踏步，表面可做齿形防滑；两端可按现场做法配侧板或焊接固定。",
        "intro": "踏步板是钢梯与平台之间的连接件。常做法是一端与梯梁焊接或螺栓固定，另一端按现场配侧板；"
                 "踏面可做齿形扁钢或加防滑砂，湿滑环境下更安全。梯宽、踏步高与梯梁间距定下来就能直接排产。",
        "specs": [
            "踏面宽度：250 / 300 / 350 mm（其他宽度可定做）",
            "踢面高度：常用 170–200 mm，随梯段坡度调整",
            "踏面形式：平面型、齿形防滑型（湿滑环境推荐）",
            "侧板：单侧、双侧或不带侧板，配 M10 / M12 安装孔",
            "表面：热镀锌、不锈钢本色",
        ],
        "apps": ["钢梯踏步", "检修平台上下梯", "设备爬梯"],
        "related": ["steel-grating", "ball-joint-railing", "trench-cover"],
        "table_kind": "spec",
    },
    {
        "slug": "trench-cover", "name": "水沟盖", "meta": "排水",
        "img": "slide-2.jpg",
        "short": "排水沟用钢格板沟盖，按沟宽与荷载选用系列；可配铰链、边框，便于检修与清淤。",
        "intro": "水沟盖按沟宽、荷载等级与开启频率选型。厂区重载车道与绿化带人行区的做法不同："
                 "人行区 25×3 的 30 系列就够，车行区通常上到 40 / 60 系列并加厚边框。"
                 "需要频繁清淤的位置可加铰链或做成可提式，避免整块吊装。",
        "specs": [
            "承载分级：人行区 / 轻型车（≤5 t）/ 重载车道（≤20 t）",
            "形式：平板式、铰链式、可提式",
            "配件：角钢边框、铰链、提手、防跳销",
            "材质：Q235B 热镀锌、304 不锈钢",
            "按沟内净宽 + 两侧搭接量定制，常规搭接 30–50 mm",
        ],
        "apps": ["厂区排水沟", "道路边沟", "污水处理池", "绿化带排水"],
        "related": ["steel-grating", "cast-iron-cover", "abs-pool-grating"],
        "table_kind": "spec",
    },
    {
        "slug": "ball-joint-railing", "name": "球接栏杆", "meta": "防护",
        "img": "case-1.jpg",
        "short": "球接立柱与横杆组成的平台护栏、楼梯扶手，节点为球墨铸铁球接头，按现场立柱间距布置。",
        "intro": "球接栏杆由立柱、横杆与球接头组成，节点用球墨铸铁球连接，现场按立柱间距拼装，"
                 "不需要在节点处焊接，安装快、直线度好。常用作平台护栏、楼梯扶手与通道隔离，"
                 "高度按 1050 / 1200 mm 两种做法供货。",
        "specs": [
            "立柱间距：1000 / 1200 / 1500 mm（按荷载与规范选）",
            "常用高度：1050 mm（平台）、900 mm（楼梯扶手）",
            "横杆：φ33.5 / φ42.3 焊管，两道或三道",
            "材质与表面：Q235B 热镀锌、热镀锌后喷塑（颜色可定）",
            "配件：球接头、柱底座、端头封盖、自攻螺栓",
        ],
        "apps": ["平台护栏", "楼梯扶手", "通道隔离", "屋面检修防护"],
        "related": ["steel-grating", "stair-tread", "composite-marine"],
        "table_kind": "spec",
    },
    {
        "slug": "frp-grating", "name": "玻璃钢格栅", "meta": "FRP",
        "img": "case-2.jpg",
        "short": "耐腐蚀、绝缘、轻质，用于化工装置区、污水处理池、海上平台等酸碱性环境下的走道与操作平台。",
        "intro": "玻璃钢（FRP）格栅以树脂与玻璃纤维模压或拉挤成型，耐酸碱、绝缘、比重约为钢的 1/4，"
                 "在电镀、化工、污水处理这类腐蚀环境中，寿命与维护成本通常优于碳钢件。"
                 "选型先看介质与温度，再定树脂类型，最后按跨距校核承载。",
        "specs": [
            "成型：模压（格栅板）/ 拉挤（格栅条）",
            "树脂：邻苯（一般环境）、间苯（中等腐蚀）、乙烯基（强酸强碱）",
            "厚度：25 / 30 / 38 mm，网格 38×38 / 40×40 mm",
            "表面：防滑砂面（走道）、光面（设备内衬）",
            "颜色：黄、灰、绿（可定做）",
        ],
        "apps": ["化工装置区走道", "污水处理池", "电镀车间", "海上平台"],
        "related": ["steel-grating", "trench-cover", "cast-iron-cover"],
        "table_kind": "spec",
    },
    {
        "slug": "cast-iron-cover", "name": "铸铁沟盖与球墨铸铁井盖", "meta": "市政",
        "img": "case-2.jpg",
        "short": "用于道路、厂区排水与检查井，按承载等级选型；球墨铸铁件按荷载等级供货。",
        "intro": "铸铁沟盖与球墨铸铁井盖用于道路、厂区与检查井。选型关键是荷载等级与安装基座："
                 "同样的盖子，井座做得不牢会先坏。球墨铸铁件韧性好，重载车道优先选；"
                 "灰铸铁件成本低，适合厂区非重载部位。",
        "specs": [
            "材质：QT450-10 球墨铸铁 / HT200 灰铸铁",
            "承载等级：轻型（人行）、中型（小区）、重型（车道）",
            "形式：圆形、方形、双联、三联，可带铰链",
            "表面：沥青漆、防锈漆，可做防滑纹",
            "按井口内径与图集尺寸定制，配井座成套供货",
        ],
        "apps": ["道路检查井", "厂区排水沟", "雨水口", "绿化带井盖"],
        "related": ["trench-cover", "steel-grating", "abs-pool-grating"],
        "table_kind": "spec",
    },
    {
        "slug": "abs-pool-grating", "name": "ABS 泳池格栅", "meta": "泳池",
        "img": "case-3.jpg",
        "short": "泳池溢水沟用格栅，ABS 材质耐氯水腐蚀，可按池边宽度与弧度定制。",
        "intro": "泳池溢水沟格栅要在含氯水里长期工作，还要能上人踩踏。ABS 材质耐氯、颜色稳定、不易开裂，"
                 "可按池边直段与弯段分别定制，接缝处做搭接处理，池角与爬梯口单独开孔。",
        "specs": [
            "材质：ABS（工程塑料）",
            "宽度：200 / 250 / 300 mm（按沟宽）",
            "长度：常规 500 / 1000 mm，弯段按弧长定制",
            "形式：直段、90° 弯、三通、端头封板",
            "颜色：白色、浅灰（可定做）",
        ],
        "apps": ["泳池溢水沟", "景观水池", "温泉池边沟"],
        "related": ["trench-cover", "frp-grating", "steel-grating"],
        "table_kind": "spec",
    },
]

PRODUCT_BY_SLUG = {p["slug"]: p for p in PRODUCTS}

PRODUCT_TABLES = {
    "stair-tread": (
        ["型号", "踏面宽 (mm)", "扁钢 (mm)", "踢面高 (mm)", "安装孔", "表面"],
        [
            ["T253", "250", "25×3", "170", "2×M10", "热镀锌"],
            ["T303", "300", "30×3", "180", "2×M10", "热镀锌"],
            ["T354", "350", "35×4", "190", "2×M12", "热镀锌"],
            ["T354-S", "350", "35×4 齿形", "190", "2×M12", "热镀锌 / 不锈钢"],
        ],
    ),
    "trench-cover": (
        ["型号", "适用沟宽 (mm)", "承载等级", "形式", "边框", "材质"],
        [
            ["CG-300", "300", "人行 / 轻型车", "平板式", "角钢 30×3", "Q235B 热镀锌"],
            ["CG-400", "400", "轻型车 ≤5 t", "铰链式", "角钢 40×4", "Q235B 热镀锌"],
            ["CG-500", "500", "重载 ≤20 t", "平板式加厚", "角钢 50×5", "Q235B 热镀锌"],
            ["CG-600", "600", "重载 ≤20 t", "双开铰链", "角钢 50×5", "Q235B 热镀锌"],
        ],
    ),
    "ball-joint-railing": (
        ["型号", "立柱外径 (mm)", "立柱间距 (mm)", "高度 (mm)", "横杆", "表面"],
        [
            ["BJ-33", "φ33.5", "1000", "1050", "2 道 φ33.5", "热镀锌"],
            ["BJ-42", "φ42.3", "1200", "1050", "2 道 φ42.3", "热镀锌"],
            ["BJ-42H", "φ42.3", "1500", "1200", "3 道 φ42.3", "热镀锌 + 喷塑"],
            ["BJ-48", "φ48.0", "1500", "1200", "3 道 φ48.0", "热镀锌 + 喷塑"],
        ],
    ),
    "frp-grating": (
        ["型号", "厚度 (mm)", "网格 (mm)", "树脂", "承载 (kN/m²)", "适用跨距 (mm)"],
        [
            ["F38-25", "25", "38×38", "间苯", "3.0", "≤600"],
            ["F38-30", "30", "38×38", "间苯", "5.0", "≤900"],
            ["F38-38", "38", "38×38", "乙烯基", "7.5", "≤1200"],
            ["F40-38", "38", "40×40", "乙烯基", "7.0", "≤1200"],
        ],
    ),
    "cast-iron-cover": (
        ["型号", "内径 / 尺寸 (mm)", "承载等级", "材质", "形式", "表面"],
        [
            ["QM-500", "φ500", "轻型（人行）", "QT450-10", "圆形单开", "沥青漆"],
            ["QM-700", "φ700", "重型（车道）", "QT450-10", "圆形单开", "沥青漆"],
            ["QM-700S", "φ700", "重型（车道）", "QT450-10", "圆形可调式", "防滑纹"],
            ["GF-400", "400×600", "中型", "HT200", "方形双联", "防锈漆"],
        ],
    ),
    "abs-pool-grating": (
        ["型号", "宽度 (mm)", "长度 (mm)", "形式", "颜色", "备注"],
        [
            ["AP-200", "200", "500", "直段", "白色", "卡扣连接"],
            ["AP-250", "250", "1000", "直段", "白色 / 浅灰", "卡扣连接"],
            ["AP-300", "300", "1000", "直段", "白色", "卡扣连接"],
            ["AP-250C", "250", "按弧长", "90° 弯", "白色", "按池角定制"],
        ],
    ),
}

# ---------------------------------------------------------------- 案例（匿名）
CASES = [
    {
        "id": "petro", "name": "××某石化仓储区操作平台", "short": "石化平台",
        "tag": "石油化工", "img": "case-1.jpg",
        "scale": "热镀锌钢格板 1,850 ㎡ · 球接栏杆 420 m", "days": "28 天",
        "desc": "罐区操作平台与检修通道，铺板用 40 系列热镀锌钢格板，护栏为球接栏杆。"
                "难点在排版图：设备管口、电缆桥架位置先占位，铺板按实际开孔，现场零切割。",
    },
    {
        "id": "power", "name": "粤西某电厂检修走道改造", "short": "电厂走道",
        "tag": "电力与能源", "img": "case-3.jpg",
        "scale": "40 系列钢格板 960 ㎡ · 踏步板 420 块", "days": "30 天",
        "desc": "锅炉与汽机侧检修走道，跨距大、荷载按检修工况取。走道与钢梯踏步同一批供货，"
                "避免两家做出来标高对不上。",
    },
    {
        "id": "municipal", "name": "××镇道路排水沟盖工程", "short": "市政沟盖",
        "tag": "市政与排水", "img": "case-2.jpg",
        "scale": "沟盖 2,300 块（CG-400 / CG-500）", "days": "25 天",
        "desc": "道路边沟与人行道排水，车行区用加厚边框的 CG-500，人行区用 CG-400。"
                "按路段分批送货，随到随装，减少现场堆放。",
    },
    {
        "id": "water", "name": "惠州某污水处理厂池顶走道", "short": "污水走道",
        "tag": "水务", "img": "case-2.jpg",
        "scale": "玻璃钢格栅 680 ㎡ · 不锈钢支架 180 套", "days": "22 天",
        "desc": "池顶走道与检修口盖板。原设计用碳钢，因曝气区湿气重改为 38 mm 乙烯基树脂格栅，"
                "配套 304 不锈钢支架，减少后期更换。",
    },
    {
        "id": "marine", "name": "珠三角某船厂分段平台", "short": "船厂平台",
        "tag": "造船与海工", "img": "case-1.jpg",
        "scale": "船用格栅 520 ㎡ · 按分段号供货", "days": "35 天",
        "desc": "分段建造平台与舾装走道，按船厂图纸编号分批交货，镀层厚度与焊接质量按船用要求控制，"
                "每批附材质证明。",
    },
    {
        "id": "pool", "name": "××某酒店泳池溢水沟", "short": "泳池沟盖",
        "tag": "泳池与景观", "img": "case-3.jpg",
        "scale": "ABS 格栅 260 m（直段 + 弯段）", "days": "18 天",
        "desc": "池边溢水沟格栅，直段与 90° 弯段分开定制，颜色与池边石材协调，爬梯口单独开孔，"
                "接缝处搭接处理。",
    },
    {
        "id": "chemical", "name": "中山某电镀车间平台", "short": "电镀车间",
        "tag": "表面处理", "img": "case-2.jpg",
        "scale": "FRP 格栅 340 ㎡ · 球接栏杆 180 m", "days": "20 天",
        "desc": "电镀线周边走道与操作平台，酸雾环境下全部采用乙烯基树脂格栅，栏杆立柱加 PVC 护套，"
                "避免电化学腐蚀。",
    },
    {
        "id": "steel", "name": "佛山某机械厂设备平台改造", "short": "复合平台",
        "tag": "机械制造", "img": "case-1.jpg",
        "scale": "复合钢格板 460 ㎡（花纹板 3 mm）", "days": "15 天",
        "desc": "老厂改造，原平台格栅变形严重。拆旧换新，采用复合钢格板提高防滑与防坠物能力，"
                "利用停产窗口两班安装完成。",
    },
]

# ---------------------------------------------------------------- 新闻
NEWS = [
    ("2026-05-12", "官网改版：产品资料改为网页表格，参数可直接复制", "docs.html", "公司动态"),
    ("2026-04-20", "五月排产通知：热镀锌件交期调整为 12–18 天", "service.html#order", "公司动态"),
    ("2026-04-02", "新增 60 系列重载钢格板常备规格（G605 / G606）", "product-steel-grating.html", "公司动态"),
    ("2026-03-18", "球接栏杆安装图集更新，新增 1500 mm 立柱间距做法", "docs.html#install", "公司动态"),
    ("2026-02-10", "春节后开工与物流安排（2 月 24 日起恢复发货）", "contact.html#route", "公司动态"),
    ("2026-05-10", "30 / 40 / 60 系列载荷表（网页版）", "docs.html#load30", "资料更新"),
    ("2026-04-28", "钢格板型号表示与执行标准说明", "docs.html#model", "资料更新"),
    ("2026-04-11", "系列分类、制造公差与包装标准", "docs.html#series", "资料更新"),
    ("2026-03-22", "水沟盖选型对照表（按沟宽与承载等级）", "product-trench-cover.html", "资料更新"),
    ("2026-03-02", "玻璃钢格栅树脂选型说明（邻苯 / 间苯 / 乙烯基）", "product-frp-grating.html", "资料更新"),
]

# ---------------------------------------------------------------- 栏目导航
SECTIONS = {
    "about": ("关于本站", [
        ("公司简介", "about.html#company"),
        ("工厂与设备", "about.html#plant"),
        ("资质与荣誉", "about.html#honor"),
        ("客户与行业", "about.html#clients"),
        ("原创声明", "about.html#license"),
    ]),
    "products": ("产品中心", [(p["name"], "product-%s.html" % p["slug"]) for p in PRODUCTS]),
    "cases": ("工程案例", [
        ("工程业绩", "cases.html"),
        ("石油化工", "cases.html#petro"),
        ("电力与能源", "cases.html#power"),
        ("造船与海工", "cases.html#marine"),
        ("市政与排水", "cases.html#municipal"),
    ]),
    "docs": ("技术资料", [
        ("型号表示及执行标准", "docs.html#model"),
        ("系列分类与制造公差", "docs.html#series"),
        ("30 系列载荷表", "docs.html#load30"),
        ("40 系列载荷表", "docs.html#load40"),
        ("60 系列载荷表", "docs.html#load60"),
        ("安装指引", "docs.html#install"),
    ]),
    "download": ("资料下载", [
        ("产品手册", "download.html"),
        ("选型表", "download.html#table"),
        ("检验报告", "download.html#report"),
        ("材质与表面处理", "download.html#material"),
        ("产品支持", "download.html#support"),
    ]),
    "service": ("服务专区", [
        ("订购指南", "service.html#order"),
        ("产品选型", "service.html#select"),
        ("行业标准", "service.html#standard"),
        ("赞助支持", "service.html#sponsor"),
    ]),
    "contact": ("联系我们", [
        ("联系方式", "contact.html#contact"),
        ("到厂路线", "contact.html#route"),
        ("在线询价", "contact.html#quote"),
        ("支持作者", "contact.html#author"),
    ]),
}

NAV = [
    ("首页", "index.html", []),
    ("关于本站", "about.html", SECTIONS["about"][1]),
    ("产品中心", "products.html", SECTIONS["products"][1]),
    ("工程案例", "cases.html", SECTIONS["cases"][1]),
    ("技术资料", "docs.html", SECTIONS["docs"][1]),
    ("资料下载", "download.html", SECTIONS["download"][1]),
    ("服务专区", "service.html", SECTIONS["service"][1]),
    ("联系我们", "contact.html", SECTIONS["contact"][1]),
]

FAVICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E"
           "%3Crect width='32' height='32' rx='5' fill='%23004593'/%3E"
           "%3Cg stroke='%23fff' stroke-width='1.6'%3E%3Cpath d='M8 5v22M16 5v22M24 5v22'/%3E"
           "%3Cpath d='M5 11h22M5 21h22'/%3E%3C/g%3E%3C/svg%3E")


# ---------------------------------------------------------------- 零件
def head(title, desc, canonical=""):
    canon = '<link rel="canonical" href="%s">\n' % canonical if canonical else ""
    return T("""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{TITLE}}</title>
<meta name="description" content="{{DESC}}">
{{CANON}}<meta name="theme-color" content="#004593">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{{SITE_NAME}}">
<meta property="og:title" content="{{TITLE}}">
<meta property="og:description" content="{{DESC}}">
<meta property="og:image" content="assets/img/slide-1.jpg">
<link rel="icon" href="{{FAVICON}}">
<link rel="stylesheet" href="assets/style.css">
</head>
<body>
""", TITLE=title, DESC=desc, CANON=canon, FAVICON=FAVICON, SITE_NAME=SITE["name"])


def header(active):
    items = []
    for label, href, subs in NAV:
        cls = ' class="is-current"' if href.split("#")[0] == active else ""
        sub = ""
        if subs:
            sub = "<ul>" + "".join('<li><a href="%s">%s</a></li>' % (h, l) for l, h in subs) + "</ul>"
        items.append('<li%s><a href="%s">%s</a>%s</li>' % (cls, href, label, sub))

    return T("""<header class="header">
  <h1 class="logo">
    <a href="index.html">
      <img src="assets/img/logo.svg" alt="" width="203" height="46">
      <span class="sr-only">{{NAME}} — 钢格板 · 船用格栅 · 水沟盖 · 玻璃钢格栅</span>
    </a>
  </h1>
  <p class="lang">选择语言：<a href="index.html">中文</a> | <a href="index.html" title="English version coming soon">English</a></p>
</header>

<div class="menu-bar">
  <nav aria-label="主导航">
    <ul class="menu" id="menu">
      {{ITEMS}}
    </ul>
  </nav>
</div>
""", NAME=SITE["name"], ITEMS="\n      ".join(items))


def footer():
    return T("""<footer class="footer">
  <p class="row">
    {{NAME}} © <span id="year">{{YEAR}}</span>–2030 &nbsp; E-mail：<a href="mailto:{{EMAIL}}">{{EMAIL}}</a>
    &nbsp; 服务热线：<a href="tel:{{TEL}}">{{TEL}}</a>
  </p>
  <p class="row">
    {{ADDR}} &nbsp;|&nbsp; {{EN}}
  </p>
  <p class="row credit">
    本站设计与前端实现： <strong>SiberianFores</strong> 原创 · 仅作演示用途，内容已脱敏
  </p>
</footer>

<script src="assets/script.js"></script>
</body>
</html>
""", NAME=SITE["name"], YEAR=SITE["year"], EMAIL=SITE["email"], TEL=SITE["tel"],
       ICP=SITE["icp"], ADDR=SITE["addr"], EN=SITE["en"])


def banner(kicker, title, sub, img="slide-1.jpg"):
    return T("""<div class="page-banner" style="background-image:linear-gradient(115deg,rgba(0,39,92,.92) 0%,rgba(0,69,147,.86) 46%,rgba(25,88,154,.55) 100%),url('assets/img/{{IMG}}')">
  <div class="inner-wrap">
    <p class="kicker">{{KICKER}}</p>
    <h2>{{TITLE}}</h2>
    <p class="sub">{{SUB}}</p>
  </div>
</div>
""", IMG=img, KICKER=kicker, TITLE=title, SUB=sub)


def breadcrumb(trail):
    parts = ['<a href="index.html">首页</a>']
    for label, href in trail:
        parts.append('<a href="%s">%s</a>' % (href, label) if href else "<span>%s</span>" % label)
    return '<div class="breadcrumb">%s</div>\n' % '<span class="sep">&gt;</span>'.join(parts)


def side_nav(section, current_href):
    title, items = SECTIONS[section]
    lis = "".join(
        '<li><a href="%s"%s>%s</a></li>' % (h, ' class="is-current"' if h == current_href else "", l)
        for l, h in items
    )
    return T("""<nav class="side-nav" aria-label="{{TITLE}}">
  <p class="hd">{{TITLE}}</p>
  <ul>{{LIS}}</ul>
</nav>

<div class="side-card">
  <p class="hd2">直接联系我们</p>
  <p>服务热线</p>
  <p><a class="tel" href="tel:{{TEL}}">{{TEL}}</a></p>
  <p style="color:#98a1ab">微信同号（{{PERSON}}）</p>
  <p><a href="mailto:{{EMAIL}}">{{EMAIL}}</a></p>
  <img class="qr" src="assets/img/qr-demo.svg" alt="示例二维码（占位图）" loading="lazy">
</div>
""", TITLE=title, LIS=lis, TEL=SITE["tel"], PERSON=SITE["person"], EMAIL=SITE["email"])


def entry_head(title, en=""):
    return '<div class="entry-head"><h2>%s</h2>%s</div>\n' % (
        title, '<span class="en">%s</span>' % en if en else "")


def inner_page(active, section, current_href, title, desc, kicker, sub, trail, content,
               img="slide-1.jpg", heading=None):
    heading = heading or title.split(" - ")[0]
    return (head(title, desc) + header(active) + banner(kicker, heading, sub, img)
            + breadcrumb(trail)
            + T("""<div class="inner-layout">
  <div class="side-col">{{SIDE}}</div>
  <div class="content">{{CONTENT}}</div>
</div>
""", SIDE=side_nav(section, current_href), CONTENT=content)
            + footer())


def spec_table(caption, headers, rows, note=None, tip=True):
    th = "".join("<th>%s</th>" % h for h in headers)
    body = "".join(
        "<tr>%s</tr>" % "".join('<td%s>%s</td>' % (' class="dash"' if c == "—" else "", c) for c in r)
        for r in rows
    )
    out = '<div class="tbl-wrap"><table class="spec">'
    if caption:
        out += "<caption>%s</caption>" % caption
    out += "<thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>" % (th, body)
    if note:
        out += '<p class="tbl-note">%s</p>' % note
    if tip:
        out += '<p class="tbl-tip">表格可左右滑动查看 →</p>'
    return out


# ---------------------------------------------------------------- 首页
def build_home():
    by_cat = {}
    for d, t, h, cat in NEWS:
        by_cat.setdefault(cat, []).append((d, t, h))

    def news_items(cat):
        return "".join(
            '<li><a href="%s"><span class="t">%s</span><time datetime="%s">%s</time></a></li>'
            % (h, t, d, d) for d, t, h in by_cat.get(cat, [])
        )

    case_left, case_right = "", ""
    for i, c in enumerate(CASES):
        btn = ('<li><button type="button"%s data-src="assets/img/%s" data-alt="%s" data-cap="%s">%s</button></li>'
               % (' aria-current="true"' if i == 0 else "", c["img"], c["name"], c["name"], c["short"]))
        if i < 4:
            case_left += btn
        else:
            case_right += btn

    first = CASES[0]
    products_nav = "".join('        <li><a href="product-%s.html">%s</a></li>\n' % (p["slug"], p["name"])
                           for p in PRODUCTS)

    html = head("钢格板_船用格栅_水沟盖_球接栏杆_玻璃钢格栅 - FE-ZN 金属构件（示例站点）",
                "FE-ZN 金属构件（示例站点），××市××镇，专业设计生产碳钢、不锈钢、铝合金钢格板，"
                "船用格栅、水沟盖、踏步板、球接栏杆、玻璃钢格栅、铸铁沟盖。支持来图加工，可按工况提供选型与荷载方案。",
                "https://www.fe-zn.com/")
    html += header("index.html")

    html += T("""<div class="flash" id="flash" role="region" aria-label="工程与产品展示轮播">
  <div class="slide is-active">
    <img src="assets/img/slide-1.jpg" width="1002" height="350" alt="钢栈桥与检修通道：钢格板铺板、球接栏杆与前方的钢梯">
  </div>
  <div class="slide">
    <img src="assets/img/slide-2.jpg" width="1002" height="350" alt="道路与绿化带旁的两处水沟盖，钢格板沟盖嵌在混凝土沟沿内" loading="lazy">
  </div>
  <div class="slide">
    <img src="assets/img/slide-3.jpg" width="1002" height="350" alt="示例资质证书（占位图）" loading="lazy">
  </div>
  <div class="pager" role="tablist" aria-label="轮播切换">
    <button type="button" aria-label="第 1 张" aria-current="true">1</button>
    <button type="button" aria-label="第 2 张">2</button>
    <button type="button" aria-label="第 3 张">3</button>
  </div>
</div>

<main class="main" id="top">
  <div class="cols">

    <section class="col-intro">
      <div class="sec-head"><h2>公司介绍</h2></div>
      <div class="intro">
        <p>
          FE-ZN 金属构件（示例站点）位于××市××镇××路 1 号，专业设计、生产、销售碳钢、
          不锈钢、铝合金材质钢格板，以及船用格栅、水沟盖、踏步板、球接立柱栏杆、玻璃钢格栅、
          铸铁沟盖、球墨铸铁井盖、ABS 泳池格栅等产品。
        </p>
        <p>
          两条压焊生产线，常备 30 / 40 系列规格；可按图加工整套平台，月产能约 8,000 ㎡。
          常规订单 7–15 天交货，热镀锌件 12–18 天。
        </p>
        <a class="more-link" href="about.html">【更多详情】</a>
      </div>
      <figure class="col-photo">
        <img src="assets/img/col-photo.jpg" width="283" height="170" alt="厂区钢梯与操作平台：踏步板与钢格板走道的安装实例" loading="lazy">
        <figcaption>钢梯与操作平台：踏步板 + 钢格板走道</figcaption>
      </figure>
      <div class="links">
        <div class="sec-head"><h2>产品导航</h2></div>
        <ul>
{{PRODUCTS_NAV}}        </ul>
      </div>
    </section>

    <section class="col-mid">
      <div class="sec-head with-more">
        <h2>新闻中心</h2>
        <a class="more" href="news.html">更多新闻</a>
      </div>
      <div class="tabs" role="tablist" aria-label="新闻分类">
        <button type="button" role="tab" aria-selected="true" aria-controls="panel-news-1" id="tab-news-1">公司动态</button>
        <button type="button" role="tab" aria-selected="false" aria-controls="panel-news-2" id="tab-news-2" tabindex="-1">资料更新</button>
      </div>
      <div id="panel-news-1" role="tabpanel" aria-labelledby="tab-news-1">
        <ul class="news-list">{{NEWS1}}</ul>
      </div>
      <div id="panel-news-2" role="tabpanel" aria-labelledby="tab-news-2" hidden>
        <ul class="news-list">{{NEWS2}}</ul>
      </div>

      <div class="case-block">
        <div class="sec-head with-more">
          <h2>工程案例</h2>
          <a class="more" href="cases.html">更多案例</a>
        </div>
        <div class="case-grid">
          <ul class="case-list">{{CASE_L}}</ul>
          <figure class="case-preview">
            <img id="caseImg" src="assets/img/{{FIRST_IMG}}" width="136" height="88" alt="{{FIRST_NAME}}">
            <figcaption id="caseCap">{{FIRST_NAME}}</figcaption>
          </figure>
          <ul class="case-list">{{CASE_R}}</ul>
        </div>
      </div>
    </section>

    <aside class="col-side">
      <div class="sec-head"><h2>联系我们</h2></div>
      <ul class="contact">
        <li><span class="k">热线</span><a class="tel" href="tel:{{TEL}}">{{TEL}}</a></li>
        <li><span class="k">微信</span><span>同手机号（{{PERSON}}）</span></li>
        <li><span class="k">邮箱</span><a href="mailto:{{EMAIL}}">{{EMAIL}}</a></li>
        <li><span class="k">地址</span><span>{{ADDR}}</span></li>
      </ul>
      <figure class="wechat">
        <img src="assets/img/qr-demo.svg" width="130" height="130" alt="示例二维码（占位图）" loading="lazy">
        <figcaption>示例二维码（占位图）</figcaption>
      </figure>
      <div class="download">
        <div class="sec-head"><h2>资料下载</h2></div>
        <ul>
          <li><a href="assets/pdf/handbook.pdf">钢格板产品手册</a></li>
          <li><a href="assets/pdf/selection.pdf">30 / 40 / 60 系列选型表</a></li>
          <li><a href="assets/pdf/inspection.pdf">检验报告（示例）</a></li>
          <li><a href="assets/pdf/material.pdf">材质与表面处理说明</a></li>
        </ul>
      </div>
    </aside>

  </div>
</main>

""", PRODUCTS_NAV=products_nav, NEWS1=news_items("公司动态"), NEWS2=news_items("资料更新"),
       CASE_L=case_left, CASE_R=case_right, FIRST_IMG=first["img"], FIRST_NAME=first["name"],
       TEL=SITE["tel"], PERSON=SITE["person"], EMAIL=SITE["email"], ADDR=SITE["addr"])

    return html + footer()


# ---------------------------------------------------------------- 关于
def build_about():
    content = entry_head("关于本站", "ABOUT") + T("""<div class="prose-body">

<h3 id="company">公司简介</h3>
<p>FE-ZN 金属构件（示例站点）位于××市××镇××路 1 号，邻近 ××国道××大桥、××高速、
××快速、××沿江高速，距××高速××出口约 4 公里，货车进出方便。</p>
<p>公司专业设计、生产、销售各类碳钢、不锈钢、铝合金材质钢格板，以及船用格栅、水沟盖、踏步板、
球接立柱栏杆、玻璃钢格栅、铸铁沟盖、球墨铸铁井盖、ABS 泳池格栅等产品。可来图加工，
也可由本公司提供设计方案供用户选择。产品应用于石油化工、火力发电、造船、水利水电、造纸、排水等工程。</p>

<h3 id="plant">工厂与设备</h3>
<ul>
  <li>厂房面积约 6,000 ㎡，两条钢格板压焊生产线，一条切边/包边线</li>
  <li>设备：压焊机 2 台、剪板机、折弯机、冲床、二氧化碳焊机、抛丸前处理工位</li>
  <li>常备 30 / 40 系列规格现货，60 系列按订单排产</li>
  <li>月产能约 8,000 ㎡；常规交期 7–15 天，热镀锌件 12–18 天</li>
  <li>热镀锌为长期合作外协厂，锌层常规 60–80 μm，可按要求加厚</li>
</ul>

<h3 id="honor">资质与荣誉</h3>
<figure class="col-photo" style="max-width:360px">
  <img src="assets/img/plaque-demo.svg" width="360" height="162" alt="示例资质证书（占位图）" loading="lazy">
  <figcaption>示例资质（占位，正式站点放真实扫描件）</figcaption>
</figure>
<ul>
  <li>营业执照、开票资料随合同提供</li>
  <li>每批货可附材质证明与镀层检测记录</li>
  <li>需要第三方检测或船级社认证的，按项目单独安排</li>
</ul>

<h3 id="clients">客户与行业</h3>
<ul>
  <li>石油化工、火力发电、造船与海工</li>
  <li>水利水电、造纸、市政与排水</li>
  <li>污水处理、电镀与表面处理、泳池与景观</li>
</ul>

<h3>服务方式</h3>
<ul>
  <li>来图加工：按图纸下料、开孔、包边、编号供货</li>
  <li>出方案：按工况提供选型与布置建议，不收费</li>
  <li>非标件：按现场尺寸定制，小批量也接</li>
  <li>售后：现场问题 48 小时内响应，缺件 3 天内补发</li>
</ul>

<h3 id="license">原创声明</h3>
<p><strong>本网站由 SiberianFores 独立创作完成</strong>，包括页面结构、视觉样式、前端脚本、四语言内容组织与全部图形素材的编排。作品的著作权（含署名权、修改权、保护作品完整权、复制权、发行权、信息网络传播权等）归作者 <strong>SiberianFores</strong> 所有。</p>
<p>完成时间：2026 年（含后续版本更新）；后续如有著作权登记，以登记文件记载为准。</p>
<ul>
  <li><strong>允许</strong>：个人学习、技术研究与非商业引用，须保留本声明并注明作者与来源。</li>
  <li><strong>需事先授权</strong>：商业项目交付、二次销售、作为模板或素材分发、整体或实质性部分用于对外宣传。</li>
  <li><strong>禁止</strong>：删除或替换本声明与作者署名；以本作品的全部或实质性部分申请与原作品相同或实质性相似的著作权登记；冒充原创或据为己有。</li>
</ul>
<p><strong>免责声明</strong>：本作品是排版与前端实现的演示示例，站内公司名称、产品参数、工程案例、地址与联系方式等均为脱敏示例数据，不构成任何商业承诺、报价依据或技术结论。任何个人或单位将本作品用于实际项目、商业宣传、对外发布，或据此作出商业与技术决策的，全部风险与后果由其自行承担；原作者不承担任何直接或间接责任。</p>
<p><strong>权利保留</strong>：对侵犯本作品著作权的行为，作者保留依法追究法律责任的权利。</p>
<p>授权申请与侵权举报：<a href="mailto:781028500@qq.com">781028500@qq.com</a></p>
<p>完整声明文本：<a href="assets/COPYRIGHT.md">COPYRIGHT.md</a> · <a href="assets/LICENSE.txt">LICENSE</a></p>

</div>""")
    return inner_page("about.html", "about", "about.html#company", "关于本站 - ××钢格板厂家",
                      "FE-ZN 金属构件（示例站点）：××市××镇钢格板与金属格栅制造商，厂房约 6000 ㎡，"
                      "两条压焊生产线，月产能约 8000 ㎡。",
                      "ABOUT US", "公司简介 · 工厂与设备 · 资质荣誉", [("关于本站", None)], content)


# ---------------------------------------------------------------- 产品中心
def build_products():
    cards = "".join(T("""    <article class="p-card">
      <a class="thumb" href="product-{{SLUG}}.html"><img src="assets/img/{{IMG}}" alt="{{NAME}}" loading="lazy"></a>
      <div class="bd">
        <h3><a href="product-{{SLUG}}.html">{{NAME}}</a></h3>
        <p class="meta">{{META}}</p>
        <p>{{SHORT}}</p>
        <a class="go" href="product-{{SLUG}}.html">查看详情 →</a>
      </div>
    </article>
""", SLUG=p["slug"], IMG=p["img"], NAME=p["name"], META=p["meta"], SHORT=p["short"])
        for p in PRODUCTS)

    content = entry_head("产品中心", "PRODUCTS") + T("""<div class="prose-body">
<p>八类产品，覆盖平台走道、排水沟盖、防护栏杆和耐腐蚀场景。选型时先定用途与荷载，再定材质与表面处理。</p>
</div>
<div class="grid-cards">{{CARDS}}</div>
""", CARDS=cards)

    return inner_page("products.html", "products", "products.html", "产品中心 - 钢格板_水沟盖_球接栏杆",
                      "钢格板、船用格栅、踏步板、水沟盖、球接栏杆、玻璃钢格栅、铸铁井盖、ABS 泳池格栅，"
                      "含规格参数与选型入口。",
                      "PRODUCTS", "八类产品，覆盖平台走道、排水沟盖、防护栏杆与耐腐蚀场景。",
                      [("产品中心", None)], content)


def build_product(p):
    related = "".join(T("""      <article class="p-card">
        <a class="thumb" href="product-{{SLUG}}.html"><img src="assets/img/{{IMG}}" alt="{{NAME}}" loading="lazy"></a>
        <div class="bd">
          <h3><a href="product-{{SLUG}}.html">{{NAME}}</a></h3>
          <p class="meta">{{META}}</p>
          <a class="go" href="product-{{SLUG}}.html">查看详情 →</a>
        </div>
      </article>
""", SLUG=s, IMG=PRODUCT_BY_SLUG[s]["img"], NAME=PRODUCT_BY_SLUG[s]["name"],
        META=PRODUCT_BY_SLUG[s]["meta"])
        for s in p["related"] if s in PRODUCT_BY_SLUG)

    if p["table_kind"] == "load":
        head_, rows = load_table(SERIES[1])
        table = spec_table("%s — 40 系列常用规格均布荷载 (kN/m²)" % p["name"], head_, rows, note=LOAD_NOTE)
    else:
        headers, rows = PRODUCT_TABLES[p["slug"]]
        table = spec_table("%s — 常用规格" % p["name"], headers, rows,
                           note="以上为常规供货规格；特殊规格、非标尺寸可按图加工。")

    specs = "".join("<li>%s</li>" % s for s in p["specs"])
    apps = " / ".join(p["apps"])

    content = entry_head(p["name"], p["meta"]) + T("""<div class="prose-body">
<p>{{INTRO}}</p>

<h3>规格与材质</h3>
<ul>{{SPECS}}</ul>

<h3>参考参数</h3>
{{TABLE}}

<h3>典型应用</h3>
<p>{{APPS}}</p>

<h3>询价</h3>
<p>把「材质、规格、数量、交付地址」发过来即可报价；有图纸直接发图纸，非标件按图加工，小批量也接。</p>
<p><a class="btn-line" href="contact.html#quote">→ 填写询价单</a> &nbsp;&nbsp; 或直接致电
<a href="tel:{{TEL}}">{{TEL}}</a>（微信同号）</p>

<h3>相关产品</h3>
<div class="grid-cards">{{RELATED}}</div>
</div>""", INTRO=p["intro"], SPECS=specs, TABLE=table, APPS=apps,
                       TEL=SITE["tel"], RELATED=related)

    return inner_page("products.html", "products", "product-%s.html" % p["slug"],
                      "%s - %s" % (p["name"], p["meta"]), p["short"],
                      p["meta"], p["short"],
                      [("产品中心", "products.html"), (p["name"], None)], content,
                      img=p["img"], heading=p["name"])


# ---------------------------------------------------------------- 案例
def build_cases():
    items = "".join(T("""  <article class="case-item" id="{{ID}}">
    <img src="assets/img/{{IMG}}" alt="{{NAME}}" loading="lazy">
    <div>
      <span class="tag">{{TAG}}</span>
      <h3>{{NAME}}</h3>
      <p class="case-meta">供货内容：{{SCALE}} &nbsp;|&nbsp; 工期：{{DAYS}}</p>
      <p>{{DESC}}</p>
    </div>
  </article>
""", ID=c["id"], IMG=c["img"], NAME=c["name"], TAG=c["tag"],
                       SCALE=c["scale"], DAYS=c["days"], DESC=c["desc"])
        for c in CASES)

    content = entry_head("工程案例", "PROJECTS") + T("""<div class="prose-body">
<p>按行业与部位列，方便对照自己的工况。项目名做了匿名处理（"某"），签约后可替换为真实项目名与现场照片。</p>
</div>
{{ITEMS}}""", ITEMS=items)

    return inner_page("cases.html", "cases", "cases.html", "工程案例 - 钢格板与格栅应用",
                      "石油化工、电力、造船、市政排水、污水处理、电镀、泳池等行业的钢格板与格栅应用案例。",
                      "PROJECTS", "按行业看别人怎么用",
                      [("工程案例", None)], content, img="case-1.jpg")


# ---------------------------------------------------------------- 技术资料
def build_docs():
    blocks = ""
    last = len(SERIES) - 1
    for i, (s, anchor) in enumerate(((SERIES[0], "load30"), (SERIES[1], "load40"), (SERIES[2], "load60"))):
        head_, rows = load_table(s)
        blocks += '<h3 id="%s">%s载荷表</h3>\n' % (anchor, s["name"])
        blocks += spec_table("", head_, rows, note=LOAD_NOTE if i == last else None)

    content = entry_head("技术资料", "TECHNICAL") + T("""<div class="prose-body">

<h3 id="model">型号表示及执行标准</h3>
<p>常见的表示方法是「型式代号 + 承载扁钢高×厚 / 扁钢中心距 / 横杆中心距」，例如
<strong>G325/30/100</strong> 读作：压焊钢格板，承载扁钢高 32 mm、厚 5 mm，扁钢中心距 30 mm，横杆中心距 100 mm。</p>
<ul>
  <li>型式代号：G（压焊钢格板）、P（压锁钢格板）、L（插接钢格板）</li>
  <li>常用系列：30 / 40 / 60，按承载扁钢高度分档</li>
  <li>执行标准：以企业技术文件与合同约定为准；出口件按目的国标准或船级社要求</li>
  <li>下单建议：型号、材质、镀层、数量、包装方式写进合同附件</li>
</ul>

<h3 id="series">系列分类与制造公差</h3>
<ul>
  <li><strong>30 系列</strong>：轻型平台、走道、沟盖，常用跨距 600–1200 mm</li>
  <li><strong>40 系列</strong>：常规工业平台，常用跨距 900–1500 mm</li>
  <li><strong>60 系列</strong>：重载平台、车行区域，常用跨距 1200–1800 mm</li>
  <li>长度/宽度公差：±3 mm（≤1200 mm）、±5 mm（&gt;1200 mm）</li>
  <li>对角线偏差 ≤ 5 mm；平面度 ≤ 3 mm/m</li>
  <li>切口与焊点做防腐处理，热镀锌件锌层 60–80 μm</li>
</ul>

{{TABLES}}

<h3 id="install">安装指引</h3>
<ol class="steps">
  <li><strong>复核尺寸</strong>：到货先核对铺板编号与梁间距，避免整段返工。</li>
  <li><strong>就位</strong>：按排版图从一侧铺开，边板先固定，中间板后装。</li>
  <li><strong>固定</strong>：常用焊接、安装夹或 M10 螺栓；需要拆卸检修的位置用安装夹。</li>
  <li><strong>切口处理</strong>：现场切割的断口补锌漆，否则最先从这里生锈。</li>
  <li><strong>验收</strong>：检查平整度、缝隙（≤5 mm）、焊点与栏杆高度（平台 1050 mm）。</li>
</ol>

</div>""", TABLES=blocks)

    return inner_page("docs.html", "docs", "docs.html", "技术资料 - 钢格板型号与载荷表",
                      "钢格板型号表示、30/40/60 系列分类与载荷表（按简支梁计算）、安装指引。",
                      "TECHNICAL DATA", "型号 · 系列 · 载荷 · 安装",
                      [("技术资料", None)], content)


# ---------------------------------------------------------------- 资料下载
PAY_GRID = """
<div class="pay-grid">

  <article class="pay-card">
    <header class="pay-head"><h3>USDC</h3><span class="chain-badge">Base</span></header>
    <div class="qr-box"><img src="assets/qr/usdc-base.svg" width="150" height="150" alt="USDC on Base — QR code" loading="lazy"></div>
    <p class="pay-label">收款地址 · Base 网络</p>
    <code class="pay-addr">0x7790D20D680B5DaE01Dd9132b0E9160E7F2DA0f1</code>
    <div class="pay-actions">
      <button class="copy-btn" type="button" data-copy="0x7790D20D680B5DaE01Dd9132b0E9160E7F2DA0f1"><span class="copy-text">复制地址</span></button>
      <a class="pay-link" href="https://basescan.org/address/0x7790D20D680B5DaE01Dd9132b0E9160E7F2DA0f1" target="_blank" rel="noopener">Basescan ↗</a>
    </div>
    <p class="pay-contract">USDC 合约 <a href="https://basescan.org/token/0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913" target="_blank" rel="noopener">0x8335…2913</a></p>
  </article>

  <article class="pay-card">
    <header class="pay-head"><h3>ETH</h3><span class="chain-badge">Base</span></header>
    <div class="qr-box"><img src="assets/qr/eth-base.svg" width="150" height="150" alt="ETH on Base — QR code" loading="lazy"></div>
    <p class="pay-label">收款地址 · Base 网络</p>
    <code class="pay-addr">0xF38e1AdE0216de257E0DA2802E93D1a32f95594a</code>
    <div class="pay-actions">
      <button class="copy-btn" type="button" data-copy="0xF38e1AdE0216de257E0DA2802E93D1a32f95594a"><span class="copy-text">复制地址</span></button>
      <a class="pay-link" href="https://basescan.org/address/0xF38e1AdE0216de257E0DA2802E93D1a32f95594a" target="_blank" rel="noopener">Basescan ↗</a>
    </div>
  </article>

  <article class="pay-card">
    <header class="pay-head"><h3>USDT</h3><span class="chain-badge">BSC</span></header>
    <div class="qr-box"><img src="assets/qr/usdt-bsc.svg" width="150" height="150" alt="USDT on BNB Smart Chain — QR code" loading="lazy"></div>
    <p class="pay-label">收款地址 · BNB Smart Chain</p>
    <code class="pay-addr">0x6f9732A033Ab90BfaDc4401ccfc0F464652d91CD</code>
    <div class="pay-actions">
      <button class="copy-btn" type="button" data-copy="0x6f9732A033Ab90BfaDc4401ccfc0F464652d91CD"><span class="copy-text">复制地址</span></button>
      <a class="pay-link" href="https://bscscan.com/address/0x6f9732A033Ab90BfaDc4401ccfc0F464652d91CD" target="_blank" rel="noopener">BscScan ↗</a>
    </div>
    <p class="pay-contract">USDT 合约 <a href="https://bscscan.com/token/0x55d398326f99059fF775485246999027B3197955" target="_blank" rel="noopener">0x55d3…7955</a></p>
  </article>

  <article class="pay-card">
    <header class="pay-head"><h3>QTC</h3><span class="chain-badge">Quantus</span></header>
    <div class="qr-box"><img src="assets/qr/quantus.svg" width="150" height="150" alt="Quantus network — QR code" loading="lazy"></div>
    <p class="pay-label">收款地址 · Quantus 网络</p>
    <code class="pay-addr">qzmSh8cPe6KiXPtv5QeUPoKyRHB1oatvuaQMVVQHj4P8f3Xk8</code>
    <div class="pay-actions">
      <button class="copy-btn" type="button" data-copy="qzmSh8cPe6KiXPtv5QeUPoKyRHB1oatvuaQMVVQHj4P8f3Xk8"><span class="copy-text">复制地址</span></button>
      <a class="pay-link" href="https://explorer.quantus.com/accounts/qzmSh8cPe6KiXPtv5QeUPoKyRHB1oatvuaQMVVQHj4P8f3Xk8" target="_blank" rel="noopener">浏览器 ↗</a>
    </div>
  </article>

</div>

<p class="pay-note">
  <strong>请按卡片标注的网络转账。</strong>
  USDC 与 ETH 走 Base，USDT 走 BNB Smart Chain，QTC 走 Quantus。
  三个 EVM 账户的地址互不相同——发错网络时资产不会丢失，但会落到另一个账户上，需要切换网络并在对应账户里查看。
</p>
"""

DOWNLOADS = [
    ("assets/pdf/handbook.pdf", "钢格板产品手册", "8 类产品规格、选型与安装要点"),
    ("assets/pdf/selection.pdf", "30 / 40 / 60 系列选型表", "三张载荷表 + 型号对照"),
    ("assets/pdf/inspection.pdf", "检验报告（示例）", "尺寸、镀层、材质检验记录样式"),
    ("assets/pdf/material.pdf", "材质与表面处理说明", "碳钢 / 不锈钢 / 铝合金 / FRP 对照"),
]


def build_download():
    sizes = {}
    for path, _, _ in DOWNLOADS:
        full = os.path.join(ROOT, path)
        sizes[path] = "%.0f KB" % (os.path.getsize(full) / 1024) if os.path.exists(full) else "PDF"

    lis = "".join(
        '<li><a href="%s">%s<span class="size">%s</span></a><p class="dl-desc">%s</p></li>'
        % (path, label, sizes[path], desc) for path, label, desc in DOWNLOADS
    )

    content = entry_head("资料下载", "DOWNLOAD") + T("""<div class="prose-body">
<p>产品手册、选型表、检验报告样式、材质说明，直接下载，不用每次打电话要。</p>
</div>
<ul class="dl-list" id="table">{{LIS}}</ul>

<h3 id="report">关于检验报告</h3>
<p>常规供货可随货附材质证明与镀层检测记录（形式见上方「检验报告（示例）」）；
需要第三方检测或船级社认证的，按项目单独安排，工期相应增加 5–7 天。</p>

<h3 id="material">常用材质对照</h3>
{{MATERIAL}}
""", LIS=lis, MATERIAL=spec_table(
        "", ["材质", "特点", "常用表面处理", "典型场景"],
        [
            ["Q235B 碳钢", "强度高、成本低、可焊性好", "热镀锌 60–80 μm", "平台、走道、沟盖"],
            ["304 不锈钢", "耐蚀、免维护", "本色 / 拉丝", "食品、医药、潮湿环境"],
            ["316 不锈钢", "耐氯离子，抗点蚀", "本色", "海边、化工、泳池"],
            ["6063 铝合金", "轻、不生锈、易加工", "阳极氧化", "屋面、幕墙、轻载平台"],
            ["玻璃钢 FRP", "绝缘、耐酸碱、比重约钢的 1/4", "防滑砂面", "化工、污水、海上平台"],
            ["ABS", "耐氯水、颜色稳定", "注塑本色", "泳池溢水沟"],
        ],
        note="具体牌号与镀层要求按项目约定；出口件按目的国标准执行。",
    )) + """
<h3 id="support">产品支持</h3>
<p>本站为演示站点，页面里的产品资料、参数与案例均用于展示信息结构，不代表任何实际厂商。</p>
<ul>
  <li>技术咨询与选型：<a href="mailto:781028500@qq.com">781028500@qq.com</a></li>
  <li>图纸与资料更新：邮件索取，注明需要的资料名称</li>
  <li>同类站点定制：同一邮箱，说明需求与预算区间即可</li>
</ul>
"""

    return inner_page("download.html", "download", "download.html", "资料下载 - 产品手册与选型表",
                      "钢格板产品手册、30/40/60 系列选型表、检验报告示例、材质与表面处理说明下载。",
                      "DOWNLOAD", "手册 · 选型表 · 检验报告", [("资料下载", None)], content)


# ---------------------------------------------------------------- 服务专区
def build_service():
    content = entry_head("服务专区", "SERVICE") + T("""<div class="prose-body">

<h3 id="order">订购指南</h3>
<ol class="steps">
  <li><strong>给需求</strong>：用途、材质、荷载或跨距、尺寸；有图纸发图纸（DWG / PDF 都可以）。</li>
  <li><strong>出方案</strong>：1 个工作日内回复型号建议与排版图；非标件出加工图确认。</li>
  <li><strong>报价与交期</strong>：按确认后的图纸报价，注明镀层、包装与运输方式。常规 7–15 天，热镀锌件 12–18 天。</li>
  <li><strong>生产与检验</strong>：下料、焊接、镀锌、尺寸复核，需要时提供过程照片。</li>
  <li><strong>发货与售后</strong>：钢带 + 木托打包，按件号贴标，附装箱单；现场问题 48 小时内响应。</li>
</ol>
<p>付款方式：预付 30%，发货前结清；老客户可月结。单笔不足 3,000 元按小批量订单处理，运费另计。</p>

<h3 id="select">产品选型</h3>
<p>选型就四步，先定用途，再算荷载，最后定材质和表面：</p>
<ol class="steps">
  <li><strong>定用途</strong>：走道 / 平台 / 沟盖 / 踏步 / 护栏 / 耐腐蚀场景。</li>
  <li><strong>定荷载与跨距</strong>：人行走道取 2.0 kN/m² 即可，检修平台按 4.0，车行区按实际轮压折算；
      跨距决定系列（见技术资料里的载荷表）。</li>
  <li><strong>定材质</strong>：普通工业环境碳钢热镀锌；海边、化工选不锈钢或 FRP；泳池沟盖用 ABS。</li>
  <li><strong>定细节</strong>：包边、开孔、安装夹、是否需要铰链与提手、颜色。</li>
</ol>
<p>拿不准就把工况发过来：用途 + 跨距 + 荷载 + 尺寸，我们给建议型号，不收费。</p>

<h3 id="standard">行业标准</h3>
<ul>
  <li>钢格板产品标准与检验方法按国家/行业标准执行，具体标准号在合同中注明</li>
  <li>尺寸公差、扁钢间距、横杆间距按标准控制</li>
  <li>热镀锌层厚度按项目要求，常规 60–80 μm，重防腐可加厚</li>
  <li>船用件按船级社要求提供材质与检测记录</li>
</ul>
<p>需要标准文本或检测报告模板的，可在资料下载页自取，或来电索取。</p>

<h3 id="sponsor">赞助支持</h3>
<p>本站是一套开源的演示站点模板，如果你觉得排版、信息结构或代码对你有用，欢迎赞助作者继续维护。</p>
<ul>
  <li>赞助用途：域名与托管费用、模板更新、素材整理</li>
  <li>赞助方式：邮件联系 <a href="mailto:781028500@qq.com">781028500@qq.com</a> 获取收款方式</li>
  <li>致谢：赞助者可选择在「关于」页列出（可匿名）</li>
</ul>
{{PAY}}

</div>""", PAY=PAY_GRID)
    return inner_page("service.html", "service", "service.html", "服务专区 - 订购指南与选型",
                      "订购流程、产品选型四步法、交期与付款方式、行业标准说明。",
                      "SERVICE", "订购 · 选型 · 标准", [("服务专区", None)], content)


# ---------------------------------------------------------------- 联系我们
def build_contact():
    options = "".join('<option value="%s">%s</option>' % (p["name"], p["name"]) for p in PRODUCTS)

    content = entry_head("联系我们", "CONTACT") + T("""<div class="prose-body">
<ul class="info-list" id="contact">
  <li><span class="k">服务热线</span><a href="tel:{{TEL}}" style="font-size:17px;font-weight:bold;color:#004593">{{TEL}}</a></li>
  <li><span class="k">微信</span><span>同手机号（{{PERSON}}）</span></li>
  <li><span class="k">邮箱</span><a href="mailto:{{EMAIL}}">{{EMAIL}}</a></li>
  <li><span class="k">工厂地址</span><span>{{ADDR}}</span></li>
  <li><span class="k">邮编</span><span>{{ZIP}}</span></li>
  <li><span class="k">工作时间</span><span>周一至周六 8:00–18:00（周日电话可接）</span></li>
</ul>

<h3 id="route">到厂路线</h3>
<p>导航搜「××路」即可，厂门口可临时停车；货车建议从××高速××出口下，走 ××国道转入，
全程约 4 公里，无限行路段。</p>
<ul>
  <li>广州方向：××高速 → ××出口 → ××国道 → ××路</li>
  <li>深圳方向：××沿江高速 → 麻涌出口 → ××大道 → ××路</li>
  <li>外地来访建议提前电话确认，安排接待与验厂</li>
</ul>

<h3 id="author">支持作者</h3>
<p>本站由 <strong>SiberianFores</strong> 独立设计与开发：17 个页面 × 4 种语言、纯静态零依赖、
四语切换与询价表单都是原创实现，可整套复用或二次定制。</p>
<ul>
  <li>要同款站点或其他定制：<a href="mailto:781028500@qq.com">781028500@qq.com</a></li>
  <li>赞助支持：见 <a href="service.html#sponsor">服务专区 → 赞助支持</a></li>
</ul>

{{PAY}}

<h3 id="quote">在线询价</h3>
<p>填完点「生成询价邮件」，会调用你本机的邮件客户端把内容填好；没装邮件客户端的，页面会给出可复制的内容。</p>

<form class="quote-form" id="quoteForm" novalidate>
  <div>
    <label for="q-product">产品</label>
    <select id="q-product" name="product">
      <option value="">请选择</option>
      {{OPTIONS}}
      <option value="其他 / 非标件">其他 / 非标件</option>
    </select>
  </div>
  <div>
    <label for="q-qty">数量</label>
    <input id="q-qty" name="qty" type="text" inputmode="numeric" placeholder="如 120 块 / 约 80 ㎡">
  </div>
  <div class="full">
    <label for="q-spec">规格 / 材质</label>
    <input id="q-spec" name="spec" type="text" placeholder="如 G325/30/100，热镀锌，跨距 1200">
  </div>
  <div>
    <label for="q-name">联系人 *</label>
    <input id="q-name" name="name" type="text" required placeholder="怎么称呼">
  </div>
  <div>
    <label for="q-phone">电话 / 微信 *</label>
    <input id="q-phone" name="phone" type="tel" required placeholder="方便回电的号码">
  </div>
  <div>
    <label for="q-email">邮箱</label>
    <input id="q-email" name="email" type="email" placeholder="接收报价单用">
  </div>
  <div>
    <label for="q-addr">交付地址</label>
    <input id="q-addr" name="addr" type="text" placeholder="省 / 市 / 项目所在地">
  </div>
  <div class="full">
    <label for="q-note">补充说明</label>
    <textarea id="q-note" name="note" placeholder="工况、荷载、包装要求，或直接说「有图纸，我发你」"></textarea>
  </div>
  <div class="actions">
    <button type="submit">生成询价邮件</button>
    <span class="hint">也可以直接打电话或加微信，回复更快</span>
    <span class="msg" id="quoteMsg"></span>
  </div>
</form>
<pre id="quotePreview" hidden style="margin:14px 0 0;padding:12px;background:#f6f8fb;border:1px solid #e6ebf2;font:11px/1.7 ui-monospace,Consolas,monospace;white-space:pre-wrap"></pre>

</div>""", TEL=SITE["tel"], PERSON=SITE["person"], EMAIL=SITE["email"],
                       ADDR=SITE["addr"], ZIP=SITE["zip"], OPTIONS=options, PAY=PAY_GRID)

    return inner_page("contact.html", "contact", "contact.html#contact", "联系我们 - ××市××镇",
                      "服务热线 13800000000（微信同号）、邮箱、工厂地址与到厂路线，在线询价单。",
                      "CONTACT", "电话 · 微信 · 地址 · 询价", [("联系我们", None)], content)


# ---------------------------------------------------------------- 新闻列表
def build_news():
    rows = "".join(
        '  <li><a href="%s"><span class="t">%s</span><time datetime="%s">%s</time><span class="cat">%s</span></a></li>\n'
        % (h, t, d, d, cat) for d, t, h, cat in NEWS
    )
    content = entry_head("新闻中心", "NEWS") + T("""<div class="prose-body">
<p>公司动态与资料更新。</p>
</div>
<ul class="news-list news-full">{{ROWS}}</ul>
""", ROWS=rows)

    return inner_page("news.html", "about", "news.html", "新闻中心 - 公司动态与资料更新",
                      "FE-ZN 金属构件（示例站点）的公司动态与产品资料更新。",
                      "NEWS", "公司动态 · 资料更新", [("新闻中心", None)], content)


# ---------------------------------------------------------------- PDF 打印模板
def print_shell(title, body):
    return T("""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<title>{{TITLE}}</title>
<style>
  @page { size: A4; margin: 16mm 15mm 16mm; }
  * { box-sizing: border-box; }
  body { font: 10.5pt/1.7 "Microsoft YaHei", "微软雅黑", sans-serif; color: #222; margin: 0; }
  header { border-bottom: 3px solid #004593; padding-bottom: 8px; margin-bottom: 16px; }
  header .co { font-size: 15pt; font-weight: bold; color: #004593; letter-spacing: .04em; }
  header .en { font-size: 8pt; color: #8b9099; letter-spacing: .12em; margin-top: 2px; }
  header .meta { font-size: 8.5pt; color: #666; margin-top: 6px; }
  h1 { font-size: 16pt; margin: 4px 0 12px; color: #013a7b; }
  h2 { font-size: 11.5pt; margin: 18px 0 8px; color: #004593;
       border-left: 3px solid #004593; padding-left: 8px; }
  p { margin: 0 0 8px; }
  ul, ol { margin: 0 0 8px; padding-left: 18px; }
  li { margin-bottom: 3px; }
  table { width: 100%; border-collapse: collapse; font-size: 9pt; margin: 6px 0 10px; }
  th, td { border: 1px solid #c9d2dd; padding: 5px 6px; text-align: center; }
  thead th { background: #eef3fa; color: #004593; }
  tbody tr:nth-child(even) { background: #fafbfd; }
  .note { font-size: 8.5pt; color: #666; background: #f7f9fc; border-left: 3px solid #c9a227;
          padding: 6px 10px; margin: 8px 0 12px; }
  footer { position: fixed; bottom: 0; left: 0; right: 0; font-size: 8pt; color: #98a1ab;
           border-top: 1px solid #e0e4ea; padding-top: 4px; text-align: center; }
  .sig { margin-top: 18px; font-size: 9pt; color: #444; }
  .sig td { border: 0; text-align: left; padding: 6px 0; }
</style>
</head>
<body>
<header>
  <div class="co">FE-ZN 金属构件（示例站点）</div>
  <div class="en">FE-ZN METAL COMPONENTS — DEMO SITE</div>
  <div class="meta">广东省××市××镇××路 1 号（示例地址） &nbsp;|&nbsp; 服务热线 13800000000（微信同号）
    &nbsp;|&nbsp; 781028500@qq.com</div>
</header>
{{BODY}}
<footer>FE-ZN 金属构件（示例站点） · www.fe-zn.com</footer>
</body>
</html>
""", TITLE=title, BODY=body)


def build_print():
    out = os.path.join(ROOT, "_build", "print")
    os.makedirs(out, exist_ok=True)

    prod = ""
    for p in PRODUCTS:
        prod += "<h2>%s</h2><p>%s</p><ul>%s</ul>" % (
            p["name"], p["short"], "".join("<li>%s</li>" % s for s in p["specs"]))

    handbook = print_shell("钢格板产品手册", T("""<h1>钢格板产品手册</h1>
<p>本公司专业设计、生产、销售碳钢、不锈钢、铝合金钢格板，以及船用格栅、水沟盖、踏步板、
球接立柱栏杆、玻璃钢格栅、铸铁沟盖、球墨铸铁井盖、ABS 泳池格栅等产品。</p>
<p>厂房面积约 6,000 ㎡，两条压焊生产线，月产能约 8,000 ㎡；常规交期 7–15 天，热镀锌件 12–18 天。</p>
{{PROD}}""", PROD=prod))

    tables = ""
    for s in SERIES:
        h, rows = load_table(s)
        th = "".join("<th>%s</th>" % x for x in h)
        body = "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % c for c in r) for r in rows)
        tables += ("<h2>%s载荷表（kN/m²）</h2><table><thead><tr>%s</tr></thead><tbody>%s</tbody></table>"
                   % (s["name"], th, body))

    selection = print_shell("30/40/60 系列选型表", T("""<h1>钢格板选型表</h1>
<table><tbody>
<tr><td style="text-align:left">型号读法</td><td style="text-align:left">G325/30/100 = 压焊钢格板，扁钢 32×5 mm，扁钢中心距 30 mm，横杆中心距 100 mm</td></tr>
<tr><td style="text-align:left">选型顺序</td><td style="text-align:left">用途 → 荷载与跨距 → 材质与表面 → 包边开孔等细节</td></tr>
</tbody></table>
{{TABLES}}
<div class="note">荷载按简支梁计算：Q235 取弯曲应力 100 N/mm²、挠度限值 L/250，并计入 2.0 安全系数；
仅指铺板本身的均布荷载，不含集中荷载与动载工况。</div>""", TABLES=tables))

    inspection = print_shell("检验报告（示例）", T("""<h1>出厂检验报告（示例）</h1>
<table><tbody>
<tr><td>产品名称</td><td>热镀锌钢格板</td><td>型号</td><td>G325/30/100</td></tr>
<tr><td>批号</td><td>FZ-2026-0518</td><td>数量</td><td>320 ㎡</td></tr>
<tr><td>材质</td><td>Q235B</td><td>表面处理</td><td>热镀锌</td></tr>
</tbody></table>
<h2>检验项目</h2>
<table>
<thead><tr><th>检验项目</th><th>技术要求</th><th>检验方法</th><th>结果</th></tr></thead>
<tbody>
<tr><td>外形尺寸</td><td>长宽 ±3 mm</td><td>钢卷尺</td><td>合格</td></tr>
<tr><td>对角线偏差</td><td>≤ 5 mm</td><td>钢卷尺</td><td>合格</td></tr>
<tr><td>平面度</td><td>≤ 3 mm/m</td><td>塞尺 / 平台</td><td>合格</td></tr>
<tr><td>扁钢间距</td><td>30 ±1 mm</td><td>卡尺</td><td>合格</td></tr>
<tr><td>横杆间距</td><td>100 ±2 mm</td><td>卡尺</td><td>合格</td></tr>
<tr><td>锌层厚度</td><td>60–80 μm</td><td>测厚仪</td><td>合格</td></tr>
<tr><td>焊接强度</td><td>无虚焊、脱焊</td><td>目测 + 敲击</td><td>合格</td></tr>
</tbody></table>
<div class="note">本页为样张，说明出厂检验记录的形式；实际报告按批次抽检数据填写并加盖检验章。</div>
<table class="sig"><tbody>
<tr><td>检验员：____________</td><td>审核：____________</td><td>日期：____年__月__日</td></tr>
</tbody></table>"""))

    material = print_shell("材质与表面处理说明", T("""<h1>材质与表面处理说明</h1>
<table>
<thead><tr><th>材质</th><th>特点</th><th>常用表面处理</th><th>典型场景</th></tr></thead>
<tbody>
<tr><td>Q235B 碳钢</td><td>强度高、成本低、可焊性好</td><td>热镀锌 60–80 μm</td><td>平台、走道、沟盖</td></tr>
<tr><td>304 不锈钢</td><td>耐蚀、免维护</td><td>本色 / 拉丝</td><td>食品、医药、潮湿环境</td></tr>
<tr><td>316 不锈钢</td><td>耐氯离子，抗点蚀</td><td>本色</td><td>海边、化工、泳池</td></tr>
<tr><td>6063 铝合金</td><td>轻、不生锈、易加工</td><td>阳极氧化</td><td>屋面、幕墙、轻载平台</td></tr>
<tr><td>玻璃钢 FRP</td><td>绝缘、耐酸碱、比重约钢的 1/4</td><td>防滑砂面</td><td>化工、污水、海上平台</td></tr>
<tr><td>ABS</td><td>耐氯水、颜色稳定</td><td>注塑本色</td><td>泳池溢水沟</td></tr>
</tbody></table>
<h2>树脂选择（玻璃钢）</h2>
<ul>
<li>邻苯型：一般大气环境，性价比高</li>
<li>间苯型：中等腐蚀，如污水、弱酸碱</li>
<li>乙烯基型：强酸强碱、高温介质，寿命最长</li>
</ul>
<h2>镀锌说明</h2>
<ul>
<li>常规锌层 60–80 μm，重防腐可加厚至 100 μm 以上</li>
<li>现场切割断口需补锌漆，否则从切口开始锈蚀</li>
<li>不锈钢与碳钢件不得直接接触，需绝缘垫片防电偶腐蚀</li>
</ul>"""))

    for name, html in (("handbook", handbook), ("selection", selection),
                       ("inspection", inspection), ("material", material)):
        with open(os.path.join(out, name + ".html"), "w", encoding="utf-8", newline="\n") as f:
            f.write(html)
    print("  打印模板 -> _build/print/ (4 个)")


# ---------------------------------------------------------------- 输出
def main():
    pages = {
        "index.html": build_home(),
        "about.html": build_about(),
        "products.html": build_products(),
        "cases.html": build_cases(),
        "docs.html": build_docs(),
        "download.html": build_download(),
        "service.html": build_service(),
        "contact.html": build_contact(),
        "news.html": build_news(),
    }
    for p in PRODUCTS:
        pages["product-%s.html" % p["slug"]] = build_product(p)

    for name, html in pages.items():
        with open(os.path.join(ROOT, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(html)
        print("  %-30s %6.1f KB" % (name, len(html.encode("utf-8")) / 1024))

    build_print()
    total = sum(len(h.encode("utf-8")) for h in pages.values())
    print("\n%d 个页面，HTML 合计 %.0f KB" % (len(pages), total / 1024))


if __name__ == "__main__":
    main()
