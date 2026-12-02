/* =========================================================================
   FEEL vs. NOT FEEL STUDY
   jsPsych / Cognition.run
   Built from the master's study code (population manipulation version).

   Design (2 x 2 between subjects)
     Emotion instruction : Feel vs. Not Feel
                           (Not Feel = detached / objective processing)
     Partner help rate   : partner helps on 70% vs 30% of trials
     One partner per participant. Which face / initials the partner has is
     randomised independently of help rate.
     80 trials: 8 sections of 10, same partner throughout.

   Trial structure
     every trial : fixation -> expectation -> outcome -> typing task if not helped
     probe trial : fixation -> expectation -> PRE emotion -> outcome
                   -> typing task if not helped -> POST emotion
     probe trials are every 5th trial (5, 10, ... 80), identical in both
     conditions.

   Extra screens inside the main task (fixed positions, see MEMORY_CHECKS and
   ATTENTION_CHECKS below)
     memory checks    : 2 per section (16 total), asking about the trial two
                        back. Never after the first two trials of a section,
                        never immediately before an emotion trial, and at
                        least 3 trials apart.
     attention checks : 1 per pair of sections (4 total). Never immediately
                        before an emotion trial and at least 3 trials from
                        any memory check.

   Data note
     jsPsych 7 and 8 both overwrite a custom `trial_type` in the data with the
     plugin name, so every screen here is labelled with `event` instead.
   ========================================================================= */

// Get SONA ID from URL
const urlParams = new URLSearchParams(window.location.search);
const sona_id = urlParams.get('sona_id');

const jsPsych = initJsPsych({
  // Ignores keypresses faster than this on keyboard-response screens, so a
  // held or repeated SPACEBAR cannot carry over and skip the next screen.
  minimum_valid_rt: 300,

  // Text pages (instructions, questionnaires) add the "text-page" class to
  // the content area so they share one width and top position; it is
  // cleared here before every screen so trial screens stay centred.
  on_trial_start: () => {
    const c = document.querySelector('.jspsych-content');
    if (c) c.classList.remove('text-page');
  },
  on_trial_finish: saveBrowserTiming
});

// ============ BROWSER TIMING ============

const TIMED_SCREENS = new Set([
  'fixation', 'expectation', 'emotion_rating', 'outcome', 'typing_task', 'memory_check', 'attention_check'
]);
const TIMED_RESPONSES = new Set(['expectation', 'emotion_rating', 'outcome', 'memory_check', 'attention_check']);
let activeTiming = null;
let pendingFixation = null;
let refreshPeriod = null;
let mainWindowSize = null;

function measureRefreshIntervals() {
  return new Promise(resolve => {
    const intervals = [];
    let previous = null;
    let request;
    const timeout = setTimeout(() => {
      cancelAnimationFrame(request);
      resolve(null);
    }, 5000);
    function sample(timestamp) {
      if (previous !== null && timestamp > previous) intervals.push(timestamp - previous);
      previous = timestamp;
      if (intervals.length === 60) {
        clearTimeout(timeout);
        resolve(intervals);
      } else {
        request = requestAnimationFrame(sample);
      }
    }
    request = requestAnimationFrame(sample);
  });
}

function appendFrame(fixation, timestamp) {
  if (timestamp > fixation.lastFrame) {
    fixation.intervals.push(timestamp - fixation.lastFrame);
    fixation.lastFrame = timestamp;
  }
}

function clearPendingFixation() {
  if (pendingFixation) {
    cancelAnimationFrame(pendingFixation.request);
    pendingFixation = null;
  }
}

function startBrowserTiming(data) {
  const timing = { onset: null, response: null, fixation: null };
  activeTiming = timing;
  if (data.event === 'fixation') {
    clearPendingFixation();
    if (!mainWindowSize) {
      mainWindowSize = { window_width: window.innerWidth, window_height: window.innerHeight };
    }
  }
  timing.request = requestAnimationFrame(timestamp => {
    timing.request = null;
    timing.onset = timestamp;
    if (data.event === 'fixation') {
      const fixation = { trialNumber: data.trial_number, lastFrame: timestamp, intervals: [] };
      function sample(nextTimestamp) {
        appendFrame(fixation, nextTimestamp);
        fixation.request = requestAnimationFrame(sample);
      }
      fixation.request = requestAnimationFrame(sample);
      pendingFixation = fixation;
    } else if (data.event === 'expectation' && !data.is_practice && pendingFixation) {
      const fixation = pendingFixation;
      clearPendingFixation();
      if (fixation.trialNumber === data.trial_number) {
        appendFrame(fixation, timestamp);
        timing.fixation = fixation.intervals;
      }
    }
  });
  if (data.event === 'outcome') {
    document.addEventListener('keydown', recordOutcomeResponse, true);
  }
}

function recordTimedResponse(event) {
  if (activeTiming && Number.isFinite(event.timeStamp) && event.timeStamp >= 0) {
    activeTiming.response = event.timeStamp;
  }
}

function recordOutcomeResponse(event) {
  // The plugin still decides which Space press qualifies. Capture before its
  // listener so the accepted key's timestamp is available when the row saves.
  if (event.key === ' ') recordTimedResponse(event);
}

function saveBrowserTiming(data) {
  if (mainWindowSize) Object.assign(data, mainWindowSize);
  if (!activeTiming) return;
  const timing = activeTiming;
  activeTiming = null;
  if (timing.request !== null) cancelAnimationFrame(timing.request);
  if (data.event === 'outcome') document.removeEventListener('keydown', recordOutcomeResponse, true);
  if (data.event === 'expectation' && !data.is_practice) clearPendingFixation();

  data.onset_ms = timing.onset;
  if (TIMED_RESPONSES.has(data.event)) data.response_ms = timing.response;
  if (timing.fixation) {
    // The fixation row was already sent. Save its end and intervals on the
    // following expectation row with the same trial number.
    data.offset_ms = timing.onset;
    data.frame_intervals_ms = JSON.stringify(timing.fixation);
    data.late_frames = refreshPeriod === null ? null :
      timing.fixation.filter(interval => interval > 1.5 * refreshPeriod).length;
  }
}

// ============ CONFIGURATION ============

const N_SECTIONS = 8;
const TRIALS_PER_SECTION = 10;
const N_TRIALS = N_SECTIONS * TRIALS_PER_SECTION;                       // 80

const HELP_RATES = { high: 0.70, low: 0.30 };

// Emotion probe on every Nth trial. Change to 10 for the sparser version
// mentioned in the design notes (then re-check the check positions below).
const PROBE_EVERY = 5;

// true  = every participant sees exactly the intended proportion of help,
//         balanced within each section and shuffled.
// false = independent coin flip on each trial.
const USE_FIXED_SCHEDULE = true;

// Fixed positions, as "after trial N of the section" (1 to 10). Each memory
// check asks about the trial before N, i.e. two trials back from the
// participant's point of view. Rules (Thalia's comments):
//   memory    : 2 per section, not after trial 1 or 2 of a section, not
//               after trial 4 or 9 (those come right before an emotion
//               trial), at least 3 trials from the other memory check
//   attention : 1 per pair of sections, not right before an emotion trial,
//               at least 3 trials from any memory check (also across the
//               section break)
// The patterns vary across sections so the checks are not predictable.
const MEMORY_CHECKS = {
  1: [3, 7], 2: [5, 8], 3: [3, 6], 4: [5, 8],
  5: [3, 8], 6: [3, 7], 7: [3, 6], 8: [5, 8]
};
const ATTENTION_CHECKS = { 2: 2, 3: 10, 6: 10, 8: 2 };

// ---- random assignment ----
// Optional URL overrides, for testing only: ?condition=feel|notfeel and
// ?help=high|low. SONA links never carry these.
const forcedCondition = urlParams.get('condition');
const forcedHelp = urlParams.get('help');

const condition = (forcedCondition === 'feel' || forcedCondition === 'notfeel')
  ? forcedCondition
  : (Math.random() < 0.5 ? 'feel' : 'notfeel');

const help_condition = (forcedHelp === 'high' || forcedHelp === 'low')
  ? forcedHelp
  : (Math.random() < 0.5 ? 'high' : 'low');

