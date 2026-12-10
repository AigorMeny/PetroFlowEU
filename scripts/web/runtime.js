/* Minimalny silnik szablonów .dc.html dla zwykłej przeglądarki.
   Obsługuje: {{ pola }} (ścieżki z kropką), <sc-for list as>, <sc-if value>, zdarzenia onClick/onInput/onChange/onMouseEnter/onMouseLeave. */
(function () {
  var VOID = { area: 1, base: 1, br: 1, col: 1, embed: 1, hr: 1, img: 1, input: 1, link: 1, meta: 1, source: 1, track: 1, wbr: 1 };
  var EVENTS = { onclick: 'click', oninput: 'input', onchange: 'change', onmouseenter: 'mouseenter', onmouseleave: 'mouseleave' };
  var HOLE = /\{\{\s*([\w.$]+)\s*\}\}/g;
  var ONE = /^\s*\{\{\s*([\w.$]+)\s*\}\}\s*$/;

  function lookup(scope, path) {
    var v = scope; var parts = path.split('.');
    for (var i = 0; i < parts.length; i += 1) { if (v == null) { return undefined; } v = v[parts[i]]; }
    return v;
  }
  function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }
  function escA(s) { return String(s).replace(/&/g, '&amp;').replace(/"/g, '&quot;'); }
  function str(v) { return v == null || v === false ? '' : String(v); }

  window.DCLogic = function DCLogic() { this.state = {}; };
  window.DCLogic.prototype.setState = function (o) {
    var changed = false;
    for (var k in o) { if (this.state[k] !== o[k]) { changed = true; } }
    if (!changed) { return; }
    Object.assign(this.state, o);
    window.__dcSchedule();
  };

  window.dcStart = function (tplText, rootEl, CompCls) {
    tplText = tplText.replace(/<sc-for\b/g, '<template data-sc="for"').replace(/<\/sc-for>/g, '</template>')
      .replace(/<sc-if\b/g, '<template data-sc="if"').replace(/<\/sc-if>/g, '</template>');
    var doc = new DOMParser().parseFromString('<!doctype html><body>' + tplText + '</body>', 'text/html');
    var tplRoot = doc.body;
    var comp = new CompCls();
    var handlers = {}; var hid = 0;

    function kids(node) {
      return (node.content ? node.content.childNodes : node.childNodes);
    }
    function emitKids(node, scope) {
      var out = ''; var c = kids(node);
      for (var i = 0; i < c.length; i += 1) { out += emit(c[i], scope); }
      return out;
    }
    function emit(node, scope) {
      if (node.nodeType === 3) {
        return node.nodeValue.replace(HOLE, function (_, p) { return esc(str(lookup(scope, p))); });
      }
      if (node.nodeType !== 1) { return ''; }
      var tag = node.localName;
      if (tag === 'template' && node.getAttribute('data-sc') === 'for') {
        var lm = /\{\{\s*([\w.$]+)\s*\}\}/.exec(node.getAttribute('list') || '');
        var list = lm ? lookup(scope, lm[1]) : null; var alias = node.getAttribute('as');
        var out = '';
        if (Array.isArray(list)) {
          for (var i = 0; i < list.length; i += 1) {
            var s = Object.create(scope); s[alias] = list[i]; s.$index = i;
            out += emitKids(node, s);
          }
        }
        return out;
      }
      if (tag === 'template' && node.getAttribute('data-sc') === 'if') {
        var vm = /\{\{\s*([\w.$]+)\s*\}\}/.exec(node.getAttribute('value') || '');
        return vm && lookup(scope, vm[1]) ? emitKids(node, scope) : '';
      }
      var attrs = '';
      for (var a = 0; a < node.attributes.length; a += 1) {
        var at = node.attributes[a]; var name = at.name; var val = at.value;
        var low = name.toLowerCase();
        if (low.indexOf('hint-') === 0) { continue; }
        var one = ONE.exec(val);
        if (EVENTS[low]) {
          var fn = one ? lookup(scope, one[1]) : null;
          if (typeof fn === 'function') { hid += 1; handlers[hid] = fn; attrs += ' data-ev-' + EVENTS[low] + '="' + hid + '"'; }
          continue;
        }
        if (tag === 'select' && low === 'value' && one) { attrs += ' data-selval="' + escA(str(lookup(scope, one[1]))) + '"'; continue; }
        if (one) {
          var v = lookup(scope, one[1]);
          if (v === false || v == null) {
            if (low.indexOf('aria-') === 0) { attrs += ' ' + name + '="false"'; }
            continue;
          }
          if (v === true) { attrs += ' ' + name + '="' + (low.indexOf('aria-') === 0 ? 'true' : '') + '"'; continue; }
          attrs += ' ' + name + '="' + escA(String(v)) + '"';
        } else {
          attrs += ' ' + name + '="' + escA(val.replace(HOLE, function (_, p) { return str(lookup(scope, p)); })) + '"';
        }
      }
      if (VOID[tag]) { return '<' + tag + attrs + '>'; }
      return '<' + tag + attrs + '>' + emitKids(node, scope) + '</' + tag + '>';
    }

    var pending = false; var first = true;
    function render() {
      pending = false;
      var scope = comp.renderVals();
      var ae = document.activeElement; var keep = null;
      if (ae && ae.tagName === 'INPUT' && rootEl.contains(ae)) {
        keep = { label: ae.getAttribute('aria-label'), value: ae.value, s: ae.selectionStart, e: ae.selectionEnd };
      }
      handlers = {}; hid = 0;
      rootEl.innerHTML = emitKids(tplRoot, scope);
      var sels = rootEl.querySelectorAll('select[data-selval]');
      for (var i = 0; i < sels.length; i += 1) { sels[i].value = sels[i].getAttribute('data-selval'); }
      if (keep) {
        var inp = rootEl.querySelector('input[aria-label="' + keep.label + '"]');
        if (inp) { inp.value = keep.value; inp.focus(); try { inp.setSelectionRange(keep.s, keep.e); } catch (x) { /* ignore */ } }
      }
      if (first) { first = false; if (comp.componentDidMount) { comp.componentDidMount(); } }
    }
    window.__dcSchedule = function () { if (!pending) { pending = true; (window.requestAnimationFrame || setTimeout)(render); } };

    function fire(type, ev, el) {
      var id = el && el.getAttribute('data-ev-' + type);
      if (id && handlers[id]) { handlers[id](ev); }
    }
    ['click', 'input', 'change'].forEach(function (t) {
      rootEl.addEventListener(t, function (ev) {
        var el = ev.target.closest ? ev.target.closest('[data-ev-' + t + ']') : null; fire(t, ev, el);
      });
    });
    rootEl.addEventListener('mouseover', function (ev) {
      var el = ev.target.closest ? ev.target.closest('[data-ev-mouseenter]') : null;
      if (el && !(ev.relatedTarget && el.contains(ev.relatedTarget))) { fire('mouseenter', ev, el); }
    });
    rootEl.addEventListener('mouseout', function (ev) {
      var el = ev.target.closest ? ev.target.closest('[data-ev-mouseleave]') : null;
      if (el && !(ev.relatedTarget && el.contains(ev.relatedTarget))) { fire('mouseleave', ev, el); }
    });
    render();
  };
})();
