"""本地项目记忆。只在启用的项目挂钩；整理检查不创建目录，不删原件。"""
import argparse
import hashlib
import json
import os
import sqlite3
import subprocess
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from uuid import UUID, uuid4

ROOT = Path.cwd().resolve()
KEY = hashlib.sha256(os.path.normcase(str(ROOT)).encode()).hexdigest()
VAULT = Path.home()/'.claude'/'workflow-private'/KEY
DB = VAULT/'memory.db'
DOCS = ['PROJECT_PLAN.md','HANDOVER.md','PROGRESS.md','CODE_MAP.md','CHANGELOG.md']
PRIVATE = ['.workflow-private','项目历史']


def private_dir():
    dest = VAULT.resolve()
    if dest.is_relative_to(ROOT) or any((p/'.git').exists() for p in [dest,*dest.parents]):
        raise ValueError('私库落在项目或 Git 内，停止写入')
    VAULT.mkdir(parents=True,exist_ok=True)


def connect(write=False):
    if not write:
        return sqlite3.connect(DB.as_uri()+'?mode=ro',uri=True)
    private_dir()
    db = sqlite3.connect(DB,timeout=10)
    db.executescript('''
    CREATE TABLE IF NOT EXISTS messages(sid TEXT,id TEXT,body TEXT,PRIMARY KEY(sid,id));
    CREATE TABLE IF NOT EXISTS decisions(id TEXT PRIMARY KEY,body TEXT NOT NULL);
    CREATE TRIGGER IF NOT EXISTS immutable_update BEFORE UPDATE ON decisions BEGIN SELECT RAISE(ABORT,'只追加'); END;
    CREATE TRIGGER IF NOT EXISTS immutable_delete BEFORE DELETE ON decisions BEGIN SELECT RAISE(ABORT,'只追加'); END;
    ''')
    return db


def insert(db, sid, mid, role, blocks, stamp):
    body=json.dumps(dict(session_id=sid,id=mid,role=role,content=blocks,timestamp=stamp),ensure_ascii=False)
    old=db.execute('SELECT body FROM messages WHERE sid=? AND id=?',(sid,mid)).fetchone()
    if old and old[0]!=body:
        raise ValueError('原文编号冲突：'+mid)
    if not old:
        db.execute('INSERT INTO messages VALUES(?,?,?)',(sid,mid,body))


def hook(event):
    if event.get('agent_id') or event.get('agent_type') or not event.get('transcript_path'):
        return
    if Path(event['cwd']).resolve()!=ROOT:
        raise ValueError('项目不一致')
    path=Path(event['transcript_path']).resolve()
    sid=str(UUID(event['session_id']))
    if path.name!=sid+'.jsonl' or path.parent.parent!=(Path.home()/'.claude/projects').resolve():
        raise ValueError('来源不属于本机主会话')
    errors=0
    with path.open('rb') as src, connect(True) as db:
        for line in src:
            try:
                r=json.loads(line)
            except ValueError:
                errors+=1
                continue
            role=r.get('type'); msg=r.get('message') or {}
            if role not in ('user','assistant') or msg.get('role')!=role or r.get('sessionId')!=sid:
                continue
            if any(r.get(k) for k in ('isSidechain','agentId','isMeta','isCompactSummary','isApiErrorMessage','interruptedMessageId')):
                continue
            if not r.get('cwd') or not Path(r['cwd']).resolve().is_relative_to(ROOT) or msg.get('model')=='<synthetic>':
                continue
            if role=='user' and not ((r.get('origin') or {}).get('kind')=='human' or r.get('turnOrigin')=='human' or r.get('promptSource') in ('typed','queued')):
                continue
            blocks=msg.get('content',[])
            if isinstance(blocks,str): blocks=[dict(type='text',text=blocks)]
            blocks=[b for b in blocks if b.get('type')=='text' or (role=='user' and b.get('type')=='image')]
            if blocks: insert(db,sid,str(UUID(r['uuid'])),role,blocks,r['timestamp'])
    if errors: raise ValueError(f'{errors} 行无法解析，下次重扫')


def records():
    if DB.exists():
        with connect() as db:
            for body, in db.execute('SELECT body FROM messages'):
                yield json.loads(body)


def search(query,role):
    hits=[]; q=query.lower()
    for r in records():
        if role and r['role']!=role: continue
        text=' '.join(b.get('text','') for b in r['content'])
        pos=text.lower().find(q)
        if pos<0 and not r['id'].startswith(q): continue
        hits.append((r['timestamp'],r['session_id'],r['id'],r['role'],text[max(0,pos-30):pos+100]))
    for hit in sorted(hits,reverse=True)[:5]: print(*hit)
    print('匹配',len(hits))


def decisions():
    if not DB.exists(): return []
    with connect() as db:
        return [json.loads(s) for s, in db.execute('SELECT body FROM decisions ORDER BY rowid')]


