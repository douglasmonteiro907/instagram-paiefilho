import json,subprocess,importlib.util,re
src=open('mock.py').read(); src=src[:src.index('from PIL import Image\nimport json')]
exec(src)
esc='background:radial-gradient(ellipse at 74% 45%,#3b3015 0,#14110a 48%,#0a0a0a 78%)'
K=lambda s:f'<img src="site/img/kit.webp" style="{s}">'
itens=['Produto no Ar em 7 Dias','Comandos Copia e Cola','Mapa da Segunda Venda','Checkout Sem Erro','Cola de Bolso','Bônus: Grupo VIP no WhatsApp']
S={
'topo':(952,270,f'''<div style="position:absolute;inset:0;border-radius:14px;overflow:hidden;{esc}">
 <div style="position:absolute;left:38px;top:50%;transform:translateY(-50%);width:400px;color:#f6eeda"><div class="t" style="font-size:36px;line-height:1.1">Faça dinheiro na internet <span style="color:#e6c45c">vendendo o que você já sabe.</span></div><div style="margin-top:14px;font-size:16px;font-weight:600;color:#d8ceb2">Seu produto à venda em 7 dias.</div></div>
 {K('position:absolute;right:14px;top:17px;width:492px')}</div>'''),
'celular':(390,300,f'''<div style="position:absolute;inset:0;{esc.replace('74% 45%','50% 70%')}"><div class="t" style="position:absolute;left:16px;right:16px;top:20px;text-align:center;color:#f6eeda;font-size:23px;line-height:1.15;white-space:nowrap">Faça dinheiro na internet<br><span style="color:#e6c45c">vendendo o que você já sabe.</span></div>{K('position:absolute;left:8px;top:84px;width:374px')}</div>'''),
'lateral':(263,520,f'''<div style="position:absolute;inset:0;border-radius:14px;background:#fff;border:1px solid #eadfc4;padding:22px 18px"><div class="t" style="font-size:21px;margin-bottom:16px">Você está levando</div><div style="display:grid;gap:13px;font-size:14px;line-height:1.25">{''.join(f'<div class="ck">{i}</div>' for i in itens)}</div>
 <div style="border-top:1px solid #eadfc4;margin:22px 0 20px"></div>
 <div style="width:112px;height:112px;margin:0 auto;border-radius:50%;background:linear-gradient(145deg,#F6E3A6,#C79B34 55%,#E8CB7A);box-shadow:inset 0 0 0 5px #fff,0 0 0 3px #D4AF37;display:grid;place-content:center;text-align:center;font-weight:800;font-size:13px"><span style="font-size:46px;line-height:.95">7</span>DIAS</div>
 <div class="t" style="text-align:center;font-size:18px;margin-top:16px">O risco é meu.</div><div style="text-align:center;font-size:14px;line-height:1.45;margin-top:7px;color:#3a3426">Se achar que não valeu, eu devolvo 100% do seu dinheiro.</div></div>'''),
'produto':(300,250,f'<div class="tela"></div><div style="position:absolute;left:0;top:31px;zoom:.4">{laptop(22,20,706)}</div>'),
}
for n,(w,h,c) in S.items(): open(f'm-{n}.html','w').write(f'<meta charset=utf-8><style>{css}</style><div class="cena" style="width:{w}px;height:{h}px">{c}</div>')
subprocess.run(['node','shot.js',json.dumps([[n,*S[n][:2]] for n in S])],check=True)
from PIL import Image
W=Image.new('RGB',(1300,860),'#EFF1F3')
for n,x,y in(('topo',0,0),('celular',0,290),('produto',420,290),('lateral',980,0)):
    q=Image.open(f'm-{n}.png').convert('RGBA');q.save(f'ck/{n}.png');q=q.resize(S[n][:2],Image.LANCZOS);W.paste(q,(x,y),q)
W.save('ck.jpg')
