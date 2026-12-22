"""Rebuild the bilingual article from computed CSV, without dependencies."""

import csv, json
from pathlib import Path

root = Path(__file__).resolve().parent
data = {}
for file in ["stress", "robustness"]:
    for r in csv.DictReader(
        (root / "results" / f"{file}.csv").read_text().splitlines()
    ):
        if file == "robustness" and r["excluded"] != "M2711":
            continue
        key = "gas" if file == "robustness" else r["direction"]
        combo = key + "|" + r["start"] + "|" + r["scale"] + "|" + r["shock"]
        data[combo] = [
            None if not r[k] else round(float(r[k]) * mult, 5)
            for k, mult in zip(
                ["exposed", "shared", "gap", "agreement_min", "agreement_max"],
                [1, 1, 1, 100, 100],
            )
        ]
page = root / "../../site/publications.html"
html = page.read_text()
if '<article id="switching">' in html:
    html = (
        html[: html.index('<article id="switching">')]
        + html[html.index('<article id="edb">') :]
    )
else:
    html = html.replace(
        '<a href="#edb"',
        '<a href="#switching" data-hy="Առևտուր">Trade stress</a><a href="#edb"',
        1,
    )


def select(key, en, hy, items):
    return (
        f'<label for="{key}" style="display:block;margin:10px 0 3px;font-size:14px" data-hy="{hy}">{en}</label><select style="width:100%;padding:8px;font-size:15px;background:white;color:#102f3a" id="{key}">'
        + "".join(
            f'<option value="{v}" data-hy="{h}">{e}</option>' for v, e, h in items
        )
        + "</select>"
    )


