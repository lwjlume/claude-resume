"""只在系统临时目录模拟项目、私库和主会话。"""
from pathlib import Path
import json, os, sqlite3, subprocess, sys, tempfile, zipfile
from uuid import uuid4

script=Path(__file__).with_name('workflow.py').resolve()
ignore=Path('.gitignore').read_bytes()
with tempfile.TemporaryDirectory() as tmp:
    home=Path(tmp); root=home/'测试 项目'; root.mkdir()
    env=dict(os.environ,USERPROFILE=tmp,HOME=tmp,PYTHONUTF8='1')
    def run(*args,payload=None,code=0):
        result=subprocess.run([sys.executable,'-I','-X','utf8',str(script),*args],cwd=root,env=env,input=payload,capture_output=True,encoding='utf8')
        assert result.returncode==code,(args,result.stderr,result.stdout)
        return result.stdout.strip()
    def git(*args): return subprocess.check_output(['git',*args],cwd=root)
    git('init','-q'); (root/'.gitignore').write_bytes(ignore)
    for name in ['PROJECT_PLAN','PROGRESS','HANDOVER','CODE_MAP','CHANGELOG']:
        (root/(name+'.md')).write_text('回档，继续验证',encoding='utf8')
    sid=str(uuid4()); mid=str(uuid4()); path=home/'.claude/projects/test'/(sid+'.jsonl');path.parent.mkdir(parents=True)
    event=json.dumps(dict(cwd=str(root),session_id=sid,transcript_path=str(path)))
    row=dict(type='user',cwd=str(root),sessionId=sid,uuid=mid,turnOrigin='human',timestamp='2027-01-01',message=dict(role='user',content='方向变更'))
    path.write_text('\n'.join(map(json.dumps,[row,dict(row,isSidechain=True,uuid=str(uuid4()))])),encoding='utf8')
    for i in range(2): run('hook',payload=event)
    assert '匹配 1' in run('search','方向变更','--role','user')
    source=sid+'/'+mid; args=['decide','确定','验证','旧决定','用户确认',source,'-']; key=run(*args)
    assert key in run(*args); run('decide','纠错','验证','新决定','纠正记录',source,key)
    assert len(run('history').splitlines())==2
    def state():return {f:f.read_bytes() for f in home.rglob('*') if f.is_file()}
    before=state();run('inspect');assert before==state()
    run('snapshot'); z=next(home.rglob('*.zip'))
    with zipfile.ZipFile(z) as snap,sqlite3.connect(':memory:') as db:
        db.executescript(snap.read('memory.sql').decode());assert db.execute('select count(*) from decisions').fetchone()[0]==2
        assert db.execute('select count(*) from messages').fetchone()[0]==1
        try:db.execute('delete from decisions')
        except sqlite3.IntegrityError:pass
        else:raise AssertionError('允许删除')
    f=root/'.workflow-private/messages/测试.txt'; f.parent.mkdir(parents=True);f.write_text('private');git('add','.');assert not git('ls-files','--','.workflow-private');run('check');git('add','-f','.workflow-private/messages/测试.txt');assert '暂停提交' in run('check',code=1)
    print('通过：重复归档、排除旁支、跨进程查找、决策去重与纠错、只读体检、快照恢复、防删、Git 忽略与强制暂存报警')
