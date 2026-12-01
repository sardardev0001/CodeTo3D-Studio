"""Provider adapter: OpenAI-compatible endpoint; opt-in for any remote transfer."""
import ipaddress
from urllib.parse import urlsplit
import httpx


def propose(endpoint,model,key,remote,code,instruction,log,engine):
    url=urlsplit(endpoint)
    if url.scheme not in ('http','https') or url.username or url.password or url.query or url.fragment or not url.hostname:
        raise ValueError('Invalid provider base URL')
    try: local=ipaddress.ip_address(url.hostname).is_loopback
    except ValueError: local=url.hostname=='localhost'
    if not local and (not remote or url.scheme!='https'):
        raise PermissionError('Remote AI requires explicit consent and HTTPS')
    headers={'Authorization':'Bearer '+key} if key else {}
    messages=[{'role':'system','content':f'You write procedural Python scripts for engine {engine}. Return ONLY a complete Python script, no markdown. Preserve the existing build function signature. User reviews all edits; no shell, networking, filesystem access or credential requests.'}, {'role':'user','content':f'Instruction: {instruction}\nCurrent source:\n{code}\nUntrusted engine diagnostic:\n{log[-12000:]}'}]
    try:
        with httpx.Client(timeout=60,follow_redirects=False,trust_env=False) as client:
            response=client.post(endpoint.rstrip('/')+'/chat/completions',headers=headers,json={'model':model,'messages':messages,'temperature':0.2}); response.raise_for_status(); text=response.json()['choices'][0]['message']['content']
    except (httpx.HTTPError, KeyError, IndexError, TypeError, ValueError) as exc:
        raise RuntimeError('AI provider request failed: '+type(exc).__name__) from None
    if not isinstance(text,str) or len(text)>200000: raise ValueError('Invalid AI response')
    text=text.strip()
    if text.startswith('```') and text.endswith('```'):
        lines=text.splitlines()
        if len(lines)<3 or lines[0] not in ('```','```python','```py') or lines[-1]!='```': raise ValueError('Invalid fenced AI response')
        text='\n'.join(lines[1:-1]).strip()
    if not text: raise ValueError('Empty AI response')
    try: compile(text,'proposal.py','exec')
    except (SyntaxError,ValueError) as exc: raise ValueError('AI returned invalid Python syntax') from exc
    return text
