import csv, sys, shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=shutil.which("chromium"))
    for lang in ["en", "hy"]:
        p = b.new_page(viewport={"width": 390, "height": 844})
        p.goto(Path(sys.argv[1]).resolve().as_uri() + "?lang=" + lang + "#comparison")
        assert p.locator("#comparison").evaluate("e=>e.scrollWidth<=e.clientWidth")
        with open("results/primary.csv") as f:
            rows = list(csv.DictReader(f))
        assert len(rows) == 12
        for r in rows:
            p.select_option("#mixCountry", r["reporter"])
            p.select_option("#mixYear", r["year"])
            for i, k in enumerate(
                ["free_min", "balanced_min", "slack5", "slack10", "target"]
            ):
                v = (
                    p.locator("#mixValue" + str(i) if i < 4 else "#mixTotal")
                    .inner_text()
                    .replace(",", ".")
                )
                assert abs(float(v) - float(r[k])) < 0.005001
        print(lang, "12 comparisons verified")
    b.close()
