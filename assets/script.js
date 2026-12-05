/* ==========================================================================
   富泽官网样张（竞品排布版）— 交互脚本
   原生 JS，无依赖：轮播 / 新闻选项卡 / 案例悬停预览 / 页脚年份
   全部为渐进增强：JS 关闭时首屏、新闻、案例、联系方式依然可读
   ========================================================================== */

(function () {
  'use strict';

  var reduceMotion = window.matchMedia &&
                     window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- 1. 轮播 ---------- */
  var flash = document.getElementById('flash');

  if (flash) {
    var slides = Array.prototype.slice.call(flash.querySelectorAll('.slide'));
    var pager = Array.prototype.slice.call(flash.querySelectorAll('.pager button'));
    var index = 0;
    var timer = null;
    var DELAY = 5000;

    function show(n) {
      index = (n + slides.length) % slides.length;

      slides.forEach(function (s, i) {
        s.classList.toggle('is-active', i === index);
      });

      pager.forEach(function (b, i) {
        if (i === index) {
          b.setAttribute('aria-current', 'true');
        } else {
          b.removeAttribute('aria-current');
        }
      });
    }

    function stop() {
      if (timer) { clearInterval(timer); timer = null; }
    }

    function start() {
      if (reduceMotion || slides.length < 2) return;
      stop();
      timer = setInterval(function () { show(index + 1); }, DELAY);
    }

    pager.forEach(function (b, i) {
      b.addEventListener('click', function () {
        show(i);
        start();
      });
    });

    // 鼠标停留 / 键盘聚焦时暂停，避免正在看的内容被切走
    flash.addEventListener('mouseenter', stop);
    flash.addEventListener('mouseleave', start);
    flash.addEventListener('focusin', stop);
    flash.addEventListener('focusout', start);

    // 左右方向键切换
    flash.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowLeft') { show(index - 1); start(); }
      if (e.key === 'ArrowRight') { show(index + 1); start(); }
    });

    // 切到后台标签页时停表，回来再继续
    document.addEventListener('visibilitychange', function () {
      if (document.hidden) { stop(); } else { start(); }
    });

    show(0);
    start();
  }

  /* ---------- 2. 新闻选项卡 ---------- */
  var tabs = Array.prototype.slice.call(document.querySelectorAll('[role="tab"]'));

  function selectTab(tab) {
    tabs.forEach(function (t) {
      var selected = t === tab;
      t.setAttribute('aria-selected', selected ? 'true' : 'false');
      t.tabIndex = selected ? 0 : -1;

      var panel = document.getElementById(t.getAttribute('aria-controls'));
      if (panel) panel.hidden = !selected;
    });
  }

  tabs.forEach(function (tab, i) {
    tab.addEventListener('click', function () { selectTab(tab); });

    tab.addEventListener('keydown', function (e) {
      var next = null;
      if (e.key === 'ArrowRight') next = tabs[(i + 1) % tabs.length];
      if (e.key === 'ArrowLeft') next = tabs[(i - 1 + tabs.length) % tabs.length];
      if (next) { e.preventDefault(); next.focus(); selectTab(next); }
    });
  });

  /* ---------- 3. 工程案例：悬停 / 聚焦切换预览 ---------- */
  var caseImg = document.getElementById('caseImg');
  var caseCap = document.getElementById('caseCap');
  var caseButtons = Array.prototype.slice.call(document.querySelectorAll('.case-list button'));

  if (caseImg && caseButtons.length) {
    caseButtons.forEach(function (btn) {
      function activate() {
        caseButtons.forEach(function (b) { b.removeAttribute('aria-current'); });
        btn.setAttribute('aria-current', 'true');

        caseImg.src = btn.getAttribute('data-src');
        caseImg.alt = btn.getAttribute('data-alt') || '';
        if (caseCap) caseCap.textContent = btn.getAttribute('data-cap') || btn.textContent.trim();
      }

      btn.addEventListener('mouseenter', activate);
      btn.addEventListener('focus', activate);
      btn.addEventListener('click', activate);
    });
  }

  /* ---------- 4. 页脚年份 ---------- */
  var year = document.getElementById('year');
  if (year) year.textContent = String(new Date().getFullYear());
})();

/* ---------- 5. 询价表单：拼一封邮件（静态站没有后端，走 mailto 最实在） ---------- */
(function () {
  'use strict';

  var form = document.getElementById('quoteForm');
  if (!form) return;

  var msg = document.getElementById('quoteMsg');
  var EMAIL = 'gzfz88@vip.163.com';

  form.addEventListener('submit', function (e) {
    e.preventDefault();

    var data = new FormData(form);
    var get = function (k) { return (data.get(k) || '').toString().trim(); };

    if (!get('name') || !get('phone')) {
      if (msg) { msg.textContent = '联系人和电话请先填一下。'; msg.style.color = '#b3261e'; }
      return;
    }

    var lines = [
      '产品：' + (get('product') || '（未选）'),
      '规格 / 材质：' + (get('spec') || '（未填）'),
      '数量：' + (get('qty') || '（未填）'),
      '',
      '联系人：' + get('name'),
      '电话 / 微信：' + get('phone'),
      '邮箱：' + (get('email') || '（未填）'),
      '交付地址：' + (get('addr') || '（未填）'),
      '',
      '补充说明：',
      get('note') || '（无）',
      '',
      '—— 由官网询价表单生成'
    ];

    var subject = '询价：' + (get('product') || '钢格板') + ' / ' + get('name');
    var href = 'mailto:' + EMAIL +
               '?subject=' + encodeURIComponent(subject) +
               '&body=' + encodeURIComponent(lines.join('\n'));

    window.location.href = href;

    if (msg) {
      msg.style.color = '#2e7d32';
      msg.textContent = '已打开邮件客户端；如果没反应，把下面的内容复制发到 ' + EMAIL + '。';
    }
    var preview = document.getElementById('quotePreview');
    if (preview) {
      preview.textContent = '主题：' + subject + '\n\n' + lines.join('\n');
      preview.hidden = false;
    }
  });
})();
