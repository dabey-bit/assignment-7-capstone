# Assignment 7 — Peer Review of Sepideh's Specification

**Reviewer:** Dulhan  
**Specification:** *Confidence in correct rejections in compound decisions*  
**Date:** November 20, 2026

Hey Sepideh! I went through the spec, and I think you've already nailed down a lot of the important details, especially the trial-list rules. These are the spots where I think two different builds could still follow what's written but behave differently in ways that matter for the study.

### 1. D5 / D15 — What exactly counts as random trial order?
**Two possible builds:** One shuffles all 40 trials in each block freely. Another reshuffles until there are no long runs of target-present trials or repeated absent conditions. Both could be described as “random inside a block,” but the sequence could affect responses and confidence.  
**I'd clarify:** Say whether this is an unrestricted shuffle or a constrained one. If constrained, give the exact run-length rule and add a checker for it.

### 2. D12 — Is position balance only across the whole session?
**Two possible builds:** Both have the required position counts across 160 trials, but one distributes positions fairly evenly within each block, while the other puts most of one position early and another position late. That could introduce a block or practice effect.  
**I'd clarify:** State whether balance is required *within blocks*, too. For example, present trials could use each position five times per block; each absent condition could use positions with counts differing by at most one per block.

### 3. D14 — How are masks assigned to conditions?
**Two possible builds:** Each mask appears 20 times in both builds, but one assigns masks independently of condition while the other uses some masks mainly for present trials and others mainly for absent trials. That makes the mask a possible cue.  
**I'd clarify:** Require each mask to appear 10 times on present and 10 times on absent trials (and, if intended, five times per block).

### 4. Q2 — What does the break screen actually show?
**Two possible builds:** One simply says “Take a break; press SPACE to continue.” Another also shows the participant's accuracy so far. Both end on SPACE, but the accuracy feedback could change confidence on later trials.  
**I'd clarify:** Specify the exact break-screen text and whether any performance feedback is shown.

### 5. Q7 — How far apart are the four faces?
**Two possible builds:** Both show 300 × 300-pixel images in a centered 2 × 2 grid, but one packs them closely together and another leaves large gaps. That changes how easy the faces are to compare.  
**I'd clarify:** Give the face-center coordinates or the exact horizontal and vertical gaps in pixels, so the layout can be checked directly.

### 6. O1 / O2 / O13 — How are the extra rows and repeated participant field represented?
**Two possible builds:** One adds a `row_type` column to label instruction, break, trial, and end rows, and gives the startup participant value a unique column name. Another leaves nontrial rows identifiable only by missing values and repeats the `participant` header. Both could fit the current description, but a checker may parse them differently.  
**I'd clarify:** Define an explicit `row_type` column and give the startup-dialog field a unique name (for example, `participant_entered`). Say which columns must be blank on nontrial rows.

**One extra technical thing:** I1 says the frame log covers the target-onset flip through the array-onset flip, while I3 expects the logged intervals to sum to roughly that duration *minus one frame per trial*. I'd double-check exactly which boundary flips get logged and make I1 and I3 agree. Otherwise, a correct timing log might fail its own checker.

Overall, these seem like straightforward additions rather than changes to the main design. The biggest ones I'd fix first are the mask-to-condition assignment, the output-row definitions, and the frame-log boundary.
