"""The single local page served by the workbench HTTP API.

It is deliberately plain: a list of operations on the left, a form and the raw
result on the right. No framework, no build step, no decoration.
"""

WORKBENCH_PAGE = """<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>AI Research Workbench</title>
<style>
  :root { --ink:#1c2b36; --muted:#5c6b76; --line:#d7dee4; --bg:#f7f9fa; --accent:#24476b; }
  * { box-sizing: border-box; }
  body { margin:0; font:14px/1.55 "Segoe UI", "Microsoft YaHei", system-ui, sans-serif;
         color:var(--ink); background:var(--bg); }
  header { padding:14px 20px; background:var(--accent); color:#fff; display:flex;
           align-items:baseline; gap:16px; }
  header h1 { margin:0; font-size:16px; font-weight:600; }
  header span { font-size:12px; opacity:.85; }
  main { display:grid; grid-template-columns:340px 1fr; height:calc(100vh - 51px); }
  nav { border-right:1px solid var(--line); overflow:auto; background:#fff; }
  nav button { display:block; width:100%; text-align:left; padding:9px 14px;
               border:0; border-bottom:1px solid var(--line); background:none;
               font:inherit; color:inherit; cursor:pointer; }
  nav button:hover { background:#eef3f7; }
  nav button.active { background:#e3ecf4; font-weight:600; }
  nav .risk { float:right; font-size:11px; color:var(--muted); }
  nav .risk.medium { color:#a05a00; }
  section { padding:18px 22px; overflow:auto; }
  h2 { margin:0 0 4px; font-size:15px; }
  .desc { color:var(--muted); margin:0 0 14px; }
  .meta { font-size:12px; color:var(--muted); margin:0 0 16px; }
  .meta code { background:#eef3f7; padding:1px 5px; border-radius:3px; }
  label { display:block; margin:0 0 10px; font-size:13px; }
  label input { display:block; width:100%; margin-top:3px; padding:6px 8px;
                border:1px solid var(--line); border-radius:3px; font:inherit; }
  button.run { padding:7px 18px; border:0; border-radius:3px; background:var(--accent);
               color:#fff; font:inherit; cursor:pointer; }
  button.run:disabled { opacity:.5; cursor:default; }
  pre { background:#fff; border:1px solid var(--line); border-radius:3px; padding:12px;
        overflow:auto; font-size:12px; line-height:1.5; white-space:pre-wrap; }
  .note { font-size:12px; color:var(--muted); border-left:3px solid var(--line);
          padding-left:10px; margin:0 0 16px; }
  .error { color:#a02020; }
</style>
</head>
<body>
<header>
  <h1>AI Research Workbench</h1>
  <span>本地只读检视 · 审批与发布须在命令行由人完成</span>
</header>
<main>
  <nav id="list"></nav>
  <section>
    <h2 id="title">选择一个操作</h2>
    <p class="desc" id="desc"></p>
    <p class="meta" id="meta"></p>
    <p class="note">本页只能调用服务端登记的操作。批准、发布、生成成果与运行工作流不在此页，
      它们要么是人的决定，要么会执行外部程序。</p>
    <div id="form"></div>
    <button class="run" id="run" disabled>执行</button>
    <pre id="out">结果将显示在这里。</pre>
  </section>
</main>
<script>
let current = null;
fetch('/api/operations').then(r => r.json()).then(ops => {
  const list = document.getElementById('list');
  ops.forEach(op => {
    const b = document.createElement('button');
    b.innerHTML = op.name + '<span class="risk ' + op.risk_level + '">' + op.risk_level + '</span>';
    b.onclick = () => select(op, b);
    list.appendChild(b);
  });
});
function select(op, button) {
  current = op;
  document.querySelectorAll('nav button').forEach(b => b.classList.remove('active'));
  button.classList.add('active');
  document.getElementById('title').textContent = op.name;
  document.getElementById('desc').textContent = op.description;
  document.getElementById('meta').innerHTML =
    '权限：<code>' + op.permissions + '</code> · 副作用：<code>' + op.side_effects +
    '</code> · 风险：<code>' + op.risk_level + '</code> · 错误类型：<code>' +
    (op.error_types.join(', ') || '无') + '</code>';
  const form = document.getElementById('form');
  form.innerHTML = '';
  op.parameters.forEach(p => {
    const label = document.createElement('label');
    label.textContent = p.name + (p.required ? ' *' : ' (' + p.type + ')');
    const input = document.createElement('input');
    input.id = 'arg-' + p.name;
    input.placeholder = p.required ? '必填' : (p.default === null ? '' : String(p.default));
    label.appendChild(input);
    form.appendChild(label);
  });
  document.getElementById('run').disabled = false;
  document.getElementById('out').textContent = '结果将显示在这里。';
}
document.getElementById('run').onclick = async () => {
  const args = {};
  (current.parameters || []).forEach(p => {
    const value = document.getElementById('arg-' + p.name).value;
    if (value !== '') args[p.name] = value;
  });
  const out = document.getElementById('out');
  out.textContent = '执行中…';
  const response = await fetch('/api/operations/' + current.name, {
    method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(args)
  });
  const data = await response.json();
  out.textContent = response.ok ? data.result : '错误 ' + response.status + '：' + data.detail;
  out.className = response.ok ? '' : 'error';
};
</script>
</body>
</html>
"""