article = """<article id="switching">
<p class="meta" data-hy="Ցանցային վերլուծություն · 22 դեկտեմբերի 2026 թ․ · Սցենարներ">Network analysis · 22 December 2026 · Stress scenarios</p>
<h2 data-hy="Ո՞ր գործընկերոջը փոխարինելն է ավելի դժվար">Which trading partner is harder to replace?</h2>
<div class="grid"><div>
<p data-hy="2025-ին ընտրված յոթ ապրանքախմբերում Հայաստանը Չինաստանից ավելի շատ է ներմուծել, քան Ռուսաստանից։ Սակայն հիմնական սցենարում Ռուսաստանի մատակարարումների դադարեցման դեպքում չփոխարինված մասը գրեթե հինգ անգամ մեծ է։">Armenia imported more from China than from Russia across seven selected categories in 2025. Yet in the baseline, losing Russia leaves almost five times as much trade without a replacement.</p>
<p data-hy="Պատճառը հիմնականում նավթային գազերն ու այլ գազային ածխաջրածիններն են։ Բացառեք այդ խումբը կամ ընտրեք ավելի խիստ սահմանափակումներ և համեմատեք արդյունքները։">Petroleum gases and other gaseous hydrocarbons explain most of the difference. Try excluding that category or tightening the limits. Both can reverse the ranking.</p>
<p data-hy="Հաշվարկում յուրաքանչյուր գործընկերոջ առևտրի նախկին բաժինները սահմանափակում են փոխարինումը թե՛ առանձին ապրանքների, թե՛ ամբողջ զամբյուղի համար։ Սա ֆիզիկական հզորության չափում կամ կանխատեսում չէ։">The model limits each partner using past trade shares for each product and the whole basket. A gap measures trade outside those limits. Physical shortages, prices and economic losses remain unknown.</p>
<div class="links"><a href="https://github.com/HHAK1/policy-event-tracker/tree/main/research/multiplex" data-hy="Մեթոդաբանություն, տվյալներ և կոդ">Study, data and code</a></div>
</div><figure><figcaption data-hy="Փոխեք սցենարը · 2025 թ․, մլն ԱՄՆ դոլար">Change the shock · 2025 USD millions</figcaption>
"""
article += select(
    "flowDir",
    "Basket",
    "Զամբյուղ",
    [
        ("M", "Imports", "Ներմուծում"),
        ("gas", "Imports excluding HS 2711", "Ներմուծում՝ առանց 2711 խմբի"),
        ("X", "Exports", "Արտահանում"),
    ],
)
article += select(
    "flowShock",
    "Remove partner",
    "Բացառել գործընկերոջը",
    [
        ("RUS", "Russia", "Ռուսաստան"),
        ("CHN", "China", "Չինաստան"),
        ("RUS+CHN", "Russia and China", "Ռուսաստան և Չինաստան"),
        ("RUS+BLR+KAZ+KGZ", "Other EAEU members", "ԵԱՏՄ մյուս անդամներ"),
        ("DEU", "Germany", "Գերմանիա"),
        ("NLD", "Netherlands", "Նիդերլանդներ"),
        ("VNM", "Vietnam", "Վիետնամ"),
        ("USA", "United States", "ԱՄՆ"),
        ("IRN", "Iran", "Իրան"),
    ],
)
article += select(
    "flowLimits",
    "Historical room to switch",
    "Փոխարինման սահմաններ",
    [
        ("2021|1", "2021–24 · baseline", "2021–24 · հիմնական"),
        ("2023|0.5", "2023–24 · half", "2023–24 · կեսը"),
        ("2023|1", "2023–24 · full", "2023–24 · ամբողջը"),
        ("2021|0.5", "2021–24 · half", "2021–24 · կեսը"),
        ("2021|2", "2021–24 · double", "2021–24 · կրկնակի"),
    ],
)
article += """
<div aria-live="polite">
<p><span data-hy="Բացառված առևտուր">Exposed trade</span> <b id="flowTotal"></b></p>
<div style="height:16px;background:#ffffff20;display:flex"><i style="background:#56d5b6" id="flowA"></i><i style="background:#ffbb83" id="flowB"></i></div>
<div style="display:flex;justify-content:space-between;margin-top:8px;gap:12px;font-size:15px"><span style="color:#56d5b6"><span data-hy="Փոխարինված">Reallocated</span> <b id="flowMoved"></b></span><span style="color:#ffbb83"><span data-hy="Բաց">Gap</span> <b id="flowGap"></b></span></div>
<small><span data-hy="Նոր գործընկերների հետ Հայաստանի քվեարկությունների համընկնումը ՄԱԿ-ի ԳԱ-ում՝ բոլոր օպտիմալ բաշխումների դեպքում (2021–24 թթ․, կշռված ըստ արժեքի)">UN voting agreement with Armenia among replacement partners across optimal allocations (2021–24, weighted by reassigned value)</span> <b id="flowVotes"></b></small>
</div></figure></div></article>
"""
js = """// trade start
const switchData=DATA;
function drawFlow(){
 const node=id=>document.getElementById(id);
 const dir=node('flowDir').value||'M';
 const short=dir==='gas';
 const shock=node('flowShock'),limits=node('flowLimits');
 for(const [el,n] of [[shock,3],[limits,2]]){
  if(el.options)Array.from(el.options).forEach((o,i)=>o.disabled=short&&i>=n);
  if(short&&el.selectedIndex>=n)el.selectedIndex=0;
 }
 const [t,a,g,l,h]=switchData[[dir,limits.value||'2021|1',shock.value||'RUS'].join('|')];
 const fmt=x=>lang==='hy'?x.toFixed(1).replace('.',','):x.toFixed(1);
 for(const [id,x] of [['Total',t],['Moved',a],['Gap',g]])node('flow'+id).textContent=fmt(x);
 node('flowA').style.width=(t?100*a/t:0)+'%';
 node('flowB').style.width=(t?100*g/t:0)+'%';
 node('flowVotes').textContent=l===null?'—':fmt(l)+'–'+fmt(h)+'%';
}
for(const id of ['flowDir','flowShock','flowLimits'])document.getElementById(id).addEventListener('change',drawFlow);
drawFlow();
// trade end
""".replace("DATA", json.dumps(data, separators=(",", ":")))
if "// trade start" in html:
    html = (
        html[: html.index("// trade start")]
        + html[html.index("function updateIdentification()") :]
    )
page.write_text(
    html.replace('<article id="edb">', article + '<article id="edb">').replace(
        "function updateIdentification()", js + "function updateIdentification()"
    )
)
