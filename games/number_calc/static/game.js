/* Number Calculation Blitz — frontend controller. */
(function () {
  'use strict';

  const CONFIG = window.GAME_CONFIG;
  const API = CONFIG.route_prefix + '/api';
  const ROUND_QUESTIONS = CONFIG.round_questions;
  const STARTING_LIVES = CONFIG.starting_lives;
  const FEEDBACK_MS = 1200; // pause to show the answer before advancing

  // --- DOM references -------------------------------------------------------
  const el = (id) => document.getElementById(id);
  const intro = el('intro-screen');
  const gameScreen = el('game-screen');
  const summaryScreen = el('summary-screen');
  const difficultySelector = el('difficulty-selector');
  const startBtn = el('start-btn');
  const againBtn = el('again-btn');
  const statScore = el('stat-score');
  const statStreak = el('stat-streak');
  const statLives = el('stat-lives');
  const statProgress = el('stat-progress');
  const timerBar = el('timer-bar');
  const timerText = el('timer-text');
  const questionEl = el('question');
  const optionsEl = el('options');
  const feedbackEl = el('feedback');
  const summaryStats = el('summary-stats');

  // --- State ----------------------------------------------------------------
  const state = {
    stars: 3,
    score: 0,
    streak: 0,
    bestStreak: 0,
    lives: STARTING_LIVES,
    questionIndex: 0,
    correctCount: 0,
    answeredCount: 0,
    current: null,
    timerId: null,
    deadline: 0,
    timeLimit: 0,
    busy: false,
  };

  // --- Difficulty selector --------------------------------------------------
  function renderDifficulties() {
    difficultySelector.innerHTML = '';
    for (let s = CONFIG.stars_min; s <= CONFIG.stars_max; s++) {
      const d = CONFIG.difficulties[s];
      const btn = document.createElement('button');
      btn.className = 'diff-btn' + (s === state.stars ? ' selected' : '');
      btn.innerHTML =
        '<span class="diff-stars">' + '★'.repeat(s) + '☆'.repeat(CONFIG.stars_max - s) + '</span>' +
        '<span class="diff-label">' + d.label + '</span>' +
        '<span class="diff-time">' + d.time_limit + 's</span>' +
        '<span class="diff-desc">' + d.description + '</span>';
      btn.addEventListener('click', () => selectDifficulty(s));
      difficultySelector.appendChild(btn);
    }
  }

  function selectDifficulty(s) {
    state.stars = s;
    renderDifficulties();
  }

  // --- Screen helpers -------------------------------------------------------
  function show(screen) {
    [intro, gameScreen, summaryScreen].forEach((s) => s.classList.add('hidden'));
    screen.classList.remove('hidden');
  }

  // --- Stats ----------------------------------------------------------------
  function renderStats() {
    statScore.textContent = 'Score: ' + state.score;
    statStreak.textContent = 'Streak: ' + state.streak;
    statLives.textContent = 'Lives: ' + '❤'.repeat(state.lives) + '🖤'.repeat(STARTING_LIVES - state.lives);
    statProgress.textContent = (state.questionIndex + 1) + '/' + ROUND_QUESTIONS;
  }

  // --- Round lifecycle ------------------------------------------------------
  function startRound() {
    state.score = 0;
    state.streak = 0;
    state.bestStreak = 0;
    state.lives = STARTING_LIVES;
    state.questionIndex = 0;
    state.correctCount = 0;
    state.answeredCount = 0;
    show(gameScreen);
    renderStats();
    nextQuestion();
  }

  async function nextQuestion() {
    if (state.lives <= 0 || state.questionIndex >= ROUND_QUESTIONS) {
      endRound();
      return;
    }
    state.busy = false;
    feedbackEl.textContent = '';
    feedbackEl.className = 'feedback';
    try {
      const res = await fetch(API + '/question', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ stars: state.stars }),
      });
      const data = await res.json();
      state.current = data;
      state.timeLimit = data.time_limit;
      renderQuestion(data);
      startTimer();
    } catch (err) {
      feedbackEl.textContent = 'Error loading question. Please try again.';
      feedbackEl.className = 'feedback feedback-error';
    }
  }

  function renderQuestion(data) {
    questionEl.textContent = data.expression + ' = ?';
    optionsEl.innerHTML = '';
    data.options.forEach((value, i) => {
      const btn = document.createElement('button');
      btn.className = 'option-btn';
      btn.innerHTML = '<span class="key-hint">' + (i + 1) + '</span><span>' + value + '</span>';
      btn.addEventListener('click', () => chooseOption(i));
      optionsEl.appendChild(btn);
    });
  }

  function chooseOption(index) {
    if (state.busy || !state.current) return;
    submitAnswer(state.current.options[index]);
  }

  // --- Timer ----------------------------------------------------------------
  function startTimer() {
    const limitMs = state.timeLimit * 1000;
    state.deadline = Date.now() + limitMs;
    clearInterval(state.timerId);

    // Reset the bar, then animate it down to 0 over the time limit.
    timerBar.style.transition = 'none';
    timerBar.style.width = '100%';
    timerText.textContent = state.timeLimit + 's';
    void timerBar.offsetWidth; // force reflow so the transition restarts
    timerBar.style.transition = 'width ' + state.timeLimit + 's linear';
    timerBar.style.width = '0%';

    state.timerId = setInterval(tick, 100);
  }

  function tick() {
    const remain = state.deadline - Date.now();
    timerText.textContent = Math.max(0, Math.ceil(remain / 1000)) + 's';
    if (remain <= 0) {
      clearInterval(state.timerId);
      onTimeout();
    }
  }

  function stopTimer() {
    clearInterval(state.timerId);
  }

  // --- Answering ------------------------------------------------------------
  async function submitAnswer(value) {
    if (state.busy || !state.current) return;
    state.busy = true;
    stopTimer();
    const qid = state.current.question_id;
    try {
      const res = await fetch(API + '/answer', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question_id: qid, answer: value }),
      });
      const data = await res.json();
      applyResult(data.correct, data.correct_answer, value, false);
    } catch (err) {
      state.busy = false;
      feedbackEl.textContent = 'Error checking answer.';
      feedbackEl.className = 'feedback feedback-error';
    }
  }

  function onTimeout() {
    if (state.busy || !state.current) return;
    state.busy = true;
    const qid = state.current.question_id;
    // Send a null answer: the server treats it as a timeout and reveals the answer.
    fetch(API + '/answer', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ question_id: qid, answer: null }),
    })
      .then((res) => res.json())
      .then((data) => applyResult(false, data.correct_answer, null, true))
      .catch(() => { state.busy = false; nextQuestion(); });
  }

  function applyResult(correct, correctAnswer, chosen, timedOut) {
    state.answeredCount++;
    if (correct) {
      state.score += 10 + state.stars * 2; // harder difficulties award more points
      state.streak++;
      state.bestStreak = Math.max(state.bestStreak, state.streak);
      state.correctCount++;
      feedbackEl.textContent = '✅ Correct!';
      feedbackEl.className = 'feedback feedback-correct';
    } else {
      state.streak = 0;
      state.lives--;
      feedbackEl.textContent = (timedOut ? '⏰ Time up! ' : '❌ Wrong! ') + 'Answer: ' + correctAnswer;
      feedbackEl.className = 'feedback feedback-wrong';
    }
    highlightOptions(correctAnswer, chosen);
    renderStats();

    // Reveal briefly, then advance or finish the round.
    setTimeout(() => {
      state.questionIndex++;
      if (state.lives <= 0 || state.questionIndex >= ROUND_QUESTIONS) {
        endRound();
      } else {
        nextQuestion();
      }
    }, FEEDBACK_MS);
  }

  function highlightOptions(correctAnswer, chosen) {
    optionsEl.querySelectorAll('.option-btn').forEach((btn) => {
      const val = parseInt(btn.querySelector('span:last-child').textContent, 10);
      if (val === correctAnswer) btn.classList.add('correct');
      else if (chosen !== null && val === chosen) btn.classList.add('wrong');
      btn.disabled = true;
    });
  }

  // --- Summary --------------------------------------------------------------
  function endRound() {
    stopTimer();
    show(summaryScreen);
    const accuracy = state.answeredCount
      ? Math.round((state.correctCount / state.answeredCount) * 100)
      : 0;
    summaryStats.innerHTML =
      '<div class="sum-item"><span class="sum-val">' + state.score + '</span><span class="sum-label">Score</span></div>' +
      '<div class="sum-item"><span class="sum-val">' + state.correctCount + '/' + state.answeredCount + '</span><span class="sum-label">Correct</span></div>' +
      '<div class="sum-item"><span class="sum-val">' + accuracy + '%</span><span class="sum-label">Accuracy</span></div>' +
      '<div class="sum-item"><span class="sum-val">' + state.bestStreak + '</span><span class="sum-label">Best Streak</span></div>';
  }

  // --- Keyboard -------------------------------------------------------------
  document.addEventListener('keydown', (e) => {
    if (e.key >= '1' && e.key <= '4' && !gameScreen.classList.contains('hidden')) {
      const idx = parseInt(e.key, 10) - 1;
      const btns = optionsEl.querySelectorAll('.option-btn');
      if (btns[idx] && !btns[idx].disabled) btns[idx].click();
    } else if (e.key === 'Enter') {
      if (!intro.classList.contains('hidden') || !summaryScreen.classList.contains('hidden')) {
        startRound();
      }
    }
  });

  // --- Boot -----------------------------------------------------------------
  startBtn.addEventListener('click', startRound);
  againBtn.addEventListener('click', startRound);
  renderDifficulties();
  show(intro);
})();

