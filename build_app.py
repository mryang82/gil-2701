# 공개 앱 만들기: 길잡이 본문을 비밀번호로 암호화해서 index.html에 넣는다.
# 비밀번호는 환경 변수 APP_PW로만 받는다(파일·저장소에 적지 않는다). 본문 평문은 저장소에 두지 않는다.
# 방식: PBKDF2-HMAC-SHA256(반복 ITER회)로 256비트 키를 만들고 AES-256-GCM으로 본문 전체를 암호화.
# 브라우저(Web Crypto)가 비밀번호로 같은 키를 만들어 풀고, 맞으면 그 기기에 키를 기억해 다시 묻지 않는다.
import sys, re, os, json, base64, hashlib
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
ITER = 2000000
src, dst = sys.argv[1], sys.argv[2]
pw = os.environ["APP_PW"]
s = open(src, encoding='utf-8').read()
for w in ('재원', '[임의]'):
    assert w not in s, w
assert not re.search(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[a-z]{2,}', s), 'email'
a = '<meta name="robots" content="noindex,nofollow">'
assert s.count(a) == 1
s = s.replace(a, a + '<link rel="manifest" href="manifest.webmanifest"><meta name="theme-color" content="#0d6b8c">'
              '<link rel="apple-touch-icon" href="icon-192.png"><meta name="apple-mobile-web-app-capable" content="yes">')
s += "\n<script>if('serviceWorker' in navigator){navigator.serviceWorker.register('sw.js').catch(function(){})}</script>\n"
salt, iv = os.urandom(16), os.urandom(12)
key = hashlib.pbkdf2_hmac('sha256', pw.encode(), salt, ITER, 32)
ct = AESGCM(key).encrypt(iv, s.encode('utf-8'), None)
b64 = lambda b: base64.b64encode(b).decode()
shell = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lock.html'), encoding='utf-8').read()
out = shell.replace('%%META%%', json.dumps({"s": b64(salt), "i": b64(iv), "n": ITER})).replace('%%CT%%', b64(ct))
assert pw not in out
open(dst + '/index.html', 'w', encoding='utf-8').write(out)
print(hashlib.sha256(out.encode()).hexdigest(), len(out))
