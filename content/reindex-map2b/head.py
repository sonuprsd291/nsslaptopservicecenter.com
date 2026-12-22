S="https://www.nsslaptopservicecenter.com"
a=lambda p,t:f'<a href="{S}{p}">{t}</a>'
R=lambda part,b,t:a(f"/replacement-cost/laptop-{part}/{b}/" if b else f"/replacement-cost/laptop-{part}/",t)
B=lambda b,c,t:a(f"/service/laptop-repair/{b}/{c}/",t)
L=lambda c,l,t:a(f"/service/laptop-repair/{c}/{l}/",t)
C=lambda c,t:a(f"/service/laptop-repair/{c}/",t)
O=lambda c,t:a(f"/location/{c}/",t)
DL="97113 08884"; ND="97113 73851"; GG="78384 99542"; PN="97113 08600"; TH="84548 69184"
P=[]
def add(id,row,path,demand,title,desc,intro,ph,prob,wh,why,faq):
  P.append(dict(id=id,row=row,path=path,demand=demand,title=title,desc=desc,intro=intro,ph=ph,prob=prob,wh=wh,why=why,faq=faq))
