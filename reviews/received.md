# Review of specification for Dulhan Abeysiriwardana

## 1. Positions within the section are shuffled at random.

**Reference:** D7, Methods: help trials are shuffled within each section

**Two possible builds:** 1. Draw a uniform random permitation of the 7 (or 3) help trials per section. Runs of 4 or more consecture help or no-help trials can occur. 2. Shuffle then reject and reshuffle any schedule with a run linger than 3. It would still have exactly 7 or 3 help trials per section and is still random.

**Suggested wording:** Rule out possible build 2: "Within each section, every arrangement fo the required number of help trials is equally likely. The schedule is not filtered, rejected, or constrained on run length or any other pattern." or name the cap.

## 2. Wording coverage gap for the cover-story pages
Q4 says the approved wording document covers the intro, overview, emotion-rating, memory-intro, and debrief and all other participant-facing text that affects the procedure is given in Q5-Q21. However, Q2 also lists how every trial works. None of which is in Q4's list or in Q5-Q21 besides a reminder in Q6.

**Reference:** Q4

**Two possible builds:** 1. The partner-intro and how-each-trial-works pages agree that the partner is a real earlier participant whose choices are real. The goal is to learn and form impressions about the partner. 2. You could give mechanically identical pages that omit the "real participant" claim, or never say the goal is to form an impression. All list properties would still pass. 

**Suggested wording:** Rule out 2: Extend Q4 with "the text of every page in the Q2 sequence, including how each trial works, the practice intros, the partner intro, and the final instructions, matches the approved document." Or you could state in Q2 that the partner intro and the trial mechanics pages must say the partner is a real earlier participant and that the goal is to lesrn about them.

## 3. What counts as an entry in the typing task

**Reference:** Q14, Methods: typing the number 1 and pressing SPACEBAR, 20 times

**Two possible builds:** 1. clears the box after each counted entry, The participant must type 1 aagain before the next SPACEBAR counts so each entry is a 1 plus a SPACEBAR. 2. leave the 1 in the box. Each SPACEBAR press at least 250 ms after the last counts while the 1 remains, so the task is 20 spacebar presses. 

**Suggested wording:** Rule out 2: "After each counted entry, the box is emptied. A spacebar press counts only if the box contrains exactly 1 that was typed after the previous counted entry. Key-repeat events are ignored.

## 4. When the draw happens and whether a reload redraws

**Reference:** D3 and D16,  Methods: “Each participant is assigned to one instruction condition and one help condition by two independent random draws.”

**Two possible builds:** 1. draws on every page load. A participant who refreshes after reading the Feel instruction is redrawn and may start again as Not Feel. This produces a second file under the same sona_id, and nothing lins the two. 2. store the draw and reuse it on a reload. A returning participant gets the same conditions and the same partner. 

**Suggested wording:** Ruling out the 1st possible build: "Assignment is drawn once per participant. A returning sona_id receives its original conditions and partner. If this cannot be enforced, files sharing a sona_id are all flagged and the earliest complete file is the analysis file."

## 5. Spacebar eligibility on the outcome screen

**Reference:** Q13, I4,  Methods: “Participants can continue with SPACEBAR from 300 ms after the outcome appears.” Also I4, “Outcome rt: screen load to the SPACEBAR keydown.”

**Two possible builds:** 1. ignores any keydown within 300 ms of load, including auto-repeat events from a SPACEBAR still held from the previous slider screen. A held key will skip the outcome at 300 ms. 2. requires event.repeat = false and a keydown that began after the screen appeared. A held key does nothing, and the participant must press fresh.

**Suggested wording:** Rule out build 1: “A SPACEBAR press ends the outcome screen only if it is a new keydown (event.repeat = false) that occurs at least 300 ms after the screen’s measured onset (onset_ms). Presses that began before the screen appeared are ignored until released.”

## Other corrections

- 
