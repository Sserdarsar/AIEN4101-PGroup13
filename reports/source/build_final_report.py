"""final_report.md -> reports/PGroup13_Final_Report.pdf (WeasyPrint, same look as the earlier PGroup13 reports)."""
import re, sys
from pathlib import Path
import markdown
from weasyprint import HTML

here = Path(__file__).parent
md = (here / "final_report.md").read_text()
body = markdown.markdown(md, extensions=["tables"])
# images with a caption: <p><img alt="Figure n. ..." src=...></p> -> figure
body = re.sub(r'<p><img alt="([^"]*)" src="([^"]*)" ?/?></p>',
              lambda m: f'<figure><img src="{m.group(2)}"><figcaption>{m.group(1)}</figcaption></figure>', body)

body = body.replace('<h2>References</h2>\n<ul>', '<h2>References</h2>\n<ul class="refs">')
cover = """
<section class="cover">
  <div class="top">AIEN4101 Introduction to Data Science · Fall 2026</div>
  <h1 class="title">Electricity Consumption and Temperature in Türkiye</h1>
  <div class="subtitle">Final Report</div>
  <table class="team">
    <thead><tr><th>Group</th><th>Member</th><th>Student ID</th></tr></thead>
    <tbody>
      <tr><td rowspan="3">PGroup13</td><td>Hude El-Hilali</td><td>23INDE1002</td></tr>
      <tr><td>Ahmet Serdar Sarı</td><td>22COMP1051</td></tr>
      <tr><td>Hande Nur Uygun</td><td>24COMP1051</td></tr>
    </tbody>
  </table>
  <table class="meta">
    <tr><td>Course</td><td>AIEN4101 Introduction to Data Science</td></tr>
    <tr><td>Instructor</td><td>Dr. Emine Ekin</td></tr>
    <tr><td>Report</td><td>Final report (visualization milestone)</td></tr>
    <tr><td>Notebooks</td><td><code>01_data_collection</code> to <code>05_visualization</code></td></tr>
    <tr><td>Repository</td><td>github.com/Sserdarsar/AIEN4101-PGroup13</td></tr>
    <tr><td>Date</td><td>18 December 2026</td></tr>
  </table>
</section>
"""

css = """
@page { size: A4; margin: 20mm 18mm 20mm 18mm;
  @bottom-left { content: "AIEN4101 · PGroup13 · Final report"; font: 7.5pt Inter; color: #0072B2; }
  @bottom-right { content: counter(page); font: 8pt Inter; color: #E69F00; } }
@page :first { @bottom-left { content: none; } @bottom-right { content: none; } }
html { font-family: Inter, sans-serif; font-size: 9.6pt; line-height: 1.5; color: #222; }
h1, h2, h3 { font-family: "Inter Display", Inter, sans-serif; color: #111; }
h2 { font-size: 15pt; margin: 18pt 0 6pt; page-break-after: avoid; }
p { margin: 0 0 7pt; }
code { font-family: "DejaVu Sans Mono", monospace; font-size: 8pt; background: #f2f2f2; padding: 0 2pt; border-radius: 2pt; }
table { border-collapse: collapse; width: 100%; margin: 4pt 0 9pt; font-size: 8.6pt; page-break-inside: avoid; }
th { text-align: left; font-weight: 600; background: #f5f5f5; border-bottom: 1px solid #bbb; padding: 4pt 5pt; }
td { border-bottom: 1px solid #e4e4e4; padding: 3.5pt 5pt; vertical-align: top; }
ol { margin: 0 0 8pt 14pt; padding: 0; } li { margin-bottom: 3pt; }
ul { margin: 0 0 6pt 14pt; padding: 0; } ul li { margin-bottom: 1pt; }
ul.refs { font-size: 8.4pt; line-height: 1.4; }
h2 { break-after: avoid; }
figure { margin: 6pt 0 12pt; page-break-inside: avoid; }
figure img { display: block; max-width: 100%; max-height: 86mm; margin: 0 auto; }
figcaption { font-size: 8pt; color: #555; margin-top: 3pt; }
.cover { page-break-after: always; padding-top: 55mm; }
.cover .top { color: #0072B2; font-size: 10pt; font-weight: 500; letter-spacing: 0.2pt; }
.cover .title { font-size: 28pt; line-height: 1.2; margin: 10pt 0 6pt; }
.cover .subtitle { font-size: 16pt; color: #E69F00; font-weight: 600; margin-bottom: 36pt; }
.cover table.team { width: 75%; font-size: 10.5pt; margin-bottom: 24pt; }
.cover table.team td, .cover table.team th { padding: 6pt 8pt; }
.cover table.team td[rowspan] { font-weight: 600; vertical-align: middle; }
.cover table.meta { width: 75%; font-size: 9.5pt; }
.cover table.meta td { border: none; padding: 2.5pt 8pt 2.5pt 0; }
.cover table.meta td:first-child { color: #777; width: 26%; }
"""

html = f"<!doctype html><html><head><meta charset='utf-8'><style>{css}</style></head><body>{cover}{body}</body></html>"
out = Path(sys.argv[1]) if len(sys.argv) > 1 else here.parent / "PGroup13_Final_Report.pdf"
HTML(string=html, base_url=str(here.parent / "figures" / "final")).write_pdf(out)
print("wrote", out)
