#!/usr/bin/env python3
import os, re, sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

class Text(HTMLParser):
    VOID = {"area","base","br","col","embed","hr","img","input","link",
            "meta","param","source","track","wbr"}
    def __init__(self):
        super().__init__(); self.parts=[]; self.skip_stack=[]; self.links=[]
    def handle_starttag(self, tag, attrs):
        attr_names = {k for k, _v in attrs}
        if self.skip_stack:
            if tag not in self.VOID: self.skip_stack.append(tag)
        elif tag in ("script","style","header","footer") or \
                "data-search-overlay" in attr_names:
            if tag not in self.VOID: self.skip_stack.append(tag)
        for k,v in attrs:
            if k in ("href","src") and v: self.links.append(v)
    def handle_endtag(self, tag):
        if tag in self.skip_stack:
            while self.skip_stack:
                if self.skip_stack.pop() == tag: break
    def handle_data(self, d):
        if not self.skip_stack and d.strip(): self.parts.append(d.strip())

pages=[]
for dirpath,_,files in os.walk(ROOT):
    if "scripts" in dirpath or "tests" in dirpath: continue
    for f in files:
        if f.endswith(".html"): pages.append(os.path.join(dirpath,f))
pages.sort()
broken=0; refs=0; texts={}
for p in pages:
    src=open(p,encoding="utf-8").read()
    t=Text(); t.feed(src)
    rel=os.path.relpath(p,ROOT)
    words=len(" ".join(t.parts).split())
    words_list=re.findall(r"[a-z0-9]+", " ".join(t.parts).lower())
    texts[rel]=set(tuple(words_list[i:i+5]) for i in range(len(words_list)-4))
    print(f"{rel}: {words} words")
    for link in t.links:
        if link.startswith(("http","mailto:","tel:","#","data:")): continue
        refs+=1
        target=os.path.normpath(os.path.join(os.path.dirname(p), link.split("#")[0].split("?")[0]))
        if link.endswith("/") or link in ("./","../"):
            target=os.path.join(target,"index.html")
        if not os.path.exists(target):
            broken+=1; print("  BROKEN", link)
# similarity between tool pages (main vocabulary jaccard)
tools=[r for r in texts if "generator" in r or "upside" in r]
worst=(0,"")
for i,a in enumerate(tools):
    for b in tools[i+1:]:
        j=len(texts[a]&texts[b])/max(1,len(texts[a]|texts[b]))
        if j>worst[0]: worst=(j,f"{a} vs {b}")
print(f"pages={len(pages)} refs={refs} broken={broken}")
print(f"max tool-page similarity (5-word shingles)={worst[0]:.2%} {worst[1]}")
sys.exit(1 if broken else 0)
