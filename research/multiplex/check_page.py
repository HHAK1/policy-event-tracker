from playwright.sync_api import sync_playwright
from pathlib import Path
import csv, sys, shutil

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=shutil.which("chromium"))
    for locale in ["en", "hy"]:
        p = b.new_page(viewport={"width": 390, "height": 844})
        errors = []
        p.on("pageerror", lambda e: errors.append(str(e)))
        p.goto(Path(sys.argv[1]).resolve().as_uri() + "?lang=" + locale + "#switching")
        assert p.locator("#switching").evaluate("e=>e.scrollWidth<=e.clientWidth+1")
        count = 0
        for file in ("stress", "robustness"):
            for r in csv.DictReader(open("results/" + file + ".csv")):
                if file == "robustness" and r["excluded"] != "M2711":
                    continue
                for name, value in [
                    ("Dir", r["direction"] if file == "stress" else "gas"),
                    ("Shock", r["shock"]),
                    ("Limits", r["start"] + "|" + r["scale"]),
                ]:
                    p.select_option("#flow" + name, value)
                for name, col in [
                    ("Total", "exposed"),
                    ("Moved", "shared"),
                    ("Gap", "gap"),
                ]:
                    val = p.locator("#flow" + name).inner_text().replace(",", ".")
                    assert abs(float(val) - float(r[col])) < 0.05001
                count += 1
        assert count == 96 and not errors, errors
        print(locale, count, "verified")
    b.close()
