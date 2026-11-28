import re,json
from pathlib import Path
def parse(s):
 t=re.findall(r'"(?:\\.|[^"\\])*"|[^\s()"]+|[()]',s); stack=[]; root=None
 for x in t:
  if x=='(':
   a=[]
   if stack:stack[-1].append(a)
   else:root=a
   stack.append(a)
  elif x==')':stack.pop()
  else:stack[-1].append(x)
 assert not stack
 return root
def kids(a,k):return [x for x in a if isinstance(x,list) and x and x[0]==k]
def get(a,k):return next(iter(kids(a,k)),None)
def val(a,k,d=None):
 x=get(a,k);return unq(x[1]) if x else d
def unq(x):return json.loads(x) if isinstance(x,str) and x.startswith('"') else x
def q(x):return json.dumps(str(x),ensure_ascii=False)
def prop(a,k):return next((x for x in kids(a,'property') if unq(x[1])==k),None)
def ref(a):return unq(prop(a,'Reference')[2]) if prop(a,'Reference') else None
def dump(a,depth=0):
 if not isinstance(a,list):return a
 s='('; multiline=any(isinstance(x,list) for x in a)
 for i,x in enumerate(a):
  if isinstance(x,list):s+='\n'+'\t'*(depth+1)+dump(x,depth+1)
  else:s+=(' ' if i else '')+x
 return s+ ('\n'+'\t'*depth if multiline else '')+')'
