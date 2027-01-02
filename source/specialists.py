"""Small advisory text classifier. Frozen fictional corpus, no downloads or tools."""
from collections import Counter
import math
import re

TRAINING = {
    'backup': ('backup restore recovery drill failed', 'restore copy backup unavailable'),
    'access': ('permission change account access request', 'access role approval account'),
    'visibility': ('missing telemetry source signal', 'unknown status missing monitoring telemetry')
}

def tokens(text):
    return re.findall('[a-z]+', text.lower())

def classify(text):
    if not isinstance(text,str) or len(text)>1024:
        raise ValueError('Expected short sample text')
    counts={k:Counter(tokens(' '.join(rows))) for k,rows in TRAINING.items()}
    vocab=set().union(*counts.values())
    words=[t for t in tokens(text) if t in vocab]
    if not words:
        return 'manual review'
    scores=sorted((sum(math.log((c[t]+1)/(c.total()+len(vocab))) for t in words),k)
                  for k,c in counts.items())
    if scores[-1][0]-scores[-2][0]<0.2:
        return 'manual review'
    return scores[-1][1]

def advisory(report):
    item=report['evidence'][0]
    return dict(model='local multinomial naive Bayes v1',decision='advisory only',
                topic=classify(item['kind'].replace('_',' ')+' '+item['next']))

def connect_offer(job,recipient):
    """Minimum disclosure within the same company and client. Never dispatch."""
    if job['status']!='released' or recipient['status']!='approved' or (
        recipient['company'],recipient['client'])!=(job['company'],job['client']) or (
        recipient['id']==job['worker']):
        raise ValueError('Out of scope')
    return dict(sender=job['worker'],recipient=recipient['id'],reference=job['checksum'],
                capability='read summary',summary=job['report']['output'])

