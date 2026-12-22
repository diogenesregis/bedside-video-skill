# -*- coding: utf-8 -*-
"""Busca no banco GRATIS do Magnific (musica e efeitos). A chave vem do cofre do sistema na hora e nunca e impressa
(Windows: Gerenciador de Credenciais, pelo keyring | Mac: Keychain), ou da variavel MAGNIFIC_API_KEY.
Uso: banco.py musica 'mood=happy&genre=Children'  |  banco.py sfx 'whoosh'  |  banco.py baixa_sfx <id> <saida.mp3>  |  banco.py baixa_musica <id> <saida.mp3>"""
import json, os, subprocess, sys, urllib.request, urllib.parse


def chave():
    k = os.environ.get('MAGNIFIC_API_KEY')
    if k: return k.strip()
    try:
        import keyring
        for usuario in ('bedside', os.environ.get('USERNAME') or os.environ.get('USER') or ''):
            k = keyring.get_password('magnific-api-key', usuario)
            if k: return k.strip()
    except Exception:
        pass
    if sys.platform == 'darwin':
        r = subprocess.run(['security', 'find-generic-password', '-s', 'magnific-api-key', '-w'], capture_output=True, text=True)
        if r.returncode == 0 and r.stdout.strip(): return r.stdout.strip()
    raise SystemExit('chave do Magnific nao encontrada. Guarde uma vez com:  python -m keyring set magnific-api-key bedside  (cola a chave quando pedir)')


def get(url):
    h = {'X-Magnific-API-Key': chave(), 'Accept': 'application/json'}
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=60))


def baixa(url, saida):
    r = get(url)
    u = (r.get('data') or r).get('url') or (r.get('data') or r).get('download_url') or (r.get('data') or r).get('signed_url')
    if not u:
        print('sem url', json.dumps(r)[:300]); sys.exit(1)
    urllib.request.urlretrieve(u, saida); print('ok', saida)


if __name__ == '__main__':
    modo = sys.argv[1]
    if modo == 'musica':
        r = get('https://api.magnific.com/v1/music?' + sys.argv[2] + '&limit=30')
        for x in (r.get('data') or r.get('results') or []):
            print(x['id'], '|', x['title'], '|', x.get('time'), '|', ','.join(g['name'] for g in x.get('genres', [])), '|', ','.join(m['name'] for m in x.get('moods', [])), '| prem', x.get('is_premium'), '| pop', x.get('popularity'))
        if not (r.get('data') or r.get('results')): print(json.dumps(r)[:400])
    elif modo == 'sfx':
        r = get('https://api.magnific.com/v1/sound-effects?' + urllib.parse.urlencode({'q': sys.argv[2], 'limit': 20}))
        for x in (r.get('results') or r.get('data') or []):
            print(x['id'], '|', x['title'], '|', (x.get('category') or {}).get('name'), '| prem', x.get('is_premium'), '| pop', x.get('popularity'))
    elif modo == 'baixa_sfx':
        baixa(f'https://api.magnific.com/v1/sound-effects/{sys.argv[2]}/download', sys.argv[3])
    elif modo == 'baixa_musica':
        baixa(f'https://api.magnific.com/v1/music/{sys.argv[2]}/download', sys.argv[3])
