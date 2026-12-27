# 공개 앱 만들기: 공개판 길잡이(guide_public.html)에 앱 설정만 붙인다. 개인정보는 넣지 않는다.
import sys, re, hashlib
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
for w in ('재원', '[임의]'):
    assert w not in s, w
assert not re.search(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[a-z]{2,}', s), 'email'
a = '<meta name="robots" content="noindex,nofollow">'
assert s.count(a) == 1
s = s.replace(a, a + '<link rel="manifest" href="manifest.webmanifest"><meta name="theme-color" content="#0d6b8c">'
              '<link rel="apple-touch-icon" href="icon-192.png"><meta name="apple-mobile-web-app-capable" content="yes">')
s += "\n<script>if('serviceWorker' in navigator){navigator.serviceWorker.register('sw.js').catch(function(){})}</script>\n"
open(dst + '/index.html', 'w', encoding='utf-8').write(s)
print(hashlib.sha256(s.encode()).hexdigest(), len(s))
