import os, json, re, base64, sys
from urllib.request import Request, urlopen
from urllib.error import HTTPError

branch = os.environ['GITHUB_REF_NAME']
match = re.search(r'(?<![A-Za-z0-9])([A-Z][A-Z0-9]+-\d+)(?![A-Za-z0-9])', branch)
if not match:
    print('Rama sin clave Jira. No se realizaron llamadas a Jira.')
    sys.exit(0)
key = match.group(1)
if os.environ.get('GITHUB_REF_TYPE') != 'branch':
    sys.exit(0)
required = ['JIRA_BASE_URL','JIRA_EMAIL','JIRA_API_TOKEN','JIRA_REVIEWER_ACCOUNT_ID']
for name in required:
    if not os.environ.get(name):
        sys.exit(f'Falta configurar {name}')
base = os.environ['JIRA_BASE_URL'].rstrip('/')
if not re.fullmatch(r'https://[a-zA-Z0-9-]+\.atlassian\.net', base):
    sys.exit('JIRA_BASE_URL debe ser la URL HTTPS del sitio Atlassian.')
auth = base64.b64encode((os.environ['JIRA_EMAIL']+':'+os.environ['JIRA_API_TOKEN']).encode()).decode()
def api(method, path, body=None):
    req = Request(base+'/rest/api/3/'+path, data=None if body is None else json.dumps(body).encode(), headers={'Authorization':'Basic '+auth,'Accept':'application/json','Content-Type':'application/json'}, method=method)
    try:
        with urlopen(req, timeout=30) as response:
            raw = response.read()
            return json.loads(raw) if raw else None
    except HTTPError as exc:
        sys.exit(f'Jira devolvió HTTP {exc.code} en {method} {path}. Revisa permisos y configuración.')
issue = 'issue/'+key
fields = api('GET', issue+'/editmeta')['fields']
review = [k for k,v in fields.items() if v.get('name') == 'Code Reviewer' and k.startswith('customfield_') and v.get('schema',{}).get('type') == 'user']
if len(review)!=1:
    sys.exit('Debe existir exactamente un campo editable Code Reviewer de usuario único.')
status = api('GET', issue+'?fields=status')['fields']['status']['name']
transition = None
if status.casefold() != 'code review':
    options = api('GET', issue+'/transitions')['transitions']
    matches = [t for t in options if t['to']['name'].casefold() == 'code review']
    if len(matches)!=1:
        sys.exit('No existe una transición única disponible hacia Code Review.')
    transition = matches[0]['id']
with open(os.environ['GITHUB_EVENT_PATH'], encoding='utf-8') as f:
    event = json.load(f)
commit = event.get('head_commit')
if not commit:
    sys.exit('Push sin commit principal.')
lines = ['Actualización automática desde GitHub', 'Autor: '+commit['author']['name'], 'Rama: '+branch, 'Mensaje: '+commit['message'], 'Commit: '+commit['url']]
content = []
for line in lines:
    for part in line.splitlines():
        if part:
            content.append({'type':'paragraph','content':[{'type':'text','text':part}]})
api('POST', issue+'/comment', {'body':{'type':'doc','version':1,'content':content}})
print('Comentario agregado.')
if transition:
    api('POST', issue+'/transitions', {'transition':{'id':transition}})
print('Estado Code Review.')
api('PUT', issue, {'fields':{review[0]:{'accountId':os.environ['JIRA_REVIEWER_ACCOUNT_ID']}}})
print('Code Reviewer asignado. Integración completada: '+key)
