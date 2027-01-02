(function () {
  'use strict';

  var state = {
    problems: [],
    levels: [],
    health: { languages: { python: true, java: false, cpp: false } },
    currentId: null,
    language: 'python',
    activeTab: 'problems',
    levelFilter: '全部',
    stats: {},
    submissions: [],
    solved: new Set(),
    wrong: new Set()
  };

  var $ = function (id) { return document.getElementById(id); };
  function getLangs(health) {
    var h = health && typeof health === 'object' ? health : {};
    var langs = h.languages && typeof h.languages === 'object' ? h.languages : h;
    return {
      python: !!langs.python,
      java: !!langs.java,
      cpp: !!langs.cpp
    };
  }
  function esc(s) {
    return String(s == null ? '' : s)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
  }
  function store(key, value) {
    try { localStorage.setItem('codeloom-' + key, value); } catch (e) {}
  }
  function load(key, fallback) {
    try { var v = localStorage.getItem('codeloom-' + key); return v === null ? fallback : v; }
    catch (e) { return fallback; }
  }
  function loadSet(key) {
    try { return new Set(JSON.parse(load(key, '[]'))); } catch (e) { return new Set(); }
  }
  function currentProblem() {
    for (var i = 0; i < state.problems.length; i++) {
      if (state.problems[i].id === state.currentId) return state.problems[i];
    }
    return null;
  }

  function renderLevelFilter() {
    var opts = ['全部'].concat(state.levels);
    $('level-filter').innerHTML = opts.map(function (lv) {
      var active = lv === state.levelFilter ? ' is-active' : '';
      return '<button class="filter-chip' + active + '" type="button" data-level="' + esc(lv) + '">' + esc(lv) + '</button>';
    }).join('');
    $('level-filter').querySelectorAll('.filter-chip').forEach(function (btn) {
      btn.addEventListener('click', function () {
        state.levelFilter = btn.getAttribute('data-level');
        renderLevelFilter();
        renderSidebar();
      });
    });
  }

  function renderStats() {
    var s = state.stats || {};
    $('stats-line').textContent = s.submissions
      ? '提交 ' + s.submissions + ' 次 · 通过率 ' + s.pass_rate + '%'
      : '暂无提交统计';
  }

  function renderSidebar() {
    var body = $('sidebar-body');
    if (state.activeTab === 'problems') {
      var html = '';
      state.levels.forEach(function (level) {
        if (state.levelFilter !== '全部' && state.levelFilter !== level) return;
        var group = state.problems.filter(function (p) { return p.level === level; });
        var done = group.filter(function (p) { return state.solved.has(p.id); }).length;
        html += '<div class="level-title">' + esc(level) + ' · ' + done + '/' + group.length + '</div>';
        group.forEach(function (p) {
          var cls = state.solved.has(p.id) ? 'solved' : (state.wrong.has(p.id) ? 'wrong' : '');
          html += '<button class="problem-item' + (p.id === state.currentId ? ' is-active' : '') + '" type="button" data-id="' + esc(p.id) + '">' +
            '<span class="dot ' + cls + '"></span><span class="title">' + esc(p.title) + '</span>' +
            '<span class="badge">' + esc(p.difficulty || '') + '</span></button>';
        });
      });
      body.innerHTML = html;
      body.querySelectorAll('.problem-item').forEach(function (btn) {
        btn.addEventListener('click', function () { selectProblem(btn.getAttribute('data-id')); });
      });
    } else if (state.activeTab === 'wrong') {
      var items = state.problems.filter(function (p) { return state.wrong.has(p.id); });
      body.innerHTML = items.length
        ? items.map(function (p) {
            return '<button class="problem-item" type="button" data-id="' + esc(p.id) + '">' +
              '<span class="dot wrong"></span><span class="title">' + esc(p.title) + '</span></button>';
          }).join('')
        : '<div class="side-note">暂无错题。提交未全部通过时会自动收录到这里。</div>';
      body.querySelectorAll('.problem-item').forEach(function (btn) {
        btn.addEventListener('click', function () { selectProblem(btn.getAttribute('data-id')); });
      });
    } else {
      body.innerHTML = state.submissions.length
        ? state.submissions.map(function (s) {
            return '<div class="history-item"><strong>' + esc(s.problem_id) + '</strong> · ' + esc(s.language) +
              ' · <span class="' + (s.passed ? 'ok' : 'bad') + '">' + (s.passed ? '通过' : s.passed_count + '/' + s.total) +
              '</span><span class="time">' + esc(s.submitted_at) + '</span></div>';
          }).join('')
        : '<div class="side-note">暂无提交记录。</div>';
    }
    $('wrong-badge').textContent = String(state.wrong.size);
    $('progress-pill').textContent = '已通过 ' + state.solved.size + ' / ' + state.problems.length;
  }

  function renderLangSwitch() {
    var p = currentProblem();
    if (!p) return;
    var order = ['python', 'java', 'cpp'];
    var labels = { python: 'Python', java: 'Java', cpp: 'C++' };
    var langs = getLangs(state.health);
    $('lang-switch').innerHTML = order.map(function (lang) {
      var available = langs[lang];
      var disabled = !available ? ' disabled title="本机未安装对应编译器"' : '';
      var active = lang === state.language ? ' is-active' : '';
      return '<button class="lang-btn' + active + '" type="button" data-lang="' + lang + '"' + disabled + '>' +
        labels[lang] + (available ? '' : ' (未安装)') + '</button>';
    }).join('');
    $('lang-switch').querySelectorAll('.lang-btn').forEach(function (btn) {
      btn.addEventListener('click', function () {
        if (btn.disabled) return;
        saveDraft();
        state.language = btn.getAttribute('data-lang');
        store('lang-' + p.id, state.language);
        renderLangSwitch();
        $('code-editor').value = getDraft();
      });
    });
  }

  function getDraft() {
    var p = currentProblem();
    if (!p) return '';
    return load('draft-' + p.id + '-' + state.language, (p.starter && p.starter[state.language]) || '');
  }
  function saveDraft() {
    var p = currentProblem();
    if (p) store('draft-' + p.id + '-' + state.language, $('code-editor').value);
  }

  function selectProblem(id) {
    saveDraft();
    state.currentId = id;
    var p = currentProblem();
    window.__currentProblem = p || null;
    if (!p) return;
    var savedLang = load('lang-' + id, 'python');
    state.language = getLangs(state.health)[savedLang] ? savedLang : 'python';
    $('empty-state').hidden = true;
    $('editor-view').hidden = false;

    $('p-level').textContent = p.level;
    $('p-difficulty').textContent = p.difficulty || '';
    $('p-title').textContent = p.title;
    $('p-tags').innerHTML = (p.tags || []).map(function (t) { return '<span>' + esc(t) + '</span>'; }).join('');
    $('p-statement').textContent = p.statement;
    $('p-input').textContent = p.input_format;
    $('p-output').textContent = p.output_format;
    $('p-sample-in').textContent = p.sample_input;
    $('p-sample-out').textContent = p.sample_output;
    var cases = p.test_cases || [];
    $('p-case-count').textContent = cases.length;
    $('p-cases').innerHTML = cases.map(function (tc, i) {
      var tag = tc.label ? '<span class="case-tag">' + esc(tc.label) + '</span>' : '';
      return '<div class="case-item">' +
        '<h5>用例 ' + (i + 1) + tag + '</h5>' +
        '<div class="case-io"><div class="case-label">输入</div><pre>' + esc(tc.input) + '</pre></div>' +
        '<div class="case-io"><div class="case-label">期望输出</div><pre>' + esc(tc.expected) + '</pre></div>' +
        '</div>';
    }).join('');
    $('cases-box').open = false;
    $('p-hint').textContent = p.hint;
    $('p-approach').textContent = p.approach;
    $('p-solution').textContent = p.reference_solution || '（本题题解整理中）';
    $('p-solution-steps').textContent = p.solution_steps || p.approach || '';
    $('hint-box').open = false;
    $('approach-box').open = false;
    $('solution-box').open = false;
    $('result-summary').textContent = '尚未提交';
    $('result-summary').className = 'result-summary';
    $('result-body').innerHTML = '<div class="side-note">点击「提交判题」运行全部测试用例。</div>';

    updateStatusMark();
    renderLangSwitch();
    $('code-editor').value = getDraft();
    renderSidebar();
  }

  function updateStatusMark() {
    var el = $('p-status');
    if (state.solved.has(state.currentId)) {
      el.textContent = '✓ 已通过'; el.className = 'status-mark solved';
    } else if (state.wrong.has(state.currentId)) {
      el.textContent = '✗ 待订正'; el.className = 'status-mark wrong';
    } else {
      el.textContent = '未提交'; el.className = 'status-mark';
    }
  }

  function renderResult(result) {
    var summary = $('result-summary');
    var body = $('result-body');
    if (result.error) {
      summary.textContent = '请求失败'; summary.className = 'result-summary bad';
      body.innerHTML = '<div class="error-box">' + esc(result.error) + '</div>';
      return;
    }
    summary.textContent = result.message + (result.total ? ' · ' + result.language : '');
    summary.className = 'result-summary ' + (result.passed ? 'ok' : 'bad');

    var html = '';
    if (result.compile_error) {
      var info = result.compile_info || {};
      var head = '<strong>编译错误</strong>';
      if (info.label) head += '<span class="compile-tag">' + esc(info.label) +
        (info.line ? ' · 第 ' + info.line + ' 行附近' : '') + '</span>';
      html += '<div class="error-box">' + head + '\n' + esc(result.compile_error) + '</div>';
      if (info.hint) html += '<div class="side-note hint">💡 ' + esc(info.hint) + '</div>';
    }
    (result.cases || []).forEach(function (c) {
      var cur = (window.__currentProblem && window.__currentProblem.test_cases || [])[c.case - 1];
      var tag = cur && cur.label ? '<span class="case-tag">' + esc(cur.label) + '</span>' : '';
      html += '<div class="case-row ' + (c.passed ? 'pass' : 'fail') + '">' +
        '<div class="case-title"><span>用例 ' + c.case + tag + '：' + (c.passed ? '通过' : '未通过') + '</span>' +
        '<span>' + c.elapsed_ms + ' ms' + (c.timed_out ? ' · 超时' : '') + '</span></div>';
      if (!c.passed) {
        html += '<div class="case-diff"><div><div>期望输出</div><pre>' + esc(c.expected) + '</pre></div>' +
          '<div><div>实际输出</div><pre>' + esc(c.actual || '(无输出)') + '</pre></div></div>';
        if (c.stderr) html += '<div class="error-box" style="margin-top:8px">' + esc(c.stderr) + '</div>';
      }
      html += '</div>';
    });
    if (!result.compile_error && !(result.cases || []).length && result.message) {
      html += '<div class="side-note">' + esc(result.message) + '</div>';
    }
    body.innerHTML = html;
  }

  function submitCode() {
    var p = currentProblem();
    if (!p) return;
    saveDraft();
    var btn = $('submit-btn');
    btn.disabled = true;
    btn.textContent = '判题中…';
    fetch('/api/submit', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ problem_id: p.id, language: state.language, code: $('code-editor').value })
    }).then(function (r) { return r.json(); }).then(function (result) {
      renderResult(result);
      if (result.passed) { state.solved.add(p.id); state.wrong.delete(p.id); }
      else if (result.total) { state.wrong.add(p.id); state.solved.delete(p.id); }
      store('solved', JSON.stringify(Array.from(state.solved)));
      store('wrong', JSON.stringify(Array.from(state.wrong)));
      updateStatusMark();
      renderSidebar();
      loadHistory();
      loadStats();
    }).catch(function (err) {
      renderResult({ error: '无法连接服务：' + err.message });
    }).finally(function () {
      btn.disabled = false;
      btn.textContent = '提交判题 ▶';
    });
  }

  function loadHistory() {
    fetch('/api/submissions').then(function (r) { return r.json(); }).then(function (data) {
      state.submissions = data.submissions || [];
      if (state.activeTab === 'history') renderSidebar();
    }).catch(function () {});
  }

  function loadStats() {
    fetch('/api/stats').then(function (r) { return r.json(); }).then(function (data) {
      state.stats = data;
      renderStats();
    }).catch(function () {});
  }

  function init() {
    $('theme-toggle').addEventListener('click', function () {
      var next = document.documentElement.getAttribute('data-theme') === 'light' ? 'dark' : 'light';
      document.documentElement.setAttribute('data-theme', next);
      store('theme', next);
    });
    document.querySelectorAll('.tab').forEach(function (tab) {
      tab.addEventListener('click', function () {
        document.querySelectorAll('.tab').forEach(function (t) { t.classList.toggle('is-active', t === tab); });
        state.activeTab = tab.getAttribute('data-tab');
        renderSidebar();
      });
    });
    $('submit-btn').addEventListener('click', submitCode);
    $('reset-btn').addEventListener('click', function () {
      var p = currentProblem();
      if (!p) return;
      $('code-editor').value = (p.starter && p.starter[state.language]) || '';
      saveDraft();
    });
    $('code-editor').addEventListener('keydown', function (e) {
      if (e.key === 'Tab') {
        e.preventDefault();
        var el = e.target, start = el.selectionStart, end = el.selectionEnd;
        el.value = el.value.slice(0, start) + '    ' + el.value.slice(end);
        el.selectionStart = el.selectionEnd = start + 4;
      }
    });
    $('code-editor').addEventListener('change', saveDraft);
    $('code-editor').addEventListener('blur', saveDraft);

    state.solved = loadSet('solved');
    state.wrong = loadSet('wrong');

    function getJson(url) {
      return fetch(url).then(function (r) {
        if (!r.ok) throw new Error('接口异常 ' + r.status + '：' + url);
        return r.json();
      }).then(function (data) {
        if (!data || typeof data !== 'object') throw new Error('接口返回格式异常：' + url);
        return data;
      });
    }

    Promise.all([
      getJson('/api/health'),
      getJson('/api/problems')
    ]).then(function (results) {
      state.health = results[0] || {};
      state.problems = results[1].problems || [];
      state.levels = results[1].levels || [];
      state.stats = results[1].stats || {};
      (results[1].solved || []).forEach(function (id) { state.solved.add(id); });
      store('solved', JSON.stringify(Array.from(state.solved)));
      renderLevelFilter();
      renderStats();
      renderSidebar();
      loadHistory();
      if (state.problems.length) selectProblem(state.problems[0].id);
      else $('empty-state').textContent = '题库为空，请检查 data/problems.json';
    }).catch(function (err) {
      $('empty-state').textContent = '加载失败：' + err.message;
    });
  }

  init();
})();