const assignment_source = (forcedCondition || forcedHelp) ? 'url_override' : 'random';

function shuffle(arr) {
  const a = arr.slice();
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}

// Face and initials are drawn independently of help rate, so nothing about
// how the partner looks is confounded with how often they help.
const identity = shuffle([
  { name: 'D.J.', image: 'Benefactor B.png' },
  { name: 'M.J.', image: 'Benefactor C.png' }
])[0];

const partner = {
  key: 'partner',
  slot: 1,
  name: identity.name,
  image: identity.image,
  help_level: help_condition,
  help_prob: HELP_RATES[help_condition]
};

const practice_partner = { key: 'practice', slot: 0, name: 'Z.I.', image: 'Benefactor A.png', help_level: 'practice', help_prob: 0.50 };

jsPsych.data.addProperties({
  sona_id: sona_id,
  condition: condition,
  help_condition: help_condition,
  assignment_source: assignment_source,
  partner_image: partner.image
});

// ============ OUTCOME SCHEDULE ============

// Returns outcome_schedule[section][trial], 1 = helped.
function buildOutcomeSchedule(pHelp, nSections, trialsPerSection) {
  const total = nSections * trialsPerSection;
  const totalHelp = Math.round(total * pHelp);
  const base = Math.floor(totalHelp / nSections);
  const remainder = totalHelp - base * nSections;
  const perSection = new Array(nSections).fill(base);
  // spread any leftover help trials over randomly chosen sections
  const order = shuffle([...Array(nSections).keys()]);
  for (let i = 0; i < remainder; i++) perSection[order[i]] += 1;
  return perSection.map(k =>
    shuffle(Array.from({ length: trialsPerSection }, (_, i) => (i < k ? 1 : 0)))
  );
}

const outcome_schedule = USE_FIXED_SCHEDULE
  ? buildOutcomeSchedule(partner.help_prob, N_SECTIONS, TRIALS_PER_SECTION)
  : null;

// ============ LEARNING STATE ============
// The practice partner and the main partner keep separate histories, so
// lagged values never carry over from the practice trials.

const partnerState = {};
function getState(key) {
  if (!partnerState[key]) {
    partnerState[key] = { lastExpectation: null, lastRpe: null, lastOutcome: null, outcomes: {} };
  }
  return partnerState[key];
}

// ============ CONDITION TEXT ============

const COMMON_INSTRUCTION =
  'While your overall goal in the task is to learn about your partner, there are different ways you could approach this task. Importantly, we would like you to approach the task in a specific way:';

const CONDITION_INSTRUCTION = {
  feel: 'In particular, as you go through the task, pay attention to how each outcome makes you feel, and allow yourself to experience whatever emotional reaction comes up. Do not try to reduce or distance yourself from your emotions. Let yourself feel the emotion fully, while using what happens in the task to learn about your partner.',
  notfeel: 'In particular, as you go through the task, pay attention to each outcome in an objective and factual way. Try to view what happens as a detached observer, and approach it in a neutral, unemotional way. Try not to let what happens affect your emotions, instead just treat it as information and use it to learn about your partner.'
};

// Core reminder wording. Used in the reminder box, the "Before the main
// task" screen and the comprehension check, so all three always match.
const CONDITION_REMINDER_CORE = {
  feel: 'Allow yourself to fully experience any emotional reactions you have during the task, while learning about your partner',
  notfeel: 'Approach the task in an objective, detached, unemotional way, while learning about your partner'
};
const lowerFirst = t => t.charAt(0).toLowerCase() + t.slice(1);

const CONDITION_REMINDER = {
  feel: 'Reminder: ' + CONDITION_REMINDER_CORE.feel + '.',
  notfeel: 'Reminder: ' + CONDITION_REMINDER_CORE.notfeel + '.'
};

// Short summary used inside the end-of-task difficulty item
const CONDITION_SUMMARY = {
  feel: 'allowing yourself to fully feel your emotional reactions',
  notfeel: 'staying objective, detached, and unemotional'
};

function reminder_box() {
  return `<div class="strategy-reminder">${CONDITION_REMINDER[condition]}</div>`;
}

// ============ PRELOAD ============

const preload = {
  type: jsPsychPreload,
  images: [
    'Benefactor A.png',
    'Benefactor B.png',
    'Benefactor C.png',
    'HELP.png',
    'NO HELP.png',
    'emotion_rating_example.png'
  ],
  data: { event: 'preload' }
};

const fullscreen_trial = {
  type: jsPsychFullscreen,
  fullscreen_mode: true,
  message: '<p class="fullscreen-message">The experiment will switch to full screen mode when you press SPACEBAR or the button below.</p>',
  button_label: 'Press SPACEBAR or click here to begin',
  data: { event: 'fullscreen' },
  on_load: function () {
    function spaceHandler(e) {
      if (e.code === 'Space') {
        e.preventDefault();
        const btn = document.querySelector('.jspsych-btn');
        if (btn) {
          btn.click();
          document.removeEventListener('keydown', spaceHandler);
        }
      }
    }
    document.addEventListener('keydown', spaceHandler);
  }
};

// ============ SHARED KEYBOARD HANDLING ============
// Only one spacebar handler is ever registered at a time.

let activeSpaceHandler = null;

// Set per trial by sliderTrial(). When true the spacebar only advances once
// the slider sits at its maximum. Used by the attention checks.
let requireSliderMax = false;
let failedMaxAttempts = 0;

// Time from slider onset to the first time the slider was moved. Separate
// from rt, which also includes the SPACEBAR press.
let sliderOnset = null;
let firstMoveRt = null;

// Marks the current screen as a text page (see on_trial_start above).
function markTextPage() {
  const c = document.querySelector('.jspsych-content');
  if (c) c.classList.add('text-page');
}

function clearSpaceHandler() {
  if (activeSpaceHandler) {
    document.removeEventListener('keydown', activeSpaceHandler);
    activeSpaceHandler = null;
  }
}

function setSpaceHandler(fn) {
  clearSpaceHandler();
  activeSpaceHandler = fn;
  document.addEventListener('keydown', activeSpaceHandler);
}

const SLIDER_PROMPT =
  '<p class="slider-instruction">Click on the bar to move the slider. You must click somewhere to register a response.</p>';

function sliderOnLoad() {
  // The plugin's own Continue button is hidden on slider screens; the
  // spacebar is the only way forward.
  const continueBtn = document.getElementById('jspsych-html-slider-response-next');
  if (continueBtn) {
    continueBtn.style.display = 'none';
    continueBtn.style.visibility = 'hidden';
  }
  const sliderContainer = document.querySelector('.jspsych-html-slider-response-container');
  const alreadyWrapped = sliderContainer && sliderContainer.parentNode &&
    sliderContainer.parentNode.classList &&
    sliderContainer.parentNode.classList.contains('slider-container-wrapper');
  if (sliderContainer && !alreadyWrapped) {
    const wrapper = document.createElement('div');
    wrapper.className = 'slider-container-wrapper';
    sliderContainer.parentNode.insertBefore(wrapper, sliderContainer);
    wrapper.appendChild(sliderContainer);
  }
  const slider = document.querySelector('.jspsych-slider');
  if (!slider) return;

  sliderOnset = performance.now();
  firstMoveRt = null;
  const start = Number(slider.value);
  let moved = false;
  const markMoved = () => {
    if (firstMoveRt === null) firstMoveRt = Math.round(performance.now() - sliderOnset);
    if (Number(slider.value) !== start) moved = true;
  };
  // Any click or touch on the bar counts as a response, as the on-screen
  // instruction says. In the master's version only a change in value counted,
  // so clicking exactly on the starting point (Neutral, or 50%) left the
  // participant stuck until they moved away and back. That would have made a
  // Neutral emotion rating harder to give, which matters most in Not Feel.
  const markClicked = () => {
    if (firstMoveRt === null) firstMoveRt = Math.round(performance.now() - sliderOnset);
    moved = true;
  };
  slider.addEventListener('input', markMoved);
  slider.addEventListener('change', markMoved);
  slider.addEventListener('pointerdown', markClicked);

  setSpaceHandler(function (e) {
    if (e.code !== 'Space') return;
    e.preventDefault();
    if (!moved) return;
    if (requireSliderMax && Number(slider.value) !== Number(slider.max)) {
      failedMaxAttempts++;
      return;
    }
    const btn = document.getElementById('jspsych-html-slider-response-next');
    if (btn && !btn.disabled) {
      clearSpaceHandler();
      recordTimedResponse(e);
      btn.click();
    }
  });
}

