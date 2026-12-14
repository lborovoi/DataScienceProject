"""Local audit helpers. Importing this module never calls an API."""
import hashlib
import json
import os
import platform
import sys
import uuid
from datetime import datetime, timezone
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

COURSE_COMMIT = 'd112231262c1a4f5ba9ed019e3cf940101e073f8'

def require_paid(kind):
    required = ['HW2_ALLOW_PAID_API']
    if kind == 'gpu':
        required.append('HW2_ALLOW_PAID_GPU')
    if any(os.environ.get(k) != 'YES' for k in required):
        raise RuntimeError('Paid calls blocked. Obtain explicit consent before setting: ' + ', '.join(required))

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

class Audit:
    def __init__(self, question, root='out/audit'):
        stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
        self.path = Path(root) / f'{question}-{stamp}-{uuid.uuid4().hex[:8]}'
        self.path.mkdir(parents=True, exist_ok=False)
        self.calls = []
        packages = {}
        for name in ['pydantic-ai-slim', 'pydantic', 'openai', 'nebius-serverless', 'requests']:
            try:
                packages[name] = version(name)
            except PackageNotFoundError:
                packages[name] = None
        self.write('manifest.json', dict(question=question, course_commit=COURSE_COMMIT,
            started_utc=datetime.now(timezone.utc).isoformat(), python=sys.version,
            platform=platform.platform(), packages=packages,
            files={str(p): digest(p) for p in Path('.').glob('*.py')}))

    def write(self, name, value):
        target = self.path / name
        temp = target.with_suffix(target.suffix + '.tmp')
        temp.write_text(json.dumps(value, indent=2, ensure_ascii=False, default=str), encoding='utf-8')
        temp.replace(target)

    def append(self, name, value):
        with (self.path / name).open('a', encoding='utf-8') as f:
            f.write(json.dumps(value, ensure_ascii=False, default=str) + '\n')
            f.flush()
            os.fsync(f.fileno())

    def callback(self, agent):
        from agent_utils import NamedCallback
        from pydantic_ai.messages import FunctionToolCallEvent
        audit = self

        class LoggedCallback(NamedCallback):
            async def print_function_calls(self, ctx, event):
                if hasattr(event, '__aiter__'):
                    async for sub in event:
                        await self.print_function_calls(ctx, sub)
                    return
                if isinstance(event, FunctionToolCallEvent):
                    row = dict(agent=self.agent_name, tool=event.part.tool_name,
                               args=event.part.args, tool_call_id=event.part.tool_call_id)
                    audit.calls.append(row)
                    audit.append('tool_calls.jsonl', row)
                await super().print_function_calls(ctx, event)
        return LoggedCallback(agent)

    def result(self, result):
        # Agent messages record model IDs, requests, retries and responses; no env/profile dump.
        (self.path / 'messages.json').write_bytes(result.all_messages_json())
        usage = result.usage
        if callable(usage):
            usage = usage()
        self.write('result.json', dict(output=result.output, usage=str(usage), tool_calls=len(self.calls)))

    def error(self, exc):
        # Do not persist exception text: SDK errors may include URLs or credentials.
        self.write('error.json', {'exception_type': type(exc).__name__})

def job_costs(rows, rate=2.07):
    """Course elapsed-time estimate, including all attempts; not a provider invoice."""
    n = sum(len(r['paths']) for r in rows)
    seconds = sum(r['seconds'] for r in rows)
    return dict(seconds=seconds, images=n, hourly_rate_usd=rate,
                job_cost_usd=seconds / 3600 * rate,
                cost_per_image_usd=seconds / 3600 * rate / n if n else None)

def judge_summary(rows, cases):
    """Separate agreement with reference from within-image repeatability."""
    per_case = {}
    for name, expected in cases.items():
        mine = [r for r in rows if r['case'] == name]
        valid = [r for r in mine if r.get('verdict') in ('PASS', 'RETRY')]
        counts = {v: sum(r.get('verdict') == v for r in valid) for v in ['PASS', 'RETRY']}
        pairs = len(valid) * (len(valid) - 1) // 2
        same = sum(n * (n - 1) // 2 for n in counts.values())
        per_case[name] = dict(reference=expected, counts=counts, calls=len(mine),
            errors=len(mine)-len(valid), matches=sum(r.get('verdict') == expected for r in mine),
            pairwise_agreement=same / pairs if pairs else None)
    return dict(calls=len(rows), matches=sum(r.get('verdict') == cases[r['case']] for r in rows),
        false_accepts=sum(r.get('verdict') == 'PASS' and cases[r['case']] == 'RETRY' for r in rows),
        false_rejects=sum(r.get('verdict') == 'RETRY' and cases[r['case']] == 'PASS' for r in rows),
        per_case=per_case)
