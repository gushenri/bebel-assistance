"""Google Calendar REST somente leitura. Sem retentativas ou persistência de eventos."""
import json
import os
import stat
import tempfile
import time
from datetime import datetime, time as midnight
from pathlib import Path
from zoneinfo import ZoneInfo

import httpx2
from app.tools.tasks import ToolError

SCOPE = 'https://www.googleapis.com/auth/calendar.events.readonly'
TOKEN_URL = 'https://oauth2.googleapis.com/token'
REVOKE_URL = 'https://oauth2.googleapis.com/revoke'
EVENTS_URL = 'https://www.googleapis.com/calendar/v3/calendars/primary/events'
PRIVATE_DIR = Path(__file__).resolve().parents[3] / 'data' / 'google'


def private_directory():
    if PRIVATE_DIR.is_symlink() or PRIVATE_DIR.parent.is_symlink():
        raise ValueError('Diretório privado inválido.')
    PRIVATE_DIR.mkdir(mode=0o700, parents=True, exist_ok=True)
    info = PRIVATE_DIR.stat()
    if info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) != 0o700:
        raise ValueError('Diretório de credenciais deve pertencer ao usuário e ter modo 700.')
    return PRIVATE_DIR


def read_private(name):
    path = private_directory() / name
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(fd) as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) != 0o600:
            raise ValueError('Credenciais exigem arquivo regular privado (600).')
        return json.load(stream)


def save_tokens(tokens):
    directory = private_directory()
    fd, name = tempfile.mkstemp(dir=directory)
    try:
        with os.fdopen(fd, 'w') as stream:
            json.dump(tokens, stream)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(name, directory / 'token.json')
    finally:
        if os.path.exists(name):
            os.unlink(name)


def client_config():
    config = read_private('credentials.json')['installed']
    # Endpoints são constantes, nunca herdados do arquivo ou do modelo.
    return {'client_id': config['client_id'], 'client_secret': config['client_secret']}


def checked_tokens(body, previous=None):
    if body.get('token_type', '').lower() != 'bearer':
        raise ValueError('Tipo de token inválido.')
    scopes = body.get('scope', '').split()
    if scopes != [SCOPE] and set(scopes) != {SCOPE}:
        raise ValueError('Permissão de leitura não confirmada ou escopos adicionais.')
    token = body['access_token']
    expires = body['expires_in']
    if not isinstance(token, str) or not token or type(expires) is not int or expires <= 0:
        raise ValueError('Token inválido.')
    refresh = body.get('refresh_token') or (previous or {}).get('refresh_token')
    if not isinstance(refresh, str) or not refresh:
        raise ValueError('Refresh token ausente; autorize novamente.')
    return {'access_token': token, 'refresh_token': refresh, 'expires_at': time.time() + expires, 'scope': SCOPE}


def access_token(client):
    tokens = read_private('token.json')
    if tokens.get('scope') != SCOPE:
        raise ValueError('Permissão inválida.')
    if tokens['expires_at'] <= time.time() + 60:
        response = client.post(TOKEN_URL, data=client_config() | {
            'grant_type': 'refresh_token', 'refresh_token': tokens['refresh_token']})
        response.raise_for_status()
        body = response.json()
        # Google pode omitir scope na renovação; preserva a concessão validada.
        body.setdefault('scope', tokens['scope'])
        tokens = checked_tokens(body, tokens)
        save_tokens(tokens)
    return tokens['access_token']


def query_google_events(query):
    try:
        zone = ZoneInfo(query.fuso)
        start, end = [datetime.combine(datetime.fromisoformat(v).date(), midnight.min, zone).isoformat()
                      for v in (query.data_inicio, query.data_fim)]
        params = {'timeMin': start, 'timeMax': end, 'timeZone': query.fuso,
                  'singleEvents': 'true', 'showDeleted': 'false', 'orderBy': 'startTime',
                  'maxResults': 100, 'fields': 'timeZone,nextPageToken,items(id,summary,start,end,status,recurringEventId)'}
        rows = []
        # O prazo externo continua ativo; cada operação tem timeout e não há retries.
        with httpx2.Client(timeout=4, trust_env=False, follow_redirects=False) as client:
            token = access_token(client)
            for _ in range(3):
                response = client.get(EVENTS_URL, params=params, headers={'Authorization': f'Bearer {token}'})
                response.raise_for_status()
                body = response.json()
                calendar_zone = body['timeZone']
                ZoneInfo(calendar_zone)
                for item in body.get('items', []):
                    if item.get('status') == 'cancelled':
                        continue
                    all_day = 'date' in item['start']
                    if all_day:
                        first, last = item['start']['date'], item['end']['date']
                        if datetime.fromisoformat(last) <= datetime.fromisoformat(first):
                            raise ValueError('Intervalo inválido.')
                    else:
                        a, b = (datetime.fromisoformat(item[k]['dateTime']) for k in ('start', 'end'))
                        if a.tzinfo is None or b.tzinfo is None or b <= a:
                            raise ValueError('Horário inválido.')
                        first, last = a.astimezone(zone).isoformat(), b.astimezone(zone).isoformat()
                    title = item.get('summary', '(sem título)')
                    if not isinstance(title, str) or len(title) > 1000 or not isinstance(item['id'], str):
                        raise ValueError('Evento inválido.')
                    rows.append({'id': item['id'], 'titulo': title, 'inicio': first, 'fim': last,
                                 'dia_inteiro': all_day, 'serie': item.get('recurringEventId')})
                if not body.get('nextPageToken'):
                    return {'source': 'Google Calendar (agenda principal, somente leitura)',
                            'fuso': query.fuso, 'fuso_agenda': calendar_zone,
                            'data_inicio': query.data_inicio, 'data_fim': query.data_fim, 'events': rows}
                params['pageToken'] = body['nextPageToken']
            raise ToolError('Agenda excede o limite de 3 páginas; consulte um período menor. Nenhum resultado parcial foi apresentado.')
    except ToolError:
        raise
    except (OSError, KeyError, TypeError, ValueError, httpx2.HTTPError):
        raise ToolError('Google Calendar indisponível ou autorização inválida. Confira a conexão; nenhuma repetição foi feita.') from None
