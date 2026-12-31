import os
#!/usr/bin/env python3
"""Gera o site da Aquarela (pasta ../site) a partir dos textos em conteudo/.

Cada arquivo .md tem um cabeçalho simples entre linhas '---':
  titulo, descricao, tipo (pagina|servico|profissao|artigo|ferramenta), slug,
  ordem, publicado (AAAA-MM-DD), atualizado (AAAA-MM-DD), autora, fontes (uma por linha com '- ').
Perguntas frequentes: seção '## Perguntas frequentes' com '### Pergunta' e o texto da resposta.

Uso: python3 build.py   (precisa do pacote 'markdown')
"""
import json, os, re, shutil, html
from pathlib import Path
import markdown

RAIZ = Path(__file__).resolve().parent
SAIDA = Path(os.environ["SITE_SAIDA"]) if os.environ.get("SITE_SAIDA") else RAIZ.parent / "site"
DOMINIO = "https://aquarelacontabil.com.br"
NOME = "Aquarela Assessoria Contábil"
CFG = json.loads((RAIZ / "config.json").read_text(encoding="utf-8"))
if os.environ.get("SITE_INDEXAR") == "1": CFG["indexar"] = True

SECOES = {"servico": ("servicos", "Serviços"), "profissao": ("para-quem", "Para quem atendemos"),
          "artigo": ("artigos", "Artigos"), "ferramenta": ("ferramentas", "Ferramentas")}


def ler(p: Path):
    t = p.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n(.*)", t, re.S)
    meta, corpo = {}, t
    if m:
        cab, corpo = m.group(1), m.group(2)
        chave = None
        for linha in cab.splitlines():
            if re.match(r"^\s*- ", linha) and chave:
                meta.setdefault(chave, []).append(linha.strip()[2:].strip())
            elif ":" in linha:
                chave, v = linha.split(":", 1)
                chave = chave.strip(); v = v.strip()
                meta[chave] = v if v else []
    meta["corpo"] = corpo.strip()
    meta.setdefault("tipo", "pagina")
    meta.setdefault("slug", p.stem)
    return meta


def url_de(m):
    if m["tipo"] == "pagina":
        return "" if m["slug"] == "inicio" else f"{m['slug']}/"
    return f"{SECOES[m['tipo']][0]}/{m['slug']}/"


def faq_de(corpo):
    """Extrai '## Perguntas frequentes' → lista de (pergunta, resposta em texto)."""
    m = re.search(r"^## Perguntas frequentes\s*\n(.*?)(?=^## |\Z)", corpo, re.S | re.M)
    if not m:
        return []
    itens = re.split(r"^### ", m.group(1), flags=re.M)[1:]
    out = []
    for it in itens:
        q, _, a = it.partition("\n")
        a = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", a).strip()
        a = re.sub(r"[*_`]", "", a)
        out.append((q.strip(), " ".join(a.split())))
    return out


def fdata(iso):
    if not iso:
        return ""
    a, m, d = iso.split("-")
    meses = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]
    return f"{int(d)} de {meses[int(m) - 1]} de {a}"


def md(texto):
    h = markdown.markdown(texto, extensions=["tables", "sane_lists", "attr_list"])
    # links externos abrem em nova aba e não passam referência
    h = re.sub(r'<a href="(https?://(?!aquarelacontabil)[^"]+)"', r'<a href="\1" target="_blank" rel="noopener"', h)
    # tabelas roláveis no celular
    h = h.replace("<table>", '<div class="tabela"><table>').replace("</table>", "</table></div>")
    return h


def rel(de_url, para_url):
    """Caminho relativo entre duas páginas (funciona na prévia e no domínio)."""
    prof = de_url.count("/")
    return ("../" * prof) + para_url


def whats(cfg):
    n = re.sub(r"\D", "", cfg.get("whatsapp", ""))
    if n:
        return f"https://wa.me/{n}"
    return "mailto:" + cfg.get("email", "") + "?subject=" + "Contato pelo site".replace(" ", "%20")


def tem_zap(cfg):
    return bool(re.sub(r"\D", "", cfg.get("whatsapp", "")))


