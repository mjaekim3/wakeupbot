"""Restore only an explicitly paused Supabase project; no third-party packages."""
import json
import os
import re
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

TRANSITIONAL = {'COMING_UP', 'RESTORING', 'RESTARTING', 'GOING_DOWN'}

class BotError(Exception):
    pass

def api(method, ref, token, suffix=''):
    request = Request('https://api.supabase.com/v1/projects/' + ref + suffix,
                      data=b'{}' if method == 'POST' else None, method=method,
                      headers={'Authorization': 'Bearer ' + token,
                               'Content-Type': 'application/json'})
    # Never retry POST: a timeout may mean restoration was already accepted.
    for attempt in range(3 if method == 'GET' else 1):
        try:
            with urlopen(request, timeout=25) as response:
                raw = response.read()
                return json.loads(raw) if raw else {}
        except HTTPError as error:
            if method == 'GET' and (error.code == 429 or error.code >= 500) and attempt < 2:
                time.sleep(5 * (attempt + 1))
                continue
            raise BotError(f'Management API HTTP {error.code}. Check token permissions, project ref and Supabase status.') from None
        except (URLError, TimeoutError):
            if method == 'GET' and attempt < 2:
                time.sleep(5 * (attempt + 1))
                continue
            raise BotError('Network request failed. Restore POST was not retried; check project status before retrying.') from None
        except (ValueError, OSError):
            raise BotError('Invalid API response or connection error.') from None

def status(ref, token):
    result = api('GET', ref, token)
    value = result.get('status') if isinstance(result, dict) else None
    if not isinstance(value, str) or not re.fullmatch(r'[A-Z_]+', value):
        raise BotError('Project response has no valid status.')
    return value

def run(ref, token, dry_run=False, get_status=status, request=api, sleep=time.sleep):
    current = get_status(ref, token)
    print('Project status:', current)
    if current == 'ACTIVE_HEALTHY':
        return 'Already active; no restore requested.'
    if current == 'INACTIVE':
        if dry_run:
            return 'Dry run: paused project found; no restore requested.'
        request('POST', ref, token, '/restore')
        print('Restore requested once. Waiting for ACTIVE_HEALTHY.')
    elif current not in TRANSITIONAL:
        raise BotError('Unexpected/unhealthy status: ' + current + '. Manual inspection required; no restore requested.')
    else:
        if dry_run:
            return 'Dry run: transition in progress; no restore requested.'
        print('Transition already in progress; no duplicate restore requested.')
    for _ in range(30):
        sleep(20)
        current = get_status(ref, token)
        print('Project status:', current)
        if current == 'ACTIVE_HEALTHY':
            return 'Project is ACTIVE_HEALTHY.'
        if current not in TRANSITIONAL | {'INACTIVE'}:
            raise BotError('Unexpected status during restoration: ' + current)
    raise BotError('Project is not ACTIVE_HEALTHY after 10 minutes. Inspect dashboard; no further restore was sent.')

def main():
    ref = os.environ.get('SUPABASE_PROJECT_REF', '').strip()
    token = os.environ.get('SUPABASE_ACCESS_TOKEN', '').strip()
    if not re.fullmatch(r'[a-z0-9]{20}', ref):
        raise BotError('Set SUPABASE_PROJECT_REF to the 20-character project ref.')
    if not token:
        raise BotError('SUPABASE_ACCESS_TOKEN is missing or empty. Add the Supabase Management API token '
                       'as an Actions repository secret in Settings → Secrets and variables → Actions.')
    if '\n' in token or '\r' in token:
        raise BotError('SUPABASE_ACCESS_TOKEN must be a single-line Supabase Management API token.')
    result = run(ref, token, os.environ.get('DRY_RUN', 'false').lower() == 'true')
    print(result)
    summary = os.environ.get('GITHUB_STEP_SUMMARY')
    if summary:
        with open(summary, 'a', encoding='utf-8') as output:
            output.write('### Supabase wakeup bot\n' + result + '\n')

if __name__ == '__main__':
    try:
        main()
    except BotError as error:
        if os.environ.get('GITHUB_ACTIONS') == 'true':
            message = str(error).replace('%', '%25').replace('\r', '%0D').replace('\n', '%0A')
            print(f'::error title=Supabase auto restore::{message}')
        else:
            print('ERROR:', str(error), file=sys.stderr)
        sys.exit(1)
