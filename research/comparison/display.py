from pathlib import Path
import csv, json

root = Path(__file__).parent
page = root / "../../site/publications.html"
html = page.read_text()
a = """<article id="comparison">
<p class="meta" data-hy="Չորս երկրների համեմատություն · 22 դեկտեմբերի 2026 թ․ · Աշխատանքային հոդված">Four-country study · 22 December 2026 · Working paper</p>
<h2 data-hy="Ի՞նչ է փոխվում, երբ պետք է փոխարինել նույն ապրանքները">What changes when the same goods must be replaced?</h2>
<div class="grid"><div>
<p data-hy="Մոդելում դադարեցնում ենք Չինաստանից ներմուծումը և պահանջում, որ մեքենաների, էլեկտրասարքավորումների և տրանսպորտային միջոցների յուրաքանչյուր խմբում կորստի նույն բաժինը լրացվի։">We simulate losing imports from China and require the same fraction of each category to be replaced across machinery, electrical equipment and vehicles.</p>
<p data-hy="Երբ սահմանափակում ենք մեկ երկրին տրվող նոր պատվերների առավելագույն ծավալը, 12 դեպքից 8-ում աճում է Ռուսաստանից անհրաժեշտ հավելյալ ներմուծումը։ 2025-ին Հայաստանում սահմանաչափը 10%-ով բարձրացնելիս այդ պահանջը 13,48 մլն դոլարից նվազում է մինչև 0,14 մլն։">Minimising the largest new order allocation to any one country raises the Russian minimum in 8 of 12 cases. For Armenia in 2025, allowing a 10% higher ceiling cuts that minimum from $13.48 million to $0.14 million.</p>
<p data-hy="Սրանք պայմանական սցենարներ են։ Մոդելը չի չափում քաղաքական ազդեցությունը կամ իրական մատակարարման հնարավորությունը։">The scenarios use historical trade shares. They cannot establish supplier capacity or political pressure.</p>
<div class="links"><a href="https://raw.githubusercontent.com/HHAK1/policy-event-tracker/main/research/comparison/Diversification_Paradox.pdf" data-hy="Հոդված (PDF, անգլերեն)">Read the paper (PDF)</a><a href="https://github.com/HHAK1/policy-event-tracker/tree/main/research/comparison" data-hy="Տվյալներ և մեթոդաբանություն">Data and methods</a></div>
</div><figure>
<figcaption data-hy="Ռուսաստանից նվազագույն հավելյալ ներմուծումը, մլն ԱՄՆ դոլար">Minimum additional imports from Russia, USD millions</figcaption>
<div style="display:flex;gap:8px;margin:16px 0">
<select id="mixCountry" aria-label="Country / Երկիր" style="flex:1;min-width:0;padding:8px;font-size:16px;color:#102f3a;background:white">
<option value="ARM" data-hy="Հայաստան">Armenia</option><option value="GEO" data-hy="Վրաստան">Georgia</option><option value="MDA" data-hy="Մոլդովա">Moldova</option><option value="KGZ" data-hy="Ղրղզստան">Kyrgyzstan</option>
</select><select id="mixYear" aria-label="Year / Տարի" style="padding:8px;font-size:16px;color:#102f3a;background:white"><option>2025</option><option>2024</option><option>2023</option></select></div>
<div aria-live="polite">
<p><span data-hy="Փոխարինման նպատակային ծավալը">Replacement target</span> <b id="mixTotal"></b></p>
"""
for i, (en, hy) in enumerate(
    [
        ("No extra ceiling", "Առանց հավելյալ սահմանաչափի"),
        ("Strict ceiling", "Խիստ սահմանաչափ"),
        ("Ceiling raised 5%", "Սահմանաչափն ավելացված է 5%-ով"),
        ("Ceiling raised 10%", "Սահմանաչափն ավելացված է 10%-ով"),
    ]
):
    a += f'<p><span data-hy="{hy}">{en}</span> <b id="mixValue{i}"></b></p><div style="background:#ffffff18"><div id="mixBar{i}" style="height:10px;background:#56d5b6"></div></div>\n'
a += """</div><small data-hy="Նպատակը տվյալ երկրի ու տարվա հնարավոր առավելագույն համամասնական փոխարինման 90%-ն է։ Սանդղակի վերին սահմանը տվյալ ընտրանքի խիստ սահմանաչափն է։">The target equals 90% of maximum proportional replacement for that country and year. Each bar uses the selected case’s strict ceiling as its full scale.</small>
</figure></div></article>
"""
rows = {
    r["reporter"]
    + r["year"]: [
        float(r[x])
        for x in ("target", "cap", "free_min", "balanced_min", "slack5", "slack10")
    ]
    for r in csv.DictReader((root / "results/primary.csv").read_text().splitlines())
}
js = """// mix start
const mixData=DATA;
function drawMix(){
 const get=id=>document.getElementById(id);
 const [total,cap,...orders]=mixData[(get('mixCountry').value||'ARM')+(get('mixYear').value||'2025')];
 const num=x=>lang==='hy'?x.toFixed(2).replace('.',','):x.toFixed(2);
 get('mixTotal').textContent=num(total);
 orders.forEach((v,i)=>{get('mixValue'+i).textContent=num(v);get('mixBar'+i).style.width=Math.min(100,v*100/cap)+'%'});
}
for(const id of ['mixCountry','mixYear'])document.getElementById(id).addEventListener('change',drawMix);
drawMix();
// mix end
""".replace("DATA", json.dumps(rows))
if '<article id="comparison">' in html:
    html = (
        html[: html.index('<article id="comparison">')]
        + html[html.index('<article id="tradeoff">') :]
    )
    html = (
        html[: html.index("// mix start")]
        + html[html.index("// mix end") + len("// mix end\n") :]
    )
else:
    html = html.replace(
        '<a href="#tradeoff"',
        '<a href="#comparison" data-hy="Երկրներ">Countries</a><a href="#tradeoff"',
        1,
    )
page.write_text(
    html.replace('<article id="tradeoff">', a + '<article id="tradeoff">').replace(
        "// frontier start", js + "// frontier start"
    )
)