// Generic slider trial builder
function sliderTrial(cfg) {
  return {
    type: jsPsychHtmlSliderResponse,
    stimulus: cfg.stimulus,
    labels: cfg.labels,
    min: cfg.min,
    max: cfg.max,
    slider_start: cfg.slider_start,
    slider_width: 800,
    require_movement: true,
    button_label: 'Continue',
    prompt: SLIDER_PROMPT,
    data: cfg.data,
    on_load: function () {
      requireSliderMax = !!cfg.require_max;
      failedMaxAttempts = 0;
      sliderOnLoad();
    },
    on_finish: function (data) {
      clearSpaceHandler();
      data.first_move_rt = firstMoveRt;
      if (cfg.on_finish) cfg.on_finish(data);
      requireSliderMax = false;
    }
  };
}

// ============ CORE TRIAL FUNCTIONS ============

function fixation_screen(ctx) {
  return {
    type: jsPsychHtmlKeyboardResponse,
    stimulus: '<div class="next-trial-message">Next trial starting...</div>',
    choices: "NO_KEYS",
    trial_duration: 1250,
    data: Object.assign({ event: 'fixation' }, ctx.tags)
  };
}

const PERCENT_LABELS = [
  '<span class="lbl-main">0%</span><br><span class="lbl-sub">Definitely will not help</span>',
  '<span class="lbl-main">10%</span>',
  '<span class="lbl-main">20%</span>',
  '<span class="lbl-main">30%</span>',
  '<span class="lbl-main">40%</span>',
  '<span class="lbl-main">50%</span>',
  '<span class="lbl-main">60%</span>',
  '<span class="lbl-main">70%</span>',
  '<span class="lbl-main">80%</span>',
  '<span class="lbl-main">90%</span>',
  '<span class="lbl-main">100%</span><br><span class="lbl-sub">Definitely will help</span>'
];

// Trial level expectation about the partner (every trial).
function expectation_trial(person, ctx) {
  return sliderTrial({
    stimulus: `
      <div class="rating-header expectation-container">
        <h2>${person.name}</h2>
        <img src="${person.image}" class="benefactor-image" alt="${person.name}">
        <p class="slider-question-title">How likely is ${person.name} to help you on this trial?</p>
      </div>
      <div class="spacebar-instruction">Press SPACEBAR to continue</div>`,
    labels: PERCENT_LABELS,
    min: 0,
    max: 100,
    slider_start: 50,
    data: Object.assign({ event: 'expectation' }, ctx.tags),
    on_finish: function (data) {
      const st = getState(person.key);
      ctx.expectation = data.response;
      ctx.expectation_rt = data.rt;
      ctx.expectation_first_move_rt = data.first_move_rt;
      // previous encounter with THIS partner only (null on their first trial)
      ctx.prev_expectation = st.lastExpectation;
      ctx.prev_outcome = st.lastOutcome;
      ctx.prev_rpe = st.lastRpe;
      ctx.update_from_prev = st.lastExpectation === null ? null : data.response - st.lastExpectation;
      data.prev_expectation = ctx.prev_expectation;
      data.prev_outcome = ctx.prev_outcome;
      data.prev_rpe = ctx.prev_rpe;
      data.update_from_prev = ctx.update_from_prev;
      st.lastExpectation = data.response;
    }
  });
}

// Outcome screen
function outcome_screen(person, outcome01, ctx) {
  const helped = outcome01 === 1;
  return {
    type: jsPsychHtmlKeyboardResponse,
    stimulus: `
      <div class="outcome-container">
        <img src="${helped ? 'HELP.png' : 'NO HELP.png'}" class="outcome-image" alt="${helped ? 'Help' : 'No Help'}">
        <div class="outcome-box ${helped ? 'help-outcome' : 'no-help-outcome'}">
          <p>${person.name} chose to ${helped ? 'HELP' : 'NOT HELP'} you.</p>
          ${helped
            ? '<p>They completed the typing task for you.</p>'
            : '<p>You will need to complete the typing task yourself next.</p>'}
        </div>
      </div>
      <div class="spacebar-instruction" id="continue-message" style="visibility:hidden;">Press SPACEBAR to continue</div>
    `,
    choices: [' '],
    trial_duration: null,
    data: Object.assign({ event: 'outcome', outcome: outcome01 }, ctx.tags),
    on_load: function () {
      clearSpaceHandler();
      setTimeout(() => {
        const msg = document.getElementById('continue-message');
        if (msg) msg.style.visibility = 'visible';
      }, 1000);
    },
    // One row per trial with everything the learning analysis needs.
    on_finish: function (data) {
      const st = getState(person.key);
      ctx.outcome = outcome01;
      ctx.rpe = (outcome01 * 100) - ctx.expectation;
      data.expectation = ctx.expectation;
      data.expectation_rt = ctx.expectation_rt;
      data.expectation_first_move_rt = ctx.expectation_first_move_rt;
      data.rpe = ctx.rpe;
      data.prev_expectation = ctx.prev_expectation;
      data.prev_outcome = ctx.prev_outcome;
      data.prev_rpe = ctx.prev_rpe;
      data.update_from_prev = ctx.update_from_prev;
      data.pre_emotion = ctx.is_probe ? ctx.pre_emotion : null;
      st.lastRpe = ctx.rpe;
      st.lastOutcome = outcome01;
      st.outcomes[ctx.trial_in_partner] = outcome01;
    }
  };
}

// Typing task
function typing_task(ctx) {
  return {
    type: jsPsychHtmlKeyboardResponse,
    stimulus: `
      <div class="typing-task center">
        <h2>Typing Task</h2>
        <p>Type <strong>1</strong> and press <strong>SPACEBAR</strong> to submit.</p>
        <p class="muted">Repeat 20 times.</p>
        <div class="input-wrap">
          <input type="text" class="ones-box" id="ones-box" maxlength="1"
                 autocomplete="off" autocapitalize="off" spellcheck="false" />
        </div>
        <div class="progress-bar-container">
          <div class="progress-bar-fill" id="progress-fill" style="width:0%"></div>
        </div>
        <div class="progress-text" id="progress-text">Progress: 0 / 20</div>
      </div>
    `,
    choices: "NO_KEYS",
    data: Object.assign({ event: 'typing_task' }, ctx.tags),
    on_load: () => {
      clearSpaceHandler();
      const input = document.getElementById('ones-box');
      const progressFill = document.getElementById('progress-fill');
      const progressText = document.getElementById('progress-text');
      let count = 0;
      const target = 20;
      let canSubmit = true;
      input.focus();
      input.addEventListener('paste', e => e.preventDefault());
      const handleKey = (e) => {
        if (e.key === ' ' && input.value === '1' && canSubmit) {
          e.preventDefault();
          canSubmit = false;
          count++;
          progressFill.style.width = ((count / target) * 100) + '%';
          progressText.textContent = `Progress: ${count} / ${target}`;
          input.value = '';
          if (count >= target) {
            input.removeEventListener('keydown', handleKey);
            input.blur();
            setTimeout(() => { jsPsych.finishTrial({ typing_completed: true, typing_count: count }); }, 50);
          } else {
            setTimeout(() => { canSubmit = true; input.focus(); }, 250);
          }
        }
      };
      input.addEventListener('keydown', handleKey);
      input.addEventListener('input', () => { if (input.value !== '1' && input.value !== '') input.value = ''; });
    }
  };
}

// ============ RATING SCREENS ============

// Four example words per endpoint, matching the definitions screen.
const EMOTION_LABELS = [
  '<span class="lbl-main">Very Negative</span><br><span class="lbl-sub">(e.g., sad, worried, frustrated, annoyed)</span>',
  '<span class="lbl-main">Neutral</span>',
  '<span class="lbl-main">Very Positive</span><br><span class="lbl-sub">(e.g., happy, joyful, grateful, relieved)</span>'
];

