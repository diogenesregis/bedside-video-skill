# -*- coding: utf-8 -*-
"""Busca no banco GRATIS do Magnific (musica e efeitos). A chave vem do Keychain na hora e nunca e impressa.
Uso: banco.py musica 'mood=happy&genre=Children'  |  banco.py sfx 'whoosh'  |  banco.py baixa_sfx <id> <saida.mp3>  |  banco.py baixa_musica <id> <saida.mp3>"""
import json, subprocess, sys, urllib.request, urllib.parse
KEY = subprocess.run(['security', 'find-generic-password', '-s', 'magnific-api-key', '-w'], capture_output=True, text=True).stdout.strip()
H = {'X-Magnific-API-Key': KEY, 'Accept': 'application/json'}


def get(url):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=60))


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
