"""Generate bilingual figure from the baseline import network."""

import csv, json
from frontier import panel, network, cuts, value, Path

root = Path(__file__).parent
page = root / "../../site/publications.html"
d = panel(Path("offline"))
p, c, l, e, h = network(d, "M", ["CHN"], 2021, 1)
b, w, m = cuts(l, e, h)
best = value(b, w)[0]
w[:, c.index("RUS")] = 0
rows = {}
for line in csv.DictReader((root / "results/balanced.csv").read_text().splitlines()):
    if (line["side"], line["shock"], line["start"], line["scale"]) != (
        "M",
        "CHN",
        "2021",
        "1",
    ):
        continue
    k = int(float(line["target_pct"]))
    t = k * best / 100
    cap = float(line["minimum_largest_order"])
    points = []
    for u in [cap] + [x / 10 for x in range(int(cap * 10) + 1, 1201)]:
        need = max(0, t - value(b, w.clip(max=u))[0])
        if points and abs(points[-1][1] - need) < 1e-8:
            continue
        points.append([u, need])
    rows[k] = [
        round(t, 7),
        round(cap, 3),
        round(float(line["balanced_min_extra"]), 7),
        round(float(line["minimum_avoided_partner"]), 7),
        round(float(line["whole_min_extra"]), 7),
    ]
    assert abs(rows[k][2] - points[0][1]) < 0.001
    assert abs(rows[k][3] - points[-1][1]) < 0.001
html = page.read_text()
a = """<article id="tradeoff">
<p class="meta" data-hy="Ցանցային վերլուծություն · 22 դեկտեմբերի 2026 թ․ · Պայմանական սցենար">Network analysis · 22 December 2026 · Conditional scenario</p>
<h2 data-hy="Դիվերսիֆիկացումը կարո՞ղ է մեծացնել կախվածությունը Ռուսաստանից">Can diversification increase reliance on Russia?</h2>
<div class="grid"><div>
<p data-hy="Ենթադրենք՝ Չինաստանից ներմուծումը դադարում է։ Ընտրված յոթ ապրանքախմբերում պատմական կշիռներով հնարավոր է վերաբաշխել առավելագույնը 955,58 մլն դոլարի պատվեր։ Փորձենք պահպանել այդ ծավալի 90%-ը։">Suppose imports from China stop. Within seven product groups, past trading patterns allow up to $955.58 million to be reassigned in the model. Try keeping 90% of that maximum.</p>
<p data-hy="Այդ դեպքում կարելի է լրացուցիչ պատվերներ չտալ Ռուսաստանին։ Բայց եթե հնարավորինս փոքրացնենք մեկ երկրին տրվող նոր պատվերների առավելագույն ծավալը, Ռուսաստանին պետք է բաժին հասնի առնվազն 76,98 մլն դոլար։">Armenia could then place no additional orders with Russia. But if it minimises the largest new allocation to any one supplier country, at least $76.98 million must go to Russia.</p>
<p data-hy="Մոդելը պահպանում է մյուս երկրների հետ գործող առևտուրը։ Հաշվարկը հիմնված է 2021–24 թթ․ առևտրի կշիռների վրա։ Իրական մատակարարման հնարավորությունները և գները հայտնի չեն։">Existing trade with other partners stays in place. The limits use 2021–24 shares. Actual availability, product compatibility and prices remain unknown.</p>
<div class="links"><a href="https://github.com/HHAK1/policy-event-tracker/blob/main/research/multiplex/FRONTIER.md" data-hy="Հետազոտություն և հաշվարկներ">Study and evidence</a></div>
</div><figure>
<figcaption data-hy="Ռուսաստանին տրվող լրացուցիչ պատվերների նվազագույն չափը">Minimum extra orders to Russia</figcaption>
<label style="display:block;margin:16px 0 5px;font-size:14px" for="recoveryPct" data-hy="Վերաբաշխվող առավելագույն ծավալի բաժինը">Share of maximum reallocation retained</label>
<select id="recoveryPct" style="width:100%;padding:9px;font-size:16px;background:white;color:#102f3a"><option>80%</option><option selected>90%</option><option>95%</option><option>99%</option><option>100%</option></select>
<div aria-live="polite"><p><span data-hy="Վերաբաշխման թիրախը, մլն ԱՄՆ դոլար">Target in USD millions</span> <b id="recoveryUSD"></b></p>
"""
for i, (title, hy) in enumerate(
    [
        ("Meet the target alone", "Միայն հասնել թիրախին"),
        ("Minimise the largest new allocation", "Նվազեցնել ամենամեծ նոր պատվերը"),
        (
            "Minimise the largest total supplier exposure",
            "Նվազեցնել մեկ երկրից ներմուծման ամենամեծ ընդհանուր ծավալը",
        ),
    ]
):
    a += f'<p><span data-hy="{hy}">{title}</span> <b id="need{i}"></b></p><div style="background:#ffffff18"><div id="amount{i}" style="height:10px;background:#56d5b6"></div></div>\n'
a += """</div><small data-hy="Միավորը՝ մլն ԱՄՆ դոլար։ Բոլոր սանդղակները 0-ից 100 են։ 100%-ը մոդելի առավելագույնն է։">All bars run from $0 to $100 million. At 100% the model still leaves part of the original imports uncovered.</small>
</figure></div></article>
"""
js = """// frontier start
const frontierRows=DATA;
function drawRecovery(){
 const get=id=>document.getElementById(id);
 const [total,cap,balanced,free,whole]=frontierRows[parseInt(get('recoveryPct').value)||90];
 const number=x=>lang==='hy'?x.toFixed(2).replace('.',','):x.toFixed(2);
 get('recoveryUSD').textContent=number(total);
 [free,balanced,whole].forEach((v,i)=>{get('need'+i).textContent=number(v);get('amount'+i).style.width=v+'%'});
}
document.getElementById('recoveryPct').addEventListener('change',drawRecovery);
drawRecovery();
// frontier end
""".replace("DATA", json.dumps(rows))
if '<article id="tradeoff">' in html:
    html = (
        html[: html.index('<article id="tradeoff">')]
        + html[html.index('<article id="leverage">') :]
    )
    html = (
        html[: html.index("// frontier start")]
        + html[html.index("// frontier end") + len("// frontier end\n") :]
    )
else:
    html = html.replace(
        '<a href="#leverage"',
        '<a href="#tradeoff" data-hy="Ընտրություն">Trade-offs</a><a href="#leverage"',
        1,
    )
page.write_text(
    html.replace('<article id="leverage">', a + '<article id="leverage">').replace(
        "// trade start", js + "// trade start"
    )
)