function outcome_reminder_html(received_help, person_name) {
  if (received_help === null) {
    return '<div class="outcome-reminder-spacer"></div>';
  }
  const cls = received_help ? 'help-border' : 'no-help-border';
  const img = received_help ? 'HELP.png' : 'NO HELP.png';
  const txt = received_help ? 'chose to HELP you.' : 'chose to NOT HELP you.';
  return `
    <div class="outcome-reminder-wrapper">
      <div class="outcome-reminder ${cls}">
        <span>${person_name ? person_name + ' ' : ''}${txt}</span>
        <img src="${img}" alt="${received_help ? 'Help' : 'No Help'}">
      </div>
    </div>`;
}

// Emotion rating, probe trials only. Identical wording at the start and end
// of a trial; only the outcome reminder differs.
function emotion_rating(person, received_help, timing, ctx) {
  return sliderTrial({
    stimulus: `
      <div class="rating-header">
        ${outcome_reminder_html(received_help, person.name)}
        <p class="slider-question-title">
          Please rate your EMOTIONS about this person right now.
          <br><span class="question-sub">(i.e., how much you actively feel positive or negative emotions toward them)</span>
        </p>
      </div>
      <div class="spacebar-instruction">Press SPACEBAR to continue</div>`,
    labels: EMOTION_LABELS,
    min: -100,
    max: 100,
    slider_start: 0,
    data: Object.assign({ event: 'emotion_rating', rating_timing: timing, received_help: received_help }, ctx.tags),
    on_finish: function (data) {
      if (timing === 'pre') {
        ctx.pre_emotion = data.response;
      } else {
        data.pre_emotion = ctx.pre_emotion;
        data.post_emotion = data.response;
        data.emotion_change = data.response - ctx.pre_emotion;
        data.expectation = ctx.expectation;
        data.outcome = ctx.outcome;
        data.rpe = ctx.rpe;
      }
    }
  });
}

// Attention check, styled to blend in with the emotion ratings. A standalone
// extra screen; SPACEBAR only advances once the slider is at the far right.
function attention_check(check_num, after_trial, ctxTags) {
  return sliderTrial({
    stimulus: `
      <div class="rating-header">
        <div class="outcome-reminder-spacer"></div>
        <p class="slider-question-title">
          To confirm you are paying attention, please move the slider all the way to the right, then press SPACEBAR.
        </p>
      </div>
      <div class="spacebar-instruction">Press SPACEBAR to continue</div>`,
    labels: EMOTION_LABELS,
    min: -100,
    max: 100,
    slider_start: 0,
    require_max: true,
    data: Object.assign({ event: 'attention_check', check_number: check_num, after_trial: after_trial }, ctxTags),
    on_finish: function (data) {
      // reachable only at the far right, so this is always true; the useful
      // signal is how many early presses it took and how long it took
      data.attention_passed = data.response === 100;
      data.attention_failed_attempts = failedMaxAttempts;
    }
  });
}

// Memory check: asks about the trial two back with the current partner.
// The correct answer is read from that partner's own history at run time.
function memory_check(person, check_num, after_trial_in_partner, ctxTags, is_practice) {
  const target = after_trial_in_partner - 1;
  return {
    type: jsPsychHtmlKeyboardResponse,
    stimulus: `
      <div class="memory-check">
        <p>Think back to <strong>two trials ago</strong> (not the trial you just finished, but the one before it).</p>
        <p>Did your partner help you on that trial?</p>
        <div class="memory-buttons">
          <button class="jspsych-btn memory-btn" data-choice="yes">Yes, they helped me</button>
          <button class="jspsych-btn memory-btn" data-choice="no">No, they did not help me</button>
        </div>
      </div>
    `,
    choices: "NO_KEYS",
    data: Object.assign({
      event: 'memory_check',
      memory_check_number: check_num,
      after_trial_in_partner: after_trial_in_partner,
      target_trial_in_partner: target,
      is_practice: !!is_practice
    }, ctxTags),
    on_load: function () {
      clearSpaceHandler();
      const t0 = performance.now();
      const btns = document.querySelectorAll('.memory-btn');
      let done = false;
      btns.forEach(b => b.addEventListener('click', function (event) {
        if (done) return;
        done = true;
        recordTimedResponse(event);
        const choice = this.getAttribute('data-choice');
        const truth = getState(person.key).outcomes[target];
        const correct_answer = truth === 1 ? 'yes' : (truth === 0 ? 'no' : null);
        const one_back = getState(person.key).outcomes[after_trial_in_partner];
        jsPsych.finishTrial({
          memory_response: choice,
          memory_rt: Math.round(performance.now() - t0),
          memory_correct_answer: correct_answer,
          memory_correct: correct_answer === null ? null : (choice === correct_answer),
          // lets us see whether a wrong answer matches the trial just finished
          matches_one_back: one_back === undefined ? null : (choice === (one_back === 1 ? 'yes' : 'no'))
        });
      }));
    }
  };
}

// ============ ROUND BUILDER ============

function build_round(person, info) {
  const is_practice = !!info.is_practice;
  const outcome = (info.forced_outcome !== undefined && info.forced_outcome !== null)
    ? info.forced_outcome
    : (Math.random() < person.help_prob ? 1 : 0);

  // Shared by every screen in this round. Values are filled in as the round
  // runs, so nothing has to be looked up from the data afterwards.
  const ctx = {
    trial_in_partner: info.trial_in_partner,
    is_probe: !!info.is_probe,
    tags: {
      partner_slot: person.slot,
      partner_name: person.name,
      partner_help_rate: person.help_prob,
      partner_help_level: person.help_level,
      trial_number: info.trial_number,
      trial_in_partner: info.trial_in_partner,
      section_number: info.section_number,
      is_probe: !!info.is_probe,
      is_practice: is_practice
    }
  };

  const seq = [];
  if (!is_practice) seq.push(fixation_screen(ctx));
  seq.push(expectation_trial(person, ctx));
  if (ctx.is_probe) seq.push(emotion_rating(person, null, 'pre', ctx));
  seq.push(outcome_screen(person, outcome, ctx));
  if (outcome === 0) seq.push(typing_task(ctx));
  if (ctx.is_probe) seq.push(emotion_rating(person, outcome === 1, 'post', ctx));
  return seq;
}

// ============ INSTRUCTION SCREEN HELPER ============

// `content` can be a string or a function returning a string (used for the
// practice memory feedback, which depends on the answer given).
function instruction_screen(content, event, centered) {
  return {
    type: jsPsychHtmlKeyboardResponse,
    stimulus: function () {
      const html = typeof content === 'function' ? content() : content;
      return `
      <div class="instruction-text">
        ${html}
      </div>
      <div class="spacebar-instruction">Press SPACEBAR to continue</div>
    `;
    },
    choices: "NO_KEYS",
    data: { event: event || 'instruction' },
    on_load: function () {
      if (!centered) markTextPage();
      const guardMs = 400;
      const t0 = performance.now();
      setSpaceHandler(function (e) {
        if (e.code !== 'Space') return;
        e.preventDefault();
        if (performance.now() - t0 < guardMs) return;
        clearSpaceHandler();
        jsPsych.finishTrial();
      });
    },
    on_finish: clearSpaceHandler
  };
}

// ============ INSTRUCTION SCREENS ============

// --- Section 1: setup and introduction ---

const welcome_screen = instruction_screen(`
  <div class="welcome-container">
    <h1>Welcome</h1>
    <p>Thank you for participating in this study.</p>
  </div>
`, 'welcome', true);

const introduction_screen = instruction_screen(`
  <p>Thank you for agreeing to take part in this study. This study explores people's impressions, feelings, and judgments when interacting with other people. There are no right or wrong answers at any point. We are interested only in your honest impressions and reactions throughout the task.</p>
  <p>Before you begin, please remove any distractions: put away your phone, turn off music, and make sure you can focus for the full session without interruption.</p>
`);

