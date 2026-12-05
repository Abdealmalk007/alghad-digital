/* Alghad Arcade: original, local-only browser mini-games, no external dependencies. */
(() => {
  "use strict";
  const section = document.querySelector("[data-arcade-game]");
  const launch = section?.querySelector("[data-arcade-start]");
  const stage = section?.querySelector("[data-arcade-stage]");
  if (!section || !launch || !stage) return;
  const ar = document.documentElement.lang.toLowerCase().startsWith("ar");
  const tr = (a, b) => ar ? a : b;
  const count = new Intl.NumberFormat(ar ? "ar" : "en");
  const fmt = n => count.format(n);
  let cleanup = () => {};

  function element(tag, klass, content) {
    const node = document.createElement(tag);
    if (klass) node.className = klass;
    if (content != null) node.textContent = content;
    return node;
  }
  function button(content, fn, klass = "ag-btn") {
    const btn = element("button", klass, content);
    btn.type = "button";
    btn.addEventListener("click", fn);
    return btn;
  }
  function shuffle(values) {
    const out = values.slice();
    for (let i = out.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [out[i], out[j]] = [out[j], out[i]];
    }
    return out;
  }
  function field() {
    const status = element("p", "ag-status");
    status.setAttribute("role", "status");
    status.setAttribute("aria-atomic", "true");
    const score = element("p", "ag-score");
    const hud = element("div", "ag-hud");
    hud.append(score, status);
    stage.append(hud);
    return { status, score };
  }
  function board(klass, label) {
    const grid = element("div", "ag-board " + klass);
    grid.setAttribute("role", "group");
    grid.setAttribute("aria-label", label);
    stage.append(grid);
    return grid;
  }
  function controls(actions) {
    const row = element("div", "ag-controls");
    for (const [text, fn, label] of actions) {
      const b = button(text, fn);
      if (label) b.setAttribute("aria-label", label);
      row.append(b);
    }
    stage.append(row);
    return row;
  }
  function resetButton() {
    return controls([[tr("جولة جديدة", "New round"), () => play(true)]]).firstElementChild;
  }
  function instructions(text) {
    stage.append(element("p", "ag-hint", text));
  }
  function keyControls(handler) {
    const listener = e => {
      if (e.altKey || e.ctrlKey || e.metaKey || e.shiftKey) return;
      if (handler(e.key)) e.preventDefault();
    };
    stage.addEventListener("keydown", listener);
    return () => stage.removeEventListener("keydown", listener);
  }
  function wasHidden(pause) {
    const cb = () => { if (document.hidden) pause(); };
    document.addEventListener("visibilitychange", cb);
    return () => document.removeEventListener("visibilitychange", cb);
  }

  function memory() {
    const { score, status } = field();
    const grid = board("ag-memory", tr("بطاقات الذاكرة", "Memory cards"));
    const icons = ["◈", "★", "♣", "☀", "♥", "▲"];
    const names = [["معيّن","Diamond"],["نجمة","Star"],["زهرة","Clover"],
                   ["شمس","Sun"],["قلب","Heart"],["مثلث","Triangle"]];
    const values = shuffle([...icons.keys(), ...icons.keys()]);
    const matches = new Set();
    let first = null, second = null, wait = 0, moves = 0, flipTimer;
    const cells = values.map((_, i) => {
      const cell = button("", () => select(i), "ag-cell");
      grid.append(cell);
      return cell;
    });
    const restart = resetButton();
    instructions(tr("اكشف بطاقتين في كل محاولة. طابق الأزواج الستة بأقل عدد من المحاولات.",
                    "Reveal two cards each turn. Match all six pairs in as few turns as possible."));
    function select(i) {
      if (wait || matches.has(i) || i === first) return;
      if (first === null) {
        first = i;
        status.textContent = tr("اختر البطاقة الثانية.", "Choose a second card.");
      } else {
        second = i;
        moves++;
        if (values[first] === values[second]) {
          matches.add(first);
          matches.add(second);
          first = second = null;
          status.textContent = matches.size === values.length ? tr("فزت! عثرت على جميع الأزواج.", "You won! All pairs matched.") : tr("تطابق!", "A match!");
          if (matches.size === values.length) restart.focus();
        } else {
          wait = 1;
          status.textContent = tr("لا يوجد تطابق. تذكّر موقعي البطاقتين.", "Not a match. Remember where those cards are.");
          flipTimer = setTimeout(() => {
            first = second = null;
            wait = 0;
            render();
          }, 900);
        }
      }
      render();
    }
    function render() {
      cells.forEach((cell, i) => {
        const paired = matches.has(i);
        const face = paired || i === first || i === second;
        cell.textContent = face ? icons[values[i]] : "•";
        cell.classList.toggle("ag-face", face);
        cell.classList.toggle("ag-matched", paired);
        cell.setAttribute("aria-disabled", String(paired));
        const label = tr("البطاقة ", "Card ") + fmt(i + 1);
        cell.setAttribute("aria-label", face ? label + ": " + names[values[i]][ar ? 0 : 1] +
          (paired ? tr("، مطابقة", ", matched") : "") : label + tr("، مخفية", ", hidden"));
      });
      score.textContent = tr("الأزواج: ", "Pairs: ") + fmt(matches.size / 2) + " / " + fmt(icons.length) + " · " + tr("المحاولات: ", "Turns: ") + fmt(moves);
    }
    render();
    status.textContent = tr("ابدأ باختيار بطاقة.", "Start by choosing a card.");
    return () => clearTimeout(flipTimer);
  }

  function lights() {
    const { score, status } = field();
    const grid = board("ag-lights", tr("لوحة الأنوار", "Lights board"));
    const width = 5;
    const lights = Array(width * width).fill(false);
    const neighbors = i => {
      const row = Math.floor(i / width), col = i % width;
      return [[row, col], [row - 1, col], [row + 1, col], [row, col - 1], [row, col + 1]]
        .filter(([y, x]) => y >= 0 && y < width && x >= 0 && x < width)
        .map(([y, x]) => y * width + x);
    };
    const toggle = i => neighbors(i).forEach(j => { lights[j] = !lights[j]; });
    shuffle([...lights.keys()]).slice(0, 6).forEach(toggle);
    if (lights.every(v => !v)) toggle(12);
    let moves = 0, won = false;
    const cells = lights.map((_, i) => {
      const cell = button("", () => select(i), "ag-cell");
      cell.setAttribute("aria-label", tr("المصباح ", "Light ") + fmt(i + 1));
      grid.append(cell);
      return cell;
    });
    const restart = resetButton();
    instructions(tr("كل ضغطة تغيّر المصباح المحدّد والمصابيح المجاورة له. أطفئها كلها للفوز.",
                    "Each move toggles the chosen light and its direct neighbours. Turn them all off to win."));
    function select(i) {
      if (won) return;
      toggle(i);
      moves++;
      won = lights.every(v => !v);
      if (won) restart.focus();
      render();
    }
    function render() {
      cells.forEach((cell, i) => {
        cell.textContent = lights[i] ? "●" : "○";
        cell.classList.toggle("ag-lit", lights[i]);
        cell.setAttribute("aria-pressed", String(lights[i]));
        if (won) cell.setAttribute("aria-disabled", "true");
      });
      score.textContent = tr("الحركات: ", "Moves: ") + fmt(moves);
      status.textContent = won ? tr("فزت! أطفأت كل الأنوار.", "You won! All the lights are off.") :
        tr("الأنوار المضيئة: ", "Lights on: ") + fmt(lights.filter(Boolean).length);
    }
    render();
    return () => {};
  }

  function tictactoe() {
    const { score, status } = field();
    const grid = board("ag-ttt", tr("لوحة إكس أو", "Tic Tac Toe board"));
    const state = Array(9).fill("");
    const lines = [[0,1,2],[3,4,5],[6,7,8],[0,3,6],[1,4,7],[2,5,8],[0,4,8],[2,4,6]];
    const winner = who => lines.find(row => row.every(i => state[i] === who));
    let done = false;
    const cells = state.map((_, i) => {
      const b = button("", () => mark(i), "ag-cell");
      grid.append(b);
      return b;
    });
    const restart = resetButton();
    instructions(tr("أنت تلعب بإكس ضد الكمبيوتر. اصنع خطًا من ثلاث علامات أفقيًا أو عموديًا أو قطريًا.",
                    "You play X against the computer. Make a row of three horizontally, vertically or diagonally."));
    function attempt(cell, who) {
      state[cell] = who;
      const win = winner(who);
      state[cell] = "";
      return Boolean(win);
    }
    function mark(i) {
      if (state[i] || done) return;
      state[i] = "X";
      if (!winner("X") && !state.every(Boolean)) {
        const available = state.map((value,j) => value ? -1 : j).filter(j => j >= 0);
        const best = available.find(j => attempt(j, "O")) ??
          available.find(j => attempt(j, "X")) ?? (!state[4] ? 4 : shuffle(available)[0]);
        state[best] = "O";
      }
      render();
    }
    function render() {
      const winX = winner("X"), winO = winner("O"), line = winX || winO;
      done = Boolean(line) || state.every(Boolean);
      cells.forEach((cell, i) => {
        const mark = state[i];
        cell.textContent = mark || "·";
        cell.classList.toggle("ag-x", mark === "X");
        cell.classList.toggle("ag-o", mark === "O");
        cell.classList.toggle("ag-matched", Boolean(line?.includes(i)));
        cell.setAttribute("aria-disabled", String(done || Boolean(mark)));
        cell.setAttribute("aria-label", tr("الخانة ", "Cell ") + fmt(i + 1) +
          ": " + (mark || tr("فارغة", "Empty")));
      });
      score.textContent = tr("أنت X · الكمبيوتر O", "You: X · Computer: O");
      status.textContent = winX ? tr("فزت!", "You won!") : winO ? tr("فاز الكمبيوتر.", "The computer won.") :
        done ? tr("تعادل.", "Draw.") : tr("دورك، اختر خانة فارغة.", "Your turn. Choose an empty cell.");
      if (done) restart.focus();
    }
    render();
    return () => {};
  }

  function motor(directions, onTick, onDraw) {
    let timer, paused = false, ended = false;
    const pause = (flag = !paused) => {
      if (ended || flag === paused) return;
      paused = flag;
      if (paused) clearTimeout(timer);
      else schedule();
      pauseButton.textContent = paused ? tr("متابعة", "Resume") : tr("إيقاف مؤقت", "Pause");
      onDraw(paused ? "paused" : "running");
    };
    const [keys, labels] = directions;
    const row = controls(Object.entries(labels).map(([key,label]) => [label[0], () => change(key), label[1]]));
    row.classList.add("ag-arrows");
    const bar = controls([[tr("إيقاف مؤقت", "Pause"), () => pause()], [tr("جولة جديدة", "New round"), () => play(true)]]);
    const [pauseButton, restart] = bar.children;
    function change(key) { if (!paused && !ended) keys(key); }
    function schedule() {
      if (paused || ended) return;
      timer = setTimeout(() => {
        const delay = onTick();
        if (delay > 0) {
          rate = delay;
          schedule();
        } else {
          ended = true;
          pauseButton.disabled = true;
          onDraw(delay === -1 ? "won" : "ended");
          restart.focus();
        }
      }, rate);
    }
    let rate = onTick.initial;
    const removeKeys = keyControls(key => {
      if (!Object.hasOwn(labels, key)) return false;
      change(key);
      return true;
    });
    const removeHidden = wasHidden(() => pause(true));
    onDraw("running");
    schedule();
    return () => { clearTimeout(timer); removeKeys(); removeHidden(); };
  }
  const arrowLabels = () => ({
    ArrowLeft: ["←", tr("يسار", "Left")],
    ArrowUp: ["↑", tr("أعلى", "Up")],
    ArrowDown: ["↓", tr("أسفل", "Down")],
    ArrowRight: ["→", tr("يمين", "Right")]
  });

  function sprint() {
    const { status, score } = field();
    const grid = board("ag-sprint", tr("مسار سباق الفجر: ثلاث حارات", "Dawn Sprint: three-lane track"));
    const lanes = 3, depth = 8;
    const cells = Array.from({length: lanes * depth}, () => {
      const cell = element("div", "ag-track");
      cell.setAttribute("aria-hidden", "true");
      grid.append(cell);
      return cell;
    });
    let lane = 1, obstacles = [], distance = 0, launched = 0;
    function draw(state) {
      for (const [i, cell] of cells.entries()) {
        const car = i === (depth - 1) * lanes + lane;
        const obstacle = obstacles.some(o => o.y * lanes + o.x === i);
        cell.classList.toggle("ag-car", car);
        cell.classList.toggle("ag-obstacle", obstacle);
        cell.textContent = car && obstacle ? "×" : car ? "▲" : obstacle ? "◆" : "";
      }
      score.textContent = tr("المسافة: ", "Distance: ") + fmt(distance) + tr(" م", " m");
      if (state) status.textContent =
        state === "paused" ? tr("السباق متوقف مؤقتًا.", "Race paused.") :
        state === "won" ? tr("فزت! بلغت خط النهاية.", "You won! You reached the finish line.") :
        state === "ended" ? tr("اصطدمت بحاجز. جرّب جولة جديدة.", "You hit a barrier. Try a new round.") :
        tr("تجنّب الحواجز حتى تصل إلى خط النهاية.", "Avoid barriers and reach the finish line.");
    }
    const move = key => {
      lane = Math.max(0, Math.min(lanes - 1, lane + (key === "ArrowLeft" ? -1 : 1)));
      draw();
    };
    function tick() {
      distance += 10;
      obstacles = obstacles.map(o => ({...o, y: o.y + 1})).filter(o => o.y < depth);
      if (distance % (launched < 5 ? 40 : 30) === 0) {
        obstacles.push({x: Math.floor(Math.random() * lanes), y: 0});
        launched++;
      }
      draw();
      if (obstacles.some(o => o.x === lane && o.y === depth - 1)) return 0;
      if (distance >= 500) return -1;
      return Math.max(182, 400 - distance * .46);
    }
    tick.initial = 415;
    const arrows = arrowLabels();
    const off = motor([move, {ArrowLeft: arrows.ArrowLeft, ArrowRight: arrows.ArrowRight}], tick, draw);
    instructions(tr("تحرّك بالأسهم أو بالأزرار لتجنّب الحواجز. خط النهاية عند ٥٠٠ متر.",
                    "Dodge barriers using the arrow keys or the buttons. Finish at 500 metres."));
    return off;
  }

  function snake() {
    const { status, score } = field();
    const grid = board("ag-snake", tr("ساحة الثعبان", "Snake board"));
    const size = 14;
    const spots = Array.from({length: size * size}, () => {
      const spot = element("div", "ag-spot");
      spot.setAttribute("aria-hidden", "true");
      grid.append(spot);
      return spot;
    });
    let body = [size * 7 + 5, size * 7 + 4, size * 7 + 3], heading = [0,1];
    let next = heading, turned = false, food = size * 7 + 9;
    function draw(state) {
      const active = new Set(body);
      spots.forEach((cell, i) => {
        cell.classList.toggle("ag-sbody", active.has(i));
        cell.classList.toggle("ag-shead", body[0] === i);
        cell.classList.toggle("ag-food", i === food);
      });
      score.textContent = tr("النقاط: ", "Score: ") + fmt(body.length - 3);
      if (state) status.textContent = state === "paused" ? tr("اللعبة متوقفة مؤقتًا.", "Game paused.") :
        state === "won" ? tr("فزت! ملأت اللوحة.", "You won! You filled the board.") :
        state === "ended" ? tr("انتهت الجولة. جرّب مرة أخرى.", "Round over. Try again.") :
        tr("اجمع الطعام وتجنّب الحواف وذيل الثعبان.", "Collect food and avoid the walls and your tail.");
    }
    function move(key) {
      const proposed = {ArrowLeft:[0,-1], ArrowRight:[0,1], ArrowUp:[-1,0], ArrowDown:[1,0]}[key];
      if (!turned && proposed && (heading[0] + proposed[0] || heading[1] + proposed[1]) &&
          (heading[0] !== proposed[0] || heading[1] !== proposed[1])) {
        next = proposed; turned = true;
      }
    }
    function tick() {
      heading = next; turned = false;
      const row = Math.floor(body[0] / size) + heading[0], col = body[0] % size + heading[1];
      if (row < 0 || row >= size || col < 0 || col >= size) return 0;
      const head = row * size + col, ate = head === food;
      if ((ate ? body : body.slice(0,-1)).includes(head)) return 0;
      body.unshift(head);
      if (ate) {
        const used = new Set(body);
        const empty = spots.map((_, i) => i).filter(i => !used.has(i));
        food = empty.length ? empty[Math.floor(Math.random() * empty.length)] : -1;
      } else body.pop();
      draw();
      return food < 0 ? -1 : Math.max(115, 360 - (body.length - 3) * 14);
    }
    tick.initial = 400;
    const off = motor([move, arrowLabels()], tick, draw);
    instructions(tr("استخدم الأسهم أو أزرار الاتجاهات. كل لقمة تزيد طول الثعبان وسرعته.",
                    "Use arrow keys or the direction buttons. Every bite grows the snake and speeds it up."));
    return off;
  }

  const games = {memory, lights, "tic-tac-toe": tictactoe, sprint, snake};
  function play(focus) {
    cleanup();
    stage.replaceChildren();
    stage.classList.add("ag-stage");
    stage.hidden = false;
    stage.tabIndex = -1;
    launch.hidden = true;
    cleanup = games[section.dataset.arcadeGame]();
    if (focus) stage.focus({preventScroll:true});
  }
  if (Object.hasOwn(games, section.dataset.arcadeGame)) launch.addEventListener("click", () => play(true));
})();
