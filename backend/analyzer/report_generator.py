import csv, io
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

def summary(loops):
    safe=sum(x["classification"] == "Likely Parallelizable" for x in loops)
    return {"totalLoops":len(loops), "safeLoops":safe, "unsafeLoops":len(loops)-safe, "parallelizablePercentage":round(100*safe/len(loops),1) if loops else 0}
def csv_report(report):
    out=io.StringIO(); writer=csv.writer(out); writer.writerow(["Loop","Line","Classification","Reason"])
    for x in report["loops"]: writer.writerow([x["loopId"],x["line"],x["classification"],x["reason"]])
    return out.getvalue()
def pdf_report(report, path):
    c=canvas.Canvas(str(path), pagesize=letter); y=750; c.setFont("Helvetica-Bold",16); c.drawString(50,y,"Fortran Loop Parallelization Report"); y-=30
    c.setFont("Helvetica",10); c.drawString(50,y,f"File: {report['fileName']}"); y-=18
    s=report["summary"]; c.drawString(50,y,f"Loops: {s['totalLoops']}  Safe: {s['safeLoops']}  Unsafe: {s['unsafeLoops']}"); y-=30
    for x in report["loops"]:
        c.drawString(50,y,f"Loop {x['loopId']} (line {x['line']}): {x['classification']}"); y-=14; c.drawString(65,y,x['reason'][:100]); y-=24
        if y < 60: c.showPage(); y=750
    c.save()