const overview_screen = instruction_screen(`
  <h2>Overview of the Study</h2>
  <p>During this study you will complete a series of trials that involve interacting with another person. On each trial, that person could choose to help you or not to help you.</p>
  <p>The person you interact with is one of the participants who completed an earlier version of this study, and their choices reflect the real choices that person made.</p>
  <p>On a given trial, if the person chose to help you, that means they completed a small typing task for you (typing the number 1 twenty times), so that you do not have to do it.</p>
  <p>If they did not choose to help you, you will need to complete that typing task yourself for that trial.</p>
  <p>Your goal in this task is to form impressions of the person you interact with, based on their choices of whether to help you or not.</p>
`);

// "Outcome" is defined here so the later instructions can use the word.
const how_each_trial_works = instruction_screen(`
  <h2>How Each Trial Works</h2>
  <ol>
    <li><strong>Expectation Rating:</strong> You will estimate how likely the person is to help you using a slider.</li>
    <li><strong>Outcome:</strong> You will then see what they decided. We call this the outcome of the trial. If they help, that means they completed a typing task for you. If they do not help, you will complete that typing task yourself.</li>
  </ol>
  <p>Let's try two short practice trials so you know what to expect.</p>
`);

// --- Section 2: practice on the basic mechanic ---

const practice_help_intro = instruction_screen(`
  <h2>Practice Example: Help</h2>
  <p>For these practice trials, you will interact with Z.I.</p>
  <p>Each person you interact with will be identified by their initials throughout the study.</p>
  <p>First, try a practice trial where Z.I. helps you.</p>
`);

const practice_nohelp_intro = instruction_screen(`
  <h2>Practice Example: No Help</h2>
  <p>Next, try a practice trial where Z.I. does not help.</p>
`);

// --- Section 3: emotion rating instructions ---
// Emotion Ratings, Emotions vs. evaluations and Recap pages use the wording
// from Hakeemi's task, as Thalia asked. The example pages are unchanged.

const emotion_intro_p1 = instruction_screen(`
  <h2>Emotion Ratings</h2>
  <p>In addition, you will also be asked to rate your emotions throughout the task. These emotion ratings will ask you how much you actively feel positive or negative emotions towards your partner, at that moment.</p>
  <p>Positive emotions include things like happiness, joy, gratitude, and relief. Negative emotions include things like sadness, worry, frustration, and annoyance.</p>
`);

const emotion_slider_example = {
  type: jsPsychHtmlKeyboardResponse,
  stimulus: `
    <div class="slider-examples-container">
      <p class="slider-examples-lead">Below is an example of the slider you will use for these ratings. You do not need to click on it, this is just for illustration.</p>
      <div class="slider-examples-wrapper">
        <div class="slider-example-item">
          <h3>Emotion Rating (example)</h3>
          <img src="emotion_rating_example.png" alt="Emotion Rating Example" class="slider-example-img">
        </div>
      </div>
    </div>
    <div class="spacebar-instruction">Press SPACEBAR to continue</div>
  `,
  choices: [' '],
  data: { event: 'slider_example' },
  on_load: function () { clearSpaceHandler(); markTextPage(); }
};

const emotion_intro_p2 = instruction_screen(`
  <p>Importantly, for this task, we want you to rate your <strong>emotions</strong> about the person, and not your <strong>evaluations</strong> of them.</p>
  <p>Though emotions and evaluations may seem similar, there are important differences between them.</p>
  <p>When rating one's emotions, this is a rating of the <strong>emotions one is actively feeling in the moment</strong>, and how positive or negative they are. On the other hand, evaluations are judgments of how much you <strong>view the situation</strong> as positive or negative.</p>
`);

const emotion_intro_p3 = instruction_screen(`
  <p>To make sure the distinction between these is clear, let's go through a few examples that will show how they can sometimes come apart.</p>
  <p>For instance, sometimes people may have positive or negative evaluations of something, without any emotions.</p>
  <p>For example, suppose someone is eating ice cream or some other pleasant-tasting food. They might evaluate the taste as positive or pleasant, without feeling any emotion in the moment.</p>
  <p>Similarly, someone might say "I like ice cream" in conversation. Here, they are evaluating ice cream as positive in the abstract, based on their knowledge of how it usually tastes, but they still might not be feeling any emotion in the moment as they evaluate this.</p>
`);

const emotion_intro_p4 = instruction_screen(`
  <p>On the other hand, imagine a case where someone receives a really thoughtful gift from a friend, and they are actively feeling emotions like happiness, joy, love, or gratitude. For example, the person might feel a rush of warmth and positivity, and they might spontaneously break out into a joyful smile. In this case, the person is actively feeling positive emotions in the moment, not merely evaluating the situation as positive.</p>
  <p>Of course, in other cases, someone might receive a gift and evaluate it as positive without actively feeling any emotions in the moment. For example, someone might like the gift, or value that the friend gave it to them, yet not be feeling any active positive emotions in the moment.</p>
  <p>And, of course, sometimes gifts could lead to negative evaluations (for example, if you did not like the gift) and negative emotions (for example, sadness, disappointment, or envy).</p>
`);

const emotion_intro_p5 = instruction_screen(`
  <p>Consider one more example of this distinction. Suppose you were watching the local news and it showed a video clip of a car crash on the highway.</p>
  <p>If you see this video, you might evaluate the car crash as negative, because you know car crashes are a bad thing, but you might not be actively feeling any emotions in the moment.</p>
  <p>On the other hand, suppose you saw this same video but learned that someone you loved was in the car crash. In this case, you likely would feel some negative emotions, most likely fear or anxiety. This could manifest as your mind being filled with worried thoughts and anxious feelings, and perhaps a tightness in your body somewhere. This is another case of actively feeling negative emotions, and not merely evaluating the situation as negative.</p>
`);

const emotion_intro_p6 = instruction_screen(`
  <p>Therefore, when rating your emotions in this task, please rate how much you are actively feeling positive or negative emotions towards your partner at that moment. Make sure your answer is based on your emotions, and not simply your evaluation of your partner or of what happened in the task.</p>
`);

const prepost_explanation = instruction_screen(`
  <p>Every few trials, you will be asked to rate your emotions <strong>twice</strong>, once before you learn whether the person helped you or not, and once after.</p>
  <p>In each case, please rate how much you are actively feeling positive or negative emotions toward the person right now, at that moment in the trial.</p>
`);

// Memory questions, introduced briefly (wording adapted from Thalia's note).
const memory_intro = instruction_screen(`
  <h2>Memory Questions</h2>
  <p>Occasionally during the task, we will also ask you whether your partner helped you <strong>two trials ago</strong>. That is, not the trial you just finished, but the one before it.</p>
  <p>This is just to check what you remember about the task. It is not essential that you are perfectly accurate on each of these, just do your best to remember.</p>
`);

// --- Section 4: condition instruction and strategy practice ---

const condition_instruction_screen = instruction_screen(`
  <h2>How to Approach the Task</h2>
  <p>${COMMON_INSTRUCTION}</p>
  <p>${CONDITION_INSTRUCTION[condition]}</p>
`, 'condition_instruction');

const strategy_practice_intro = instruction_screen(`
  <h2>Practice</h2>
  <p>Let's do two practice trials with Z.I. so you can try approaching the outcomes in this way.</p>
  <p>These practice trials will also include the emotion ratings and memory questions, so you know what those will look like in the task.</p>
  ${reminder_box()}
`, 'strategy_practice_intro');

// Practice memory question (after practice trial 4): two trials back is the
// HELP trial and the trial just finished is the NO HELP trial, so answering
// about the wrong trial shows up in the data. No feedback is shown.

// --- Comprehension check ---
// Page 1: the typing task questions, carried over unchanged.
// Page 2: one strategy question. The option list and order are the same in
// both conditions; only the correct answer differs. The third option checks
// whether anyone reads the Not Feel instruction as "ignore the outcome".
// Scored only; nobody is blocked or re-shown the instructions.

// The first two options are the reminder wording, so the correct answer is
// worded exactly like the reminder each participant sees.
const STRATEGY_COMP_OPTIONS = [
  CONDITION_REMINDER_CORE.feel,
  CONDITION_REMINDER_CORE.notfeel,
  'Ignore whether your partner helped you, and focus only on the typing task'
];
const STRATEGY_COMP_CORRECT = condition === 'feel' ? STRATEGY_COMP_OPTIONS[0] : STRATEGY_COMP_OPTIONS[1];

