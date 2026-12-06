import sys

path = sys.argv[1] if len(sys.argv) > 1 else "index.html"
src = open(path, encoding="utf-8").read()
import os
if not os.path.exists(path + ".bak"):
    open(path + ".bak", "w", encoding="utf-8").write(src)


def rep(old, new):
    global src
    n = src.count(old)
    if n != 1:
        sys.exit("FAILED: found %d matches for: %s" % (n, old[:70]))
    src = src.replace(old, new)


# 1) version label
rep('<div class="hint">Walow AI Code v1.5</div>',
    '<div class="hint">Walow AI Code v1.6</div>')

# 2) settings checkbox
rep('<div id="testOut"></div>',
    '<label style="color:var(--text);margin-top:10px"><input type="checkbox" id="webOn" '
    'style="width:auto;margin-inline-end:8px;vertical-align:middle"> بحث الويب (مع Gemini فقط)</label>\n'
    '  <div id="testOut"></div>')

# 3) load / save the setting
old = '$("#imgOn").checked=LS.get("wac_imgs","1")!=="0";'
rep(old, old + '\n  $("#webOn").checked=LS.get("wac_web","1")!=="0";')

old = 'LS.set("wac_imgs",$("#imgOn").checked?"1":"0");'
rep(old, old + '\n  LS.set("wac_web",$("#webOn").checked?"1":"0");')

# 4) tell the model it can search
old = 'const list=chats.filter(c=>c!==cur&&c.history.length).sort((a,b)=>b.ts-a.ts).slice(0,15);'
rep(old,
    r'if(LS.get("wac_web","1")!=="0"&&getProv()==="gemini")t+="\n- بحث الويب مفعّل: ابحث في الإنترنت عندما يحتاج السؤال معلومات حديثة، وسيعرض التطبيق المصادر تحت إجابتك.";'
    + "\n  " + old)

# 5) enable Google Search grounding in the Gemini request
old = 'generationConfig:{temperature:mode==="chat"?0.8:0.4}};'
rep(old, old + '\n    if(LS.get("wac_web","1")!=="0")body.tools=[{google_search:{}}];')

# 6) collect sources from the stream
rep('let full="",blocked="";', 'let full="",blocked="",srcs=[];')

old = 'if(c&&c.content&&c.content.parts){for(const q of c.content.parts){if(q.text){full+=q.text;onText(full)}}}'
rep(old,
    'if(c&&c.groundingMetadata&&c.groundingMetadata.groundingChunks){for(const g of c.groundingMetadata.groundingChunks){const t=g.web&&(g.web.title||g.web.uri);if(t&&!srcs.includes(t))srcs.push(t)}}\n      '
    + old)

# 7) append the sources line to the answer
rep('return full;',
    r'if(srcs.length){full+="\n\n🔎 المصادر: "+srcs.slice(0,6).join(" · ");onText(full)}'
    + "\n  return full;")

open(path, "w", encoding="utf-8").write(src)
print("OK: patched " + path + " (backup: " + path + ".bak)")
