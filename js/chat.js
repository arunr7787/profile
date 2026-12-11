(function () {
  var STORE = "profile-chat";
  var state = load();
  var busy = false;

  function load() {
    try {
      return JSON.parse(sessionStorage.getItem(STORE)) || { turns: [], chips: [], open: false };
    } catch (e) {
      return { turns: [], chips: [], open: false };
    }
  }

  function save() {
    try {
      sessionStorage.setItem(STORE, JSON.stringify(state));
    } catch (e) {}
  }

  function el(tag, cls, text) {
    var node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text) node.textContent = text;
    return node;
  }

  function button(cls, text, onClick) {
    var node = el("button", cls, text);
    node.type = "button";
    node.addEventListener("click", onClick);
    return node;
  }

  var launcher = button("chat-launcher", "Ask me", function () { open(); });
  var panel = el("section", "chat-panel");
  panel.setAttribute("role", "dialog");
  panel.setAttribute("aria-label", "Ask me");
  panel.hidden = true;

  var head = el("div", "chat-head");
  var title = el("div");
  title.appendChild(el("strong", "", "Ask Arun"));
  title.appendChild(el("span", "", "Answers about my experience"));
  head.appendChild(title);
  head.appendChild(button("", "Restart", restart));
  head.appendChild(button("", "Close", close));

  var log = el("div", "chat-log");
  log.setAttribute("aria-live", "polite");

  var form = el("form", "chat-form");
  var input = el("input");
  input.type = "text";
  input.maxLength = 2000;
  input.autocomplete = "off";
  input.placeholder = "Ask about my experience";
  input.setAttribute("aria-label", "Your question");
  var send = el("button", "", "Send");
  send.type = "submit";
  form.appendChild(input);
  form.appendChild(send);

  panel.appendChild(head);
  panel.appendChild(log);
  panel.appendChild(form);
  document.body.appendChild(launcher);
  document.body.appendChild(panel);

  function scroll() {
    log.scrollTop = log.scrollHeight;
  }

  function bubble(role, text) {
    var node = el("p", "chat-bubble " + role, text);
    log.appendChild(node);
    scroll();
    return node;
  }

  function clearChips() {
    log.querySelectorAll(".chat-chips").forEach(function (n) { n.remove(); });
  }

  function showChips(items) {
    clearChips();
    var row = el("div", "chat-chips");
    (items || []).forEach(function (q) {
      row.appendChild(button("", q, function () { ask(q); }));
    });
    log.appendChild(row);
    scroll();
  }

  function addFeedback(turn) {
    var row = el("div", "chat-feedback");
    [["up", "Helpful"], ["down", "Not helpful"]].forEach(function (pair) {
      row.appendChild(button("", pair[1], function () {
        fetch("/api/feedback", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ rating: pair[0], question: turn.q, answer: turn.a, mode: turn.mode }),
        }).then(function (res) {
          if (!res.ok) throw new Error("feedback failed");
          row.textContent = "";
          row.appendChild(el("span", "", "Thanks for the feedback."));
        }).catch(function () {});
      }));
    });
    log.appendChild(row);
  }

  function render() {
    log.textContent = "";
    bubble("bot", state.greeting || "Hi, ask me about my experience.");
    state.turns.forEach(function (t) {
      bubble("user", t.q);
      bubble("bot", t.a);
    });
    showChips(state.chips);
  }

  // The server replies as server-sent events; the "done" event has the full reply.
  function readReply(text) {
    var done = null;
    text.split("\n\n").forEach(function (block) {
      if (block.indexOf("event: done") !== 0) return;
      done = JSON.parse(block.slice(block.indexOf("data: ") + 6));
    });
    if (!done) throw new Error("no reply");
    return done;
  }

  function typeOut(node, text) {
    return new Promise(function (resolve) {
      var i = 0;
      node.textContent = "";
      (function step() {
        i += 4;
        node.textContent = text.slice(0, i);
        scroll();
        if (i < text.length) setTimeout(step, 12);
        else resolve();
      })();
    });
  }

  function ask(question) {
    question = (question || "").trim();
    if (!question || busy) return;
    busy = true;
    send.disabled = true;
    input.value = "";
    clearChips();
    bubble("user", question);
    var node = bubble("bot", "");
    node.classList.add("chat-typing");
    node.setAttribute("aria-label", "Typing");
    node.innerHTML = "<span></span><span></span><span></span>";
    var pause = new Promise(function (resolve) { setTimeout(resolve, 450); });

    var reply = fetch("/api/ask/stream", {
      method: "POST",
      headers: { "Content-Type": "application/json", Accept: "text/event-stream" },
      body: JSON.stringify({ question: question }),
    }).then(function (res) {
      if (!res.ok) throw new Error("ask failed");
      return res.text();
    }).then(readReply);

    Promise.all([reply, pause]).then(function (results) {
      var data = results[0];
      node.classList.remove("chat-typing");
      node.removeAttribute("aria-label");
      return typeOut(node, data.answer).then(function () {
        var turn = { q: question, a: data.answer, mode: data.mode };
        state.turns = state.turns.concat(turn).slice(-30);
        state.chips = data.suggestions || [];
        save();
        addFeedback(turn);
        showChips(state.chips);
      });
    }).catch(function () {
      node.classList.remove("chat-typing");
      node.textContent = "I couldn't reply just now. Please try again.";
    }).finally(function () {
      busy = false;
      send.disabled = false;
    });
  }

  function start() {
    if (state.greeting) return Promise.resolve();
    return fetch("/api/chat/start")
      .then(function (res) { return res.json(); })
      .then(function (data) {
        state.greeting = data.greeting;
        state.chips = data.suggestions;
        save();
      })
      .catch(function () {});
  }

  function open(question) {
    panel.hidden = false;
    launcher.hidden = true;
    state.open = true;
    save();
    start().then(function () {
      if (!busy) render();
      if (question) ask(question);
      if (window.matchMedia("(min-width: 561px)").matches) input.focus();
    });
  }

  function close() {
    panel.hidden = true;
    launcher.hidden = false;
    state.open = false;
    save();
  }

  function restart() {
    if (busy) return;
    state = { turns: [], chips: [], open: true };
    start().then(render);
  }

  form.addEventListener("submit", function (ev) {
    ev.preventDefault();
    ask(input.value);
  });

  document.addEventListener("keydown", function (ev) {
    if (ev.key === "Escape" && !panel.hidden) close();
  });

  document.addEventListener("click", function (ev) {
    var target = ev.target.closest("[data-chat-open], [data-chat-ask]");
    if (!target) return;
    ev.preventDefault();
    open(target.getAttribute("data-chat-ask"));
  });

  if (state.open && window.matchMedia("(min-width: 561px)").matches) open();
})();