let compScoreP1 = null;

// The lead-in line only appears on page 1 (Thalia: page 2 would repeat it).
function comprehension_page(page_num, questions) {
  let removeSpace = null;
  return {
    type: jsPsychSurveyMultiChoice,
    button_label: 'Continue',
    preamble: page_num === 1 ? `
      <div class="survey-preamble">
        <p>Before you begin, please answer these quick questions to make sure you understand the task.</p>
      </div>
    ` : '<div class="survey-preamble"></div>',
    questions: questions,
    data: { event: 'comprehension_check', page: page_num },
    on_load: function () {
      showSurveyContinue();
      removeSpace = addSpacebarToButton();
    },
    on_finish: function (data) {
      if (removeSpace) { removeSpace(); removeSpace = null; }
      const r = data.response;
      if (page_num === 1) {
        compScoreP1 =
          (r.comp_help === 'The person completes it for me' ? 1 : 0) +
          (r.comp_nohelp === 'I complete it myself' ? 1 : 0);
        data.comprehension_score_p1 = compScoreP1;
      } else {
        data.strategy_comp_correct_answer = STRATEGY_COMP_CORRECT;
        data.comprehension_score_p2 = r.comp_strategy === STRATEGY_COMP_CORRECT ? 1 : 0;
        data.chose_ignore_option = r.comp_strategy === STRATEGY_COMP_OPTIONS[2];
        // total across both pages (0 to 3), so the exclusion rule is one number
        data.comprehension_score = (compScoreP1 || 0) + data.comprehension_score_p2;
      }
    }
  };
}

const comprehension_check_p1 = comprehension_page(1, [
  {
    prompt: 'On a trial where the person chooses to HELP you, who completes the typing task?',
    name: 'comp_help',
    options: ['The person completes it for me', 'I complete it myself'],
    required: true
  },
  {
    prompt: 'On a trial where the person does NOT help you, who completes the typing task?',
    name: 'comp_nohelp',
    options: ['The person completes it for me', 'I complete it myself'],
    required: true
  }
]);

const comprehension_check_p2 = comprehension_page(2, [
  {
    prompt: 'How were you asked to approach this task?',
    name: 'comp_strategy',
    options: STRATEGY_COMP_OPTIONS,
    required: true
  }
]);

// --- Final instructions ---

const important_notes = instruction_screen(`
  <p>You have completed the practice and are almost ready to begin the main task.</p>
  <p>Remember, ${lowerFirst(CONDITION_REMINDER_CORE[condition])}.</p>
  <p>You will interact with one person for ${N_TRIALS} trials, split into ${N_SECTIONS} sections of ${TRIALS_PER_SECTION} trials each. Feel free to take a short break between sections if needed.</p>
  <p class="inline-continue">Press the SPACEBAR to continue.</p>
`);

// ============ PARTNER INTRO AND SECTION BREAK SCREENS ============

function partner_intro(person) {
  return {
    type: jsPsychHtmlKeyboardResponse,
    stimulus: `
      <div class="benefactor-intro-container">
        <h2>You are about to start interacting with ${person.name}</h2>
        <img src="${person.image}" class="benefactor-image" alt="${person.name}">
        <p>You will interact with this same person for the whole task.</p>
        <p>When you are ready, press the SPACEBAR to begin.</p>
      </div>
      <div class="spacebar-instruction">Press SPACEBAR to continue</div>
    `,
    choices: [' '],
    data: { event: 'partner_intro', partner_name: person.name, partner_help_rate: person.help_prob },
    on_load: clearSpaceHandler
  };
}

// (No full stop is added after the initials: "D.J." already ends in one.)

// One screen at every section break, carrying the block reminder.
function section_break_screen(section_num) {
  return {
    type: jsPsychHtmlKeyboardResponse,
    stimulus: `
      <div class="block-transition-container">
        <p class="block-body-text">You have finished section ${section_num} of ${N_SECTIONS}.</p>
        <p class="block-body-text">You may take a short break here if needed.</p>
        <p class="block-body-text">For the next section, you will continue interacting with the same partner as before.</p>
        ${reminder_box()}
        <p class="block-body-text">Press SPACEBAR to begin the next section.</p>
      </div>
      <div class="spacebar-instruction">Press SPACEBAR to continue</div>
    `,
    choices: [' '],
    data: { event: 'section_break', section_number: section_num },
    on_load: clearSpaceHandler
  };
}

// ============ SPACEBAR HELPERS FOR SURVEY PAGES ============

function addSpacebarToButton(selector) {
  selector = selector || '.jspsych-btn';
  function handler(e) {
    if (e.code !== 'Space') return;
    const active = document.activeElement;
    if (active) {
      const tag = active.tagName;
      const type = (active.type || '').toLowerCase();
      if (tag === 'TEXTAREA') return;
      if (tag === 'INPUT' && (type === 'text' || type === 'number' || type === 'email' || type === '')) return;
    }
    e.preventDefault();
    const btn = document.querySelector(selector);
    if (btn) btn.click();
  }
  document.addEventListener('keydown', handler);
  return function () { document.removeEventListener('keydown', handler); };
}

function showSurveyContinue() {
  clearSpaceHandler();
  markTextPage();
  // Layout only: each question's answer options go into one block, so the
  // block can be centred under the question while the radio buttons keep a
  // shared left edge. Responses are still read by the plugin as normal.
  document.querySelectorAll('.jspsych-survey-multi-choice-question').forEach(function (q) {
    const opts = q.querySelectorAll(':scope > .jspsych-survey-multi-choice-option');
    if (!opts.length || q.querySelector('.mc-options')) return;
    const box = document.createElement('div');
    box.className = 'mc-options';
    opts[0].parentNode.insertBefore(box, opts[0]);
    opts.forEach(function (o) { box.appendChild(o); });
  });
  const jsBtn = document.querySelector('.jspsych-btn');
  if (!jsBtn) return;
  if (!document.getElementById('survey-spacebar-hint')) {
    const hint = document.createElement('p');
    hint.id = 'survey-spacebar-hint';
    hint.textContent = 'Press SPACEBAR to continue';
    jsBtn.insertAdjacentElement('afterend', hint);
  }
}

// ============ END-OF-TASK MEASURES ============

const end_intro = instruction_screen(`
  <p class="centered-line">You are almost done with the task. Before you finish, please answer a few final questions.</p>
`, 'end_intro', true);

// 0 to 100 sliders, asked once at the end. Strategy, attention, difficulty
// and success items follow the design notes; mental demand and effort are
// NASA-TLX-inspired single items, not the validated scale.
function end_slider(item, question, lowText, highText) {
  return sliderTrial({
    stimulus: `
      <div class="rating-header">
        <p class="slider-question-title">${question}</p>
      </div>
      <div class="spacebar-instruction">Press SPACEBAR to continue</div>`,
    labels: [
      `<span class="lbl-main">0</span><br><span class="lbl-sub lbl-sub-wide">${lowText}</span>`,
      `<span class="lbl-main">100</span><br><span class="lbl-sub lbl-sub-wide">${highText}</span>`
    ],
    min: 0,
    max: 100,
    slider_start: 50,
    data: { event: 'end_measure', item: item }
  });
}

const end_measures = [
  end_slider('strategy_feel',
    'In this task, how much were you allowing yourself to feel your emotional reactions?',
    'Not at all', 'Completely'),
  end_slider('strategy_detached',
    'In this task, how much were you trying to stay objective, detached, and unemotional?',
    'Not at all', 'Completely'),
  end_slider('attention_outcomes',
    'How much attention were you paying to whether your partner helped you?',
    'No attention at all', 'Complete attention'),
  end_slider('attention_feelings',
    'How much attention were you paying to your own feelings during the task?',
    'No attention at all', 'Complete attention'),
  end_slider('mental_demand',
    'How mentally demanding was the task?',
    'Very low', 'Very high'),
  end_slider('effort',
    'How hard did you have to work to complete the task?',
    'Very little', 'Very hard'),
  end_slider('strategy_mental_effort',
    `How much mental effort did it take to approach the task in the way the instructions asked you to (${CONDITION_SUMMARY[condition]})?`,
    'No effort at all', 'A great deal of effort'),
  end_slider('strategy_success',
    'How successfully were you able to approach the task in that way?',
    'Not at all successfully', 'Completely successfully')
];

