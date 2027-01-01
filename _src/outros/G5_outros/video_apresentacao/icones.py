import re, subprocess, sys
H="/Users/pedro/Codigos/apps/linguado/node_modules/@heroicons/react/24"
def svg(nome, estilo, cor):
    js=open(f"{H}/{estilo}/{nome}Icon.js").read()
    ds=re.findall(r'd: "([^"]*)"', js)
    if estilo=="outline":
        ps="".join(f'<path stroke-linecap="round" stroke-linejoin="round" d="{d}"/>' for d in ds)
        return f'<svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="#{cor}">{ps}</svg>'
    ps="".join(f'<path fill-rule="evenodd" clip-rule="evenodd" d="{d}"/>' for d in ds)
    return f'<svg xmlns="http://www.w3.org/2000/svg" fill="#{cor}" viewBox="0 0 24 24">{ps}</svg>'
for nome,estilo,cor in [("Users","outline","7E22CE"),("Clock","outline","7E22CE"),("CalendarDays","outline","7E22CE"),
    ("User","solid","7E22CE"),("Fire","solid","7E22CE"),("Briefcase","solid","581C87"),("CheckCircle","solid","7E22CE"),
    ("User","solid","FFFFFF"),("Banknotes","outline","D8B4FE"),("Scale","outline","D8B4FE"),("MapPin","solid","7E22CE")]:
    f=f"icones/{nome}-{estilo}-{cor}"
    open(f+".svg","w").write(svg(nome,estilo,cor))
    subprocess.run(["/opt/homebrew/bin/rsvg-convert","-w","256","-h","256",f+".svg","-o",f+".png"],check=True)
print("ok")
