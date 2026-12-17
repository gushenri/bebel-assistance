"""Conexão OAuth local explícita, fora do agente. Nunca imprime credenciais."""
import argparse
import base64
import hashlib
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import secrets
import sys
import time
from urllib.parse import parse_qs, urlencode, urlparse
import webbrowser

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'backend'))
import httpx2
from app.integrations import google_calendar as google


def validate_callback(path, expected_state):
    parsed = urlparse(path)
    params = parse_qs(parsed.query)
    if parsed.path != '/callback' or params.get('state') != [expected_state]:
        raise ValueError('Callback ou state inválido.')
    if 'error' in params or len(params.get('code', [])) != 1 or not params['code'][0]:
        raise ValueError('Autorização recusada ou código ausente.')
    return params['code'][0]


def connect():
    config = google.client_config()
    state, verifier = secrets.token_urlsafe(32), secrets.token_urlsafe(64)
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b'=').decode()
    result = {}

    class Callback(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            try:
                result['code'] = validate_callback(self.path, state)
                status, message = 200, b'Autorizacao recebida. Volte ao terminal.'
            except ValueError:
                status, message = 400, b'Callback invalido ou autorizacao recusada.'
            self.send_response(status)
            self.send_header('Content-Type', 'text/plain')
            self.send_header('Cache-Control', 'no-store')
            self.end_headers()
            self.wfile.write(message)

    with HTTPServer(('127.0.0.1', 0), Callback) as server:
        server.timeout = 1
        redirect = f'http://127.0.0.1:{server.server_port}/callback'
        url = 'https://accounts.google.com/o/oauth2/v2/auth?' + urlencode({
            'client_id': config['client_id'], 'redirect_uri': redirect, 'response_type': 'code',
            'scope': google.SCOPE, 'access_type': 'offline', 'prompt': 'consent', 'state': state,
            'code_challenge': challenge, 'code_challenge_method': 'S256'})
        if not webbrowser.open(url):
            raise ValueError('Não foi possível abrir o navegador.')
        print('Autorize a leitura de eventos no navegador. Prazo: 180 segundos.')
        deadline = time.monotonic() + 180
        while 'code' not in result and time.monotonic() < deadline:
            server.handle_request()
        if 'code' not in result:
            raise ValueError('Autorização não concluída no prazo.')
    with httpx2.Client(timeout=10, trust_env=False, follow_redirects=False) as client:
        response = client.post(google.TOKEN_URL, data=config | {
            'code': result['code'], 'code_verifier': verifier, 'redirect_uri': redirect,
            'grant_type': 'authorization_code'})
        response.raise_for_status()
        google.save_tokens(google.checked_tokens(response.json()))
    print('Conexão salva. A fonte Google ainda exige BEBEL_CALENDAR_SOURCE=google.')


def revoke():
    tokens = google.read_private('token.json')
    with httpx2.Client(timeout=10, trust_env=False, follow_redirects=False) as client:
        response = client.post(google.REVOKE_URL, data={'token': tokens['refresh_token']})
        response.raise_for_status()
    (google.private_directory() / 'token.json').unlink()
    print('Permissão revogada e tokens locais removidos.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['connect', 'revoke'])
    args = parser.parse_args()
    try:
        connect() if args.action == 'connect' else revoke()
    except (OSError, KeyError, TypeError, ValueError, httpx2.HTTPError):
        print('Operação não concluída. Confira credentials.json, permissões, conexão e consentimento. Segredos não foram exibidos.', file=sys.stderr)
        sys.exit(1)