// Open-ended item, required
const open_ended = {
  type: jsPsychHtmlKeyboardResponse,
  stimulus: `
    <div class="open-ended-container">
      <div class="open-ended-item">
        <label for="emotion-basis">When you were rating your emotions during the task, what were you basing these judgments on?</label>
        <textarea id="emotion-basis" rows="4"></textarea>
        <p id="emotion-warning" class="field-warning">Please answer this question before continuing.</p>
      </div>
      <div class="open-ended-actions">
        <button id="text-continue-btn" class="jspsych-btn">Continue</button>
        <p id="survey-spacebar-hint">Press SPACEBAR to continue</p>
      </div>
    </div>
  `,
  choices: 'NO_KEYS',
  data: { event: 'open_ended' },
  on_load: function () {
    clearSpaceHandler();
    markTextPage();
    const btn = document.getElementById('text-continue-btn');
    const fields = [
      { box: 'emotion-basis', warn: 'emotion-warning' }
    ];

    function validate() {
      let valid = true;
      fields.forEach(f => {
        const el = document.getElementById(f.box);
        const w = document.getElementById(f.warn);
        const ok = el && el.value.trim() !== '';
        if (el) el.classList.toggle('field-invalid', !ok);
        if (w) w.style.display = ok ? 'none' : 'block';
        if (!ok) valid = false;
      });
      return valid;
    }

    function submit() {
      if (!validate()) return;
      const emotionEl = document.getElementById('emotion-basis');
      cleanup();
      jsPsych.finishTrial({
        emotion_basis: emotionEl ? emotionEl.value : ''
      });
    }
    function handleSpace(e) {
      if (e.code !== 'Space') return;
      const active = document.activeElement;
      if (active && active.tagName === 'TEXTAREA') return;
      e.preventDefault();
      btn.click();
    }
    function cleanup() {
      document.removeEventListener('keydown', handleSpace);
      btn.removeEventListener('click', submit);
    }
    btn.addEventListener('click', submit);
    document.addEventListener('keydown', handleSpace);
  }
};

// ============ DEMOGRAPHICS ============

const demographics_age = {
  type: jsPsychHtmlKeyboardResponse,
  stimulus: `
    <div class="age-container">
      <label for="age-input">
        What is your age?<br>
        <span class="question-sub">Enter your age in numbers in the text box below, then click Continue or press SPACEBAR.</span>
      </label>
      <input id="age-input" type="text" inputmode="numeric">
      <p id="age-warning" class="field-warning">Please enter your age before continuing.</p>
      <div class="open-ended-actions">
        <button id="age-continue-btn" class="jspsych-btn">Continue</button>
        <p id="survey-spacebar-hint">Press SPACEBAR to continue</p>
      </div>
    </div>
  `,
  choices: 'NO_KEYS',
  data: { event: 'demographics_age' },
  on_load: function () {
    clearSpaceHandler();
    markTextPage();
    const input = document.getElementById('age-input');
    const btn = document.getElementById('age-continue-btn');
    function submit() {
      const ageVal = input ? input.value.trim() : '';
      if (!ageVal) {
        const warn = document.getElementById('age-warning');
        if (warn) warn.style.display = 'block';
        return;
      }
      cleanup();
      jsPsych.finishTrial({ age: ageVal });
    }
    function handleSpace(e) {
      if (e.code !== 'Space') return;
      const active = document.activeElement;
      if (active && active.id === 'age-input') return;
      e.preventDefault();
      btn.click();
    }
    function cleanup() {
      document.removeEventListener('keydown', handleSpace);
      btn.removeEventListener('click', submit);
    }
    btn.addEventListener('click', submit);
    document.addEventListener('keydown', handleSpace);
  }
};

// Free text typed into the "self-describe" / "Other" boxes. Stored as it is
// typed, because the survey plugin clears the page BEFORE on_finish runs, so
// reading the box in on_finish (as the master's version did) always gave ''.
const otherText = {};

// Adds a free-text box beside whichever option label starts with `startsWith`.
function attachOtherTextbox(startsWith, inputId) {
  otherText[inputId] = '';
  const labels = document.querySelectorAll('.jspsych-survey-multi-choice-text');
  labels.forEach(function (l) {
    if (l.textContent.trim().toLowerCase().startsWith(startsWith.toLowerCase())) {
      if (document.getElementById(inputId)) return;
      const inp = document.createElement('input');
      inp.type = 'text';
      inp.id = inputId;
      inp.placeholder = 'Please describe';
      inp.className = 'inline-other-text';
      inp.addEventListener('input', () => { otherText[inputId] = inp.value; });
      l.appendChild(inp);
    }
  });
}

const demographics_gender = (function () {
  let removeSpace = null;
  return {
    type: jsPsychSurveyMultiChoice,
    button_label: 'Continue',
    preamble: '<div class="survey-preamble"></div>',
    questions: [
      {
        prompt: 'What is your gender?<br><span class="question-sub">Please select one option. If you choose "Prefer to self-describe", please type in the text box next to that option.</span>',
        name: 'gender',
        options: ['Woman', 'Man', 'Non-binary', 'Prefer not to say', 'Prefer to self-describe'],
        required: true
      }
    ],
    data: { event: 'demographics_gender' },
    on_load: function () {
      attachOtherTextbox('Prefer to self-describe', 'gender_self_describe');
      showSurveyContinue();
      removeSpace = addSpacebarToButton();
    },
    on_finish: function (data) {
      if (removeSpace) { removeSpace(); removeSpace = null; }
      data.gender_self_describe = otherText['gender_self_describe'] || '';
    }
  };
})();

const demographics_race = (function () {
  let removeSpace = null;
  return {
    type: jsPsychSurveyMultiChoice,
    button_label: 'Continue',
    preamble: '<div class="survey-preamble"></div>',
    questions: [
      {
        prompt: 'How would you describe your race or ethnicity?<br><span class="question-sub">Please select one option. If you choose "Other", please type in the text box next to that option.</span>',
        name: 'race_ethnicity',
        options: [
          'White / Caucasian', 'Black or African American', 'Hispanic or Latino/a/x',
          'Asian / Asian American', 'Native American / Alaska Native',
          'Native Hawaiian or Pacific Islander', 'Middle Eastern or North African',
          'Prefer not to say', 'Other'
        ],
        required: true
      }
    ],
    data: { event: 'demographics_race' },
    on_load: function () {
      attachOtherTextbox('Other', 'race_other_text');
      showSurveyContinue();
      removeSpace = addSpacebarToButton();
    },
    on_finish: function (data) {
      if (removeSpace) { removeSpace(); removeSpace = null; }
      data.race_other_text = otherText['race_other_text'] || '';
    }
  };
})();