def decide(args):
    kind,topic,summary,reason,source,parent=args
    if kind not in ('确定','补充','调整','撤销','恢复','纠错') or not all(x.strip() for x in args): raise ValueError('字段不完整')
    if parent=='-' and kind!='确定': raise ValueError('需关联原决策')
    if not any(r['role']=='user' and r['session_id']+'/'+r['id']==source for r in records()): raise ValueError('未核实用户原话编号')
    data=dict(kind=kind,topic=topic,summary=summary,reason=reason,source=source,parent=parent,confirmed_by='用户')
    with connect(True) as db:
        db.execute('BEGIN IMMEDIATE')
        if parent!='-' and not db.execute('SELECT 1 FROM decisions WHERE id=?',(parent,)).fetchone(): raise ValueError('找不到关联决策')
        for key,body in db.execute('SELECT id,body FROM decisions'):
            if data.items()<=json.loads(body).items(): print('已有',key); return
        key='D-'+uuid4().hex
        db.execute('INSERT INTO decisions VALUES(?,?)',(key,json.dumps(dict(data,id=key,at=datetime.now(timezone.utc).isoformat()),ensure_ascii=False)))
        print(key)


def check():
    issues=[]; docs={}
    for name in DOCS:
        p=ROOT/name
        if not p.is_file(): issues.append('缺 '+name)
        else: docs[name]=len(p.read_text(encoding='utf-8-sig'))
    print('文档字符数',docs)
    if sum(docs.get(k,0) for k in DOCS[:4])>3000: print('建议检查是否拆出专题，不自动裁剪')
    if DB.exists():
        with connect() as db:
            if db.execute('PRAGMA integrity_check').fetchone()[0]!='ok': issues.append('私库异常')
    ids=set(); missing=0
    for r in records():
        ids.add(r['session_id']+'/'+r['id'])
        for b in r['content']:
            if b['type']=='image' and not b.get('source'): missing+=1
    hist=decisions(); keys=set()
    for d in hist:
        if d['source'] not in ids or (d['parent']!='-' and d['parent'] not in keys): issues.append('失联 '+d['id'])
        keys.add(d['id'])
    if missing: issues.append(f'缺图 {missing}')
    size=sum(f.stat().st_size for f in VAULT.rglob('*') if f.is_file())
    print('消息',len(ids),'决策',len(hist),'本地档案 MiB',round(size/1048576,2))
    if size>256*1048576: print('建议核对冷数据占用，快照本身不会释放空间')
    if any((p/'.git').exists() for p in [ROOT,*ROOT.parents]):
        tracked=subprocess.check_output(['git','ls-files','-z','--',*PRIVATE]).split(b'\0')
        if any(tracked): issues.append('已跟踪或暂存私档，暂停提交，勿擅改历史')
        for name in PRIVATE:
            if (ROOT/name).exists() and subprocess.run(['git','check-ignore','-q','--',name+'/probe']).returncode: issues.append('未隔离 '+name)
    else: print('非 Git 项目')
    for msg in issues: print(msg)
    if issues: sys.exit(1)


def snapshot():
    private_dir()
    dest=VAULT/(uuid4().hex+'.zip'); sums={}
    with zipfile.ZipFile(dest,'x',zipfile.ZIP_DEFLATED) as z:
        def add(key,raw):
            z.writestr(key,raw); sums[key]=hashlib.sha256(raw).hexdigest()
        for name in DOCS:
            if (ROOT/name).is_symlink(): raise ValueError("快照不跟随文档链接")
            if (ROOT/name).is_file(): add(name,(ROOT/name).read_bytes())
        if DB.exists():
            with connect() as src, sqlite3.connect(':memory:') as cp:
                src.backup(cp); add('memory.sql',('\n'.join(cp.iterdump())).encode())
        add('manifest.json',json.dumps(sums).encode())
    with zipfile.ZipFile(dest) as z:
        for k,v in sums.items():
            if hashlib.sha256(z.read(k)).hexdigest()!=v: raise ValueError('快照校验失败')
    print('已验证快照，未移除原件',dest)


def main():
    parser=argparse.ArgumentParser(); sub=parser.add_subparsers(dest='cmd',required=True)
    for name in ('check','inspect','snapshot','hook','history'): sub.add_parser(name)
    p=sub.add_parser('search'); p.add_argument('query'); p.add_argument('--role',choices=['user','assistant'])
    sub.add_parser('decide').add_argument('fields',nargs=6)
    a=parser.parse_args()
    if a.cmd in ('check','inspect'): check()
    elif a.cmd=='search': search(a.query,a.role)
    elif a.cmd=='decide': decide(a.fields)
    elif a.cmd=='history':
        for d in decisions(): print(json.dumps(d,ensure_ascii=False))
    elif a.cmd=='snapshot': snapshot()
    elif a.cmd=='hook': hook(json.load(sys.stdin.buffer))

if __name__=='__main__': main()