def pagina(m, todas, menu):
    u = url_de(m)
    base = "../" * u.count("/")
    titulo = m.get("titulo", NOME)
    titulo_tag = titulo if m["slug"] == "inicio" else f"{titulo} | Aquarela Contabilidade"
    desc = m.get("descricao", "")
    canon = f"{DOMINIO}/{u}"
    corpo = m["corpo"]
    # trechos especiais: {{lista:artigo}} etc.
    def lista(tipo, limite=None):
        itens = sorted([x for x in todas if x["tipo"] == tipo], key=lambda x: (-int(x.get("ordem", 0) or 0), x.get("titulo", "")))
        if tipo == "artigo":
            itens = sorted(itens, key=lambda x: x.get("atualizado") or x.get("publicado") or "", reverse=True)
        if limite:
            itens = itens[:limite]
        cards = "".join(f'<a class="card" href="{base}{url_de(x)}"><b>{html.escape(x["titulo"])}</b><span>{html.escape(x.get("descricao", ""))}</span>'
                        + (f'<small>Atualizado em {fdata(x.get("atualizado") or x.get("publicado"))}</small>' if tipo == "artigo" else "")
                        + "</a>" for x in itens)
        return f'<div class="cards">{cards}</div>'
    corpo = re.sub(r"\{\{lista:(\w+)(?::(\d+))?\}\}", lambda g: "\n\n" + lista(g.group(1), int(g.group(2)) if g.group(2) else None) + "\n\n", corpo)
    corpo = corpo.replace("{{whatsapp}}", whats(CFG)).replace("{{zap_rotulo}}", "Fale no WhatsApp" if tem_zap(CFG) else "Escreva para a gente")
    conteudo = md(corpo)
    conteudo = re.sub(r'href="/([^"]*)"', lambda g: f'href="{base}{g.group(1)}"', conteudo)
    # cabeçalho do artigo
    topo = ""
    if m["tipo"] == "artigo":
        at = m.get("atualizado") or m.get("publicado")
        topo = (f'<p class="meta">Por {html.escape(m.get("autora", "Equipe Aquarela"))} · '
                f'publicado em {fdata(m.get("publicado"))}' + (f' · atualizado em {fdata(at)}' if at and at != m.get("publicado") else "") + "</p>")
    fontes = m.get("fontes") or []
    if isinstance(fontes, str):
        fontes = [fontes]
    bloco_fontes = ""
    if fontes:
        li = "".join(f"<li>{md(f)[3:-4]}</li>" for f in fontes)
        bloco_fontes = f'<section class="fontes"><h2>Fontes</h2><ul>{li}</ul></section>'
    secao = SECOES.get(m["tipo"])
    trilha = ""
    if secao:
        trilha = f'<nav class="trilha" aria-label="Você está em"><a href="{base}">Início</a> › <a href="{base}{secao[0]}/">{secao[1]}</a></nav>'
    # dados estruturados
    ld = [{"@context": "https://schema.org", "@type": "AccountingService", "name": NOME, "url": DOMINIO + "/",
           "email": CFG.get("email"), "telephone": CFG.get("telefone") or None, "image": DOMINIO + "/img/logo-colorido.png",
           "areaServed": CFG.get("area", "São Paulo, SP"),
           "address": {"@type": "PostalAddress", "addressLocality": CFG.get("cidade", "São Paulo"), "addressRegion": "SP", "addressCountry": "BR",
                       **({"streetAddress": CFG["endereco"]} if CFG.get("endereco") else {})},
           "sameAs": [CFG["instagram"]] if CFG.get("instagram") else []}]
    if m["tipo"] == "artigo":
        ld.append({"@context": "https://schema.org", "@type": "Article", "headline": titulo, "description": desc,
                   "datePublished": m.get("publicado"), "dateModified": m.get("atualizado") or m.get("publicado"),
                   "author": {"@type": "Organization", "name": NOME}, "publisher": {"@type": "Organization", "name": NOME},
                   "mainEntityOfPage": canon, "inLanguage": "pt-BR"})
    faq = faq_de(m["corpo"])
    if faq:
        ld.append({"@context": "https://schema.org", "@type": "FAQPage",
                   "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]})
    if secao:
        ld.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Início", "item": DOMINIO + "/"},
            {"@type": "ListItem", "position": 2, "name": secao[1], "item": f"{DOMINIO}/{secao[0]}/"},
            {"@type": "ListItem", "position": 3, "name": titulo, "item": canon}]})
    ld_txt = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False, default=lambda o: None)}</script>' for x in ld)
    nav = "".join(f'<a href="{base}{href}"{" aria-current=\"page\"" if href == u or (href and u.startswith(href)) else ""}>{rot}</a>' for rot, href in menu)
    scripts = "".join(f'<script src="{base}{s}" defer></script>' for s in (m.get("scripts") or []) if s) if m.get("scripts") else ""
    if isinstance(m.get("scripts"), str):
        scripts = f'<script src="{base}{m["scripts"]}" defer></script>'
    zap = whats(CFG)
    zap = zap if tem_zap(CFG) else base + "contato/"
    zap_rot = "Fale no WhatsApp" if tem_zap(CFG) else "Fale conosco"
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(titulo_tag)}</title>
<meta name="description" content="{html.escape(desc)}">{chr(10)+'<meta name="robots" content="noindex, nofollow">' if CFG.get("indexar") is False else ""}
<link rel="canonical" href="{canon}">
<meta property="og:type" content="{'article' if m['tipo'] == 'artigo' else 'website'}">
<meta property="og:title" content="{html.escape(titulo)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{DOMINIO}/img/og.png">
<meta property="og:locale" content="pt_BR">
<link rel="icon" href="{base}img/simbolo.png">
<link rel="preload" href="{base}fontes/Inter-Regular.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{base}estilo.css">
{ld_txt}
</head>
<body class="t-{m['tipo']}">
<a class="pular" href="#conteudo">Pular para o conteúdo</a>
<header class="topo"><div class="faixa">
<a class="marca" href="{base}" aria-label="Aquarela Assessoria Contábil — início"><img src="{base}img/logo-colorido.png" alt="" width="44" height="44"><span><b>Aquarela</b><small>assessoria contábil</small></span></a>
<nav class="menu" aria-label="Principal">{nav}</nav>
<a class="botao zap" href="{zap}">{zap_rot}</a>
</div></header>
<main id="conteudo" class="faixa">
{trilha}
<article class="texto">
{'' if m.get('h1')=='oculto' else '<h1>'+html.escape(titulo)+'</h1>'}
{topo}
{conteudo}
{bloco_fontes}
</article>
</main>
<footer class="rodape"><div class="faixa">
<div><b>{NOME}</b><br>{html.escape(CFG.get('cidade', 'São Paulo'))}, SP{(' · ' + html.escape(CFG['crc'])) if CFG.get('crc') else ''}<br><a href="mailto:{CFG.get('email')}">{CFG.get('email')}</a>{(' · ' + html.escape(CFG['telefone'])) if CFG.get('telefone') else ''}</div>
<div><a href="{base}servicos/">Serviços</a> · <a href="{base}para-quem/">Para quem atendemos</a> · <a href="{base}ferramentas/">Ferramentas</a> · <a href="{base}artigos/">Artigos</a> · <a href="{base}sobre/">Sobre</a> · <a href="{base}contato/">Contato</a>{(' · <a href="' + CFG['instagram'] + '" target="_blank" rel="noopener">Instagram</a>') if CFG.get('instagram') else ''}</div>
<div class="aviso">Os textos deste site são informativos e não substituem a orientação para o caso de cada empresa.</div>
</div></footer>
{scripts}
</body>
</html>
"""


def main():
    todas = [ler(p) for p in sorted((RAIZ / "conteudo").rglob("*.md"))]
    todas = [m for m in todas if str(m.get("rascunho", "")).lower() != "sim"]
    menu = [("Serviços", "servicos/"), ("Para quem", "para-quem/"), ("Ferramentas", "ferramentas/"), ("Artigos", "artigos/"), ("Sobre", "sobre/"), ("Contato", "contato/")]
    if SAIDA.exists():
        shutil.rmtree(SAIDA)
    SAIDA.mkdir(parents=True)
    for d in ("img", "fontes", "js"):
        if (RAIZ / d).exists():
            shutil.copytree(RAIZ / d, SAIDA / d)
    shutil.copy(RAIZ / "estilo.css", SAIDA / "estilo.css")
    urls = []
    for m in todas:
        u = url_de(m)
        destino = SAIDA / u / "index.html" if u else SAIDA / "index.html"
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(pagina(m, todas, menu), encoding="utf-8")
        urls.append((u, m.get("atualizado") or m.get("publicado") or CFG.get("data_site")))
    # sitemap e robots
    sm = "".join(f"<url><loc>{DOMINIO}/{u}</loc>{f'<lastmod>{d}</lastmod>' if d else ''}</url>" for u, d in urls)
    (SAIDA / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>\n', encoding="utf-8")
    (SAIDA / "robots.txt").write_text("User-agent: *\nDisallow: /\n" if CFG.get("indexar") is False else f"User-agent: *\nAllow: /\n\nSitemap: {DOMINIO}/sitemap.xml\n", encoding="utf-8")
    (SAIDA / "404.html").write_text(pagina({"titulo": "Página não encontrada", "descricao": "", "tipo": "pagina", "slug": "404",
                                             "corpo": "Esta página não existe ou mudou de endereço. Veja os [artigos](/artigos/) ou [fale com a gente](/contato/)."}, todas, menu)
                                     .replace('href="../', 'href="/'), encoding="utf-8")
    print(f"{len(todas)} páginas geradas em {SAIDA}")


if __name__ == "__main__":
    main()