// ============ DEBRIEFING ============
// The HRPP satisfaction-survey QR is embedded as a base64 data URI rather
// than a file, so it needs no upload and cannot break preload.
const debriefing_screen = instruction_screen(`
  <div class="debriefing">
    <h1>Debriefing Form</h1>
    <h2>Thank you for participating in this study!</h2>
    <p>The study you just completed investigates how people's emotions relate to how they learn about other people. Specifically, we were interested in whether allowing yourself to feel your emotional reactions to whether someone helped you, compared with approaching these outcomes in an objective, detached way, changes how much people update their expectations about others. Participants were randomly assigned to receive one of these two sets of instructions.</p>
    <p>Please note that this study used deception. The person you interacted with was not in fact a real participant from an earlier study. Instead, all of their choices were fully computer generated.</p>
    <p>Please contact <strong>Dr. Thalia Vrantsidis</strong> if you have any questions about this research or your participation.<br>
    <strong>Email:</strong> <a href="mailto:tv285@msstate.edu">tv285@msstate.edu</a></p>
    <p>You should automatically receive credit upon exiting the task. If there are any issues with that, please contact Dr. Vrantsidis.</p>
    <p class="irb-line"><strong>IRB Approval Number:</strong> 2026-266</p>

    <div class="hrpp-survey">
      <img class="hrpp-qr"
           src="data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAZAAAAGQAQMAAAC6caSPAAAABlBMVEX///8AAABVwtN+AAADA0lEQVR42u2bQW7zOAyFP1YF3J17g/QmylXmJHZu8h9FuUl6A3dnA4rfLCQ76exmFvHY4NsUUEEEIEPyvScFHA6Hw+Fw7BemgqGVMlqPZxPEci5J6gHe/v0HeMh/C5GZmZ1rOYDudtKI3Q1d7Ax3MzPrPWP/45D3+ldw7eDeZJku6rlN7YzJLKbzZ0vIpcaesb2EhOkdTD3fX80oe0O6nOPgGdtRVxb8GBjior++rRkFRhQ/nrGtQsreazNBgs6iNMrMxNXOlM3nGXt1SGGKCQiTYf1F16/pA5uBmIDw4ImesYNNSy0NRzOV8Xn5c/1obF7+82OesdeGLE1ZZBoQhCTdTmOj+UFUcnD5dtDqA3QJaHOo4v0kjeu3QkNQNp/Jrw6xGdmZqCFMjZDUf39NH6jIhNKXd+cwL+8XE50S7RAkob7TrZRrnZaSROfT8qDVr7syZJap2Kgsy5holTGv/hYcpmwxZUDqi9X5rDhcWeyFkKgnSpJyoSe60cyYkJRol3PP2BZEsR1CBtH1nKTRJAFEKRO8xbapi1LNf5Vv0lwZSZR8JR148c11KA6s8u3WjOudrAZffFttMSnFgYepeRobzSYRlUq9PGPHncnERDuEHBaR2EiaETHFATdVNpQJUUPQQ74tFmilluZW55GVBXVXriKxEKVqdfqu3MZU6VLU8MRnbzSzqSo+QsbkGXtxiBV7+fpZzC66/vJ1Gqcwy2Rnlpcq3i+7kAlFJFZCUkTiuGjE1Ep+x7cNIVntyV/ybYai3sqq8hY7rEwoVmf+p0is4t0ztiFRLNL9l3wDiEMhJN6VG8g31quBVb6ZHlanqh3tGTvotATaDIt8W94prXeynrFtOExxmp8u7OppikObvS6HVhZArXK9FhybJ6uTkN1S26IutfuUn1911gW57Eqvy1YhP+/cTWZm8foxmb2BEtdP7vYu/1HenlpseSCtntOIzSYplZv34HR0X1tMv191Wq1fedfnim9HdLStLwGXCj9f8jkh2U6+ORwOh8Ph2A3+BjhjloxOGHDbAAAAAElFTkSuQmCC"
           alt="QR code linking to the Research Participant Satisfaction Survey">
      <div class="hrpp-text">
        <p class="hrpp-title">Research Participant Satisfaction Survey</p>
        <p>To make sure that your rights as a research participant have been protected, after your participation in the research study, the MSU HRPP would like for you to complete this survey. Your answers will help us make sure that research participants are protected.</p>
        <p class="hrpp-link"><a href="https://msstate.co1.qualtrics.com/jfe/form/SV_03pqnx7fTJ4he8m" target="_blank" rel="noopener">https://msstate.co1.qualtrics.com/jfe/form/SV_03pqnx7fTJ4he8m</a></p>
      </div>
    </div>

    <p class="debriefing-exit"><strong>Press SPACEBAR to exit the task and receive your credit.</strong></p>
  </div>
`, 'debriefing', true);

// ============ BUILD TIMELINE ============

const timeline = [];

timeline.push(preload);
timeline.push(fullscreen_trial);

// Section 1: introduction
timeline.push(welcome_screen);
timeline.push(introduction_screen);
timeline.push(overview_screen);
timeline.push(how_each_trial_works);

// Section 2: practice on the basic mechanic (expectation and outcome only)
timeline.push(practice_help_intro);
timeline.push(...build_round(practice_partner, { is_practice: true, is_probe: false, forced_outcome: 1, trial_number: 1, trial_in_partner: 1, section_number: 0 }));
timeline.push(practice_nohelp_intro);
timeline.push(...build_round(practice_partner, { is_practice: true, is_probe: false, forced_outcome: 0, trial_number: 2, trial_in_partner: 2, section_number: 0 }));

// Section 3: emotion rating instructions and memory question intro
timeline.push(emotion_intro_p1);
timeline.push(emotion_slider_example);
timeline.push(emotion_intro_p2);
timeline.push(emotion_intro_p3);
timeline.push(emotion_intro_p4);
timeline.push(emotion_intro_p5);
timeline.push(emotion_intro_p6);
timeline.push(prepost_explanation);
timeline.push(memory_intro);

// Section 4: Feel / Not Feel instruction, then strategy practice
timeline.push(condition_instruction_screen);
timeline.push(strategy_practice_intro);
timeline.push(...build_round(practice_partner, { is_practice: true, is_probe: true, forced_outcome: 1, trial_number: 3, trial_in_partner: 3, section_number: 0 }));
timeline.push(...build_round(practice_partner, { is_practice: true, is_probe: true, forced_outcome: 0, trial_number: 4, trial_in_partner: 4, section_number: 0 }));
timeline.push(memory_check(practice_partner, 0, 4, {
  partner_slot: practice_partner.slot,
  partner_name: practice_partner.name,
  partner_help_rate: practice_partner.help_prob,
  section_number: 0
}, true));

// Section 5: comprehension check and final instructions
timeline.push(comprehension_check_p1);
timeline.push(comprehension_check_p2);
timeline.push(important_notes);

// Main task: one partner, 8 sections of 10
let memoryCount = 0;
let attentionCount = 0;

timeline.push(partner_intro(partner));

for (let s = 0; s < N_SECTIONS; s++) {
  const section_number = s + 1;

  for (let i = 0; i < TRIALS_PER_SECTION; i++) {
    const trial_in_section = i + 1;
    const trial_number = s * TRIALS_PER_SECTION + trial_in_section;
    const forced = USE_FIXED_SCHEDULE ? outcome_schedule[s][i] : null;
    timeline.push(...build_round(partner, {
      trial_number: trial_number,
      trial_in_partner: trial_number,
      section_number: section_number,
      is_probe: trial_number % PROBE_EVERY === 0,
      forced_outcome: forced
    }));

    const tags = { partner_slot: partner.slot, partner_name: partner.name, partner_help_rate: partner.help_prob,
                   trial_number: trial_number, trial_in_partner: trial_number,
                   trial_in_section: trial_in_section, section_number: section_number };

    if ((MEMORY_CHECKS[section_number] || []).indexOf(trial_in_section) !== -1) {
      memoryCount++;
      timeline.push(memory_check(partner, memoryCount, trial_number, tags, false));
    }
    if (ATTENTION_CHECKS[section_number] === trial_in_section) {
      attentionCount++;
      timeline.push(attention_check(attentionCount, trial_number, tags));
    }
  }

  if (section_number < N_SECTIONS) timeline.push(section_break_screen(section_number));
}

// End of task
timeline.push(end_intro);
timeline.push(...end_measures);
timeline.push(open_ended);
timeline.push(demographics_age);
timeline.push(demographics_gender);
timeline.push(demographics_race);
timeline.push(debriefing_screen);

// jsPsych applies global data after each trial's data. Set these defaults
// on the trials so the practice partner's fields keep their own values.
for (const trial of timeline) {
  trial.data = {
    partner_name: partner.name,
    partner_help_rate: partner.help_prob,
    ...trial.data
  };
  if (TIMED_SCREENS.has(trial.data.event)) {
    const load = trial.on_load;
    trial.on_load = function () {
      startBrowserTiming(trial.data);
      if (load) load.call(this);
    };
  }
}

measureRefreshIntervals().then(intervals => {
  if (intervals) {
    const sorted = [...intervals].sort((a, b) => a - b);
    refreshPeriod = (sorted[29] + sorted[30]) / 2;
    preload.data.refresh_samples_ms = JSON.stringify(intervals);
  }
  jsPsych.data.addProperties({
    refresh_hz_est: refreshPeriod === null ? null : 1000 / refreshPeriod,
    user_agent: navigator.userAgent
  });
  return jsPsych.run(timeline);
});
