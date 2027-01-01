import json
import sys


def compact(value):
    if value is None:
        return '—'
    if value < 1000:
        return str(value)
    return f'{value / 1000:.1f}'.removesuffix('.0') + 'K'


def input_total(usage):
    if usage.get('input_tokens') is None:
        return None
    return sum(usage.get(k) or 0 for k in (
        'input_tokens', 'cache_read_input_tokens', 'cache_creation_input_tokens'))


def prior_turn(data):
    # 只回看本会话末尾，跨过本轮所有工具调用，不写入任何会话内容。
    path = data.get('transcript_path')
    if not path:
        return None
    try:
        with open(path, 'rb') as stream:
            start = max(0, stream.seek(0, 2) - 2 * 1024 * 1024)
            stream.seek(start)
            lines = stream.read(2 * 1024 * 1024).splitlines()
    except OSError:
        return None
    before_prompt = False
    for line in reversed(lines[1:] if start else lines):
        if b'"user"' not in line and b'"assistant"' not in line:
            continue
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if not isinstance(row, dict) or row.get('isSidechain') or row.get('isMeta'):
            continue
        if row.get('sessionId') and data.get('session_id') and row['sessionId'] != data['session_id']:
            continue
        msg = row.get('message') or {}
        if row.get('type') == 'user' and row.get('promptSource') == 'typed':
            before_prompt = True
        elif before_prompt and row.get('type') == 'assistant':
            total = input_total(msg.get('usage') or {})
            if total is not None:
                return total
    return None


def render(data):
    model = data.get('model') or {}
    name = model.get('display_name') or model.get('id') or '当前模型'
    name = ''.join(char for char in name if char.isprintable())
    window = data.get('context_window') or {}
    usage = window.get('current_usage') or {}
    percent = window.get('used_percentage')
    used = input_total(usage)
    if used is None:
        return f'{name} │ 上下文 等待用量数据'
    previous = prior_turn(data)
    delta = ''
    if previous is not None:
        change = used - previous
        sign = '+' if change >= 0 else '-'
        delta = f' ({sign}{compact(abs(change))})'

    if used >= 200000:
        color, hint = '91', '建议新开会话'
    elif used >= 150000:
        color, hint = '38;5;208', '建议存档'
    elif used >= 100000:
        color, hint = '93', '注意消耗'
    else:
        color, hint = '92', '正常'
    ratio = f' │ 压缩窗口 {percent:.0f}%' if percent is not None else ''
    return f'{name} │ \033[{color}m上下文 {compact(used)}{delta}{ratio} │ {hint}\033[0m'


if __name__ == '__main__':
    try:
        result = render(json.load(sys.stdin.buffer))
    except (ValueError, TypeError, AttributeError, OverflowError):
        result = '上下文 暂无数据'
    sys.stdout.buffer.write((result + '\n').encode('utf-8'))
