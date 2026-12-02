# Assignment 7 fault files

The files in this folder are deliberately edited test fixtures. The original [DEMO CSV](../data/superseded/demo_baseline_02.csv) is in `data/superseded/`.

[base_synthetic.csv](base_synthetic.csv) keeps the DEMO trial sequence. It corrects the known practice name and rate and keeps the checker columns, including the Space responses and fullscreen RT from the original export. It adds an artificial 60 Hz clock, fixation frame intervals, and window dimensions, and uses a placeholder browser string. Use the real DEMO CSV for observations about the original build.

## Verify the corpus

Run `python -B -X utf8 generate_faults.py` from the repository root. It regenerates every CSV, runs the checker on each one, and exits nonzero if an intended failure is missed. Use `python -B -X utf8 check_a7.py faults/missing-fixation.csv` to inspect one fixture. Data row numbers count from 1 after the header.

The replay covered 79 fault files for 106 checks that can return PASS. It found a targeted failure for 106 checks. Files with any undetected target: 0.

Every fault uses `base_synthetic.csv` as its base. The [JSON report](detection.json) lists all actual failures, including side effects beyond the intended IDs.

| Fault file | Deliberate change | Expected FAIL | Missed |
| --- | --- | --- | --- |
| [mixed-condition.csv](mixed-condition.csv) | Set `condition` on data row 1 (`preload`) from `'feel'` to `'notfeel'`. | D1, O2 | None |
| [mixed-help-condition.csv](mixed-help-condition.csv) | Set `help_condition` on data row 1 (`preload`) from `'high'` to `'low'`. | D2, O3 | None |
| [invalid-assignment-source.csv](invalid-assignment-source.csv) | Set `assignment_source` on data row 1 (`preload`) from `'url_override'` to `'unrecognized'`. | D3, O4 | None |
| [unknown-partner-image.csv](unknown-partner-image.csv) | Set `partner_image` on data row 40 (`expectation`) from `'Benefactor C.png'` to `'unrecognized.png'`. | D4, O5 | None |
| [trial-number-outside-range.csv](trial-number-outside-range.csv) | Set `trial_number` on data row 40 (`expectation`) from `'1'` to `'81'`. | D5, O14 | None |
| [incorrect-help-count.csv](incorrect-help-count.csv) | Set `outcome` on data row 41 (`outcome`) from `'1'` to `'0'`. | D6, D7, Q14 | None |
| [memory-on-prohibited-position.csv](memory-on-prohibited-position.csv) | Set `after_trial_in_partner` on data row 50 (`memory_check`) from `'3'` to `'4'`. | D9, D12, O39, O40 | None |
| [wrong-memory-target.csv](wrong-memory-target.csv) | Set `target_trial_in_partner` on data row 50 (`memory_check`) from `'2'` to `'1'`. | D10, O41 | None |
| [attention-on-wrong-trial.csv](attention-on-wrong-trial.csv) | Set `after_trial` on data row 86 (`attention_check`) from `'12'` to `'13'`. | D11, O48 | None |
| [probe-in-wrong-trial.csv](probe-in-wrong-trial.csv) | Set `is_probe` on data row 39 (`fixation`) from `'false'` to `'true'`. | D13, O18 | None |
| [practice-partner-label.csv](practice-partner-label.csv) | Set `partner_name` on data row 8 (`expectation`) from `'Z.I.'` to `'D.J.'`. | D14, O6 | None |
| [practice-partner-rate.csv](practice-partner-rate.csv) | Set `partner_help_rate` on data row 8 (`expectation`) from `'0.50'` to `'0.70'`. | O7 | None |
| [incorrect-previous-expectation.csv](incorrect-previous-expectation.csv) | Set `prev_expectation` on data row 43 (`expectation`) from `'56'` to `'999'`. | D15, O28 | None |
| [inconsistent-sona-id.csv](inconsistent-sona-id.csv) | Set `sona_id` on data row 1 (`preload`) from `'null'` to `'DEMO-SYNTHETIC-ID'`. | D16, O1 | None |
| [fullscreen-failed.csv](fullscreen-failed.csv) | Set `success` on data row 2 (`fullscreen`) from `'true'` to `'false'`. | Q1 | None |
| [opening-event-order.csv](opening-event-order.csv) | Swapped data row 3 (`welcome`) and data row 4 (`instruction`) without changing their logged indices. | Q2, O12 | None |
| [invalid-break-section.csv](invalid-break-section.csv) | Set `section_number` on data row 78 (`section_break`) from `'1'` to `'8'`. | Q6, Q17, O17 | None |
| [missing-fixation.csv](missing-fixation.csv) | Removed data row 39 (`fixation`). | Q8 | None |
| [slow-fixation.csv](slow-fixation.csv) | Set `offset_ms` on data row 40 (`expectation`) from `'77250'` to `'77285.0'`. | Q9 | None |
| [wrong-slider-start.csv](wrong-slider-start.csv) | Set `slider_start` on data row 8 (`expectation`) from `'50'` to `'49'`. | Q10, O63 | None |
| [wrong-post-outcome-banner.csv](wrong-post-outcome-banner.csv) | Set `received_help` on data row 28 (`emotion_rating`) from `'true'` to `'false'`. | Q11, O33 | None |
| [outcome-response-too-early.csv](outcome-response-too-early.csv) | Set `rt` on data row 9 (`outcome`) from `'596'` to `'299'`. | Q13, O21 | None |
| [below-maximum-attention-response.csv](below-maximum-attention-response.csv) | Set `response` on data row 86 (`attention_check`) from `'100'` to `'99'`. | Q16, O20, O49 | None |
| [unexpected-break-key.csv](unexpected-break-key.csv) | Set `response` on data row 78 (`section_break`) from `' '` to `'Enter'`. | O20 | None |
| [missing-fullscreen-rt.csv](missing-fullscreen-rt.csv) | Set `rt` on data row 2 (`fullscreen`) from `'6662'` to `''`. | O21 | None |
| [unknown-end-measure.csv](unknown-end-measure.csv) | Set `item` on data row 363 (`end_measure`) from `'strategy_feel'` to `'unrecognized'`. | Q18, O57 | None |
| [blank-open-ended-answer.csv](blank-open-ended-answer.csv) | Set `emotion_basis` on data row 371 (`open_ended`) from `'Scripted baseline test response.'` to `'   '`. | Q19, O58 | None |
| [blank-age.csv](blank-age.csv) | Set `age` on data row 372 (`demographics_age`) from `'30'` to `''`. | Q20, O59 | None |
| [missing-rating-response.csv](missing-rating-response.csv) | Set `response` on data row 8 (`expectation`) from `'55'` to `''`. | Q22 | None |
| [invalid-preload-success.csv](invalid-preload-success.csv) | Set `success` on data row 1 (`preload`) from `'true'` to `'unknown'`. | Q23, O62 | None |
| [incorrect-practice-help-level.csv](incorrect-practice-help-level.csv) | Set `partner_help_level` on data row 8 (`expectation`) from `'practice'` to `'high'`. | O8 | None |
| [incorrect-partner-slot.csv](incorrect-partner-slot.csv) | Set `partner_slot` on data row 8 (`expectation`) from `'0'` to `'1'`. | O9 | None |
| [unknown-event.csv](unknown-event.csv) | Set `event` on data row 3 (`welcome`) from `'welcome'` to `'unrecognized'`. | O10 | None |
| [missing-plugin-column.csv](missing-plugin-column.csv) | Removed the `trial_type` column and its values from the whole file. | O11 | None |
| [negative-elapsed-time.csv](negative-elapsed-time.csv) | Set `time_elapsed` on data row 1 (`preload`) from `'139'` to `'-1'`. | O13 | None |
| [incorrect-trial-in-partner.csv](incorrect-trial-in-partner.csv) | Set `trial_in_partner` on data row 39 (`fixation`) from `'1'` to `'2'`. | O15 | None |
| [incorrect-trial-in-section.csv](incorrect-trial-in-section.csv) | Set `trial_in_section` on data row 50 (`memory_check`) from `'3'` to `'9'`. | O16 | None |
| [invalid-practice-flag.csv](invalid-practice-flag.csv) | Set `is_practice` on data row 8 (`expectation`) from `'true'` to `'unknown'`. | O19 | None |
| [first-move-after-response.csv](first-move-after-response.csv) | Set `first_move_rt` on data row 8 (`expectation`) from `'44'` to `'10000'`. | O22 | None |
| [outcome-outside-binary-range.csv](outcome-outside-binary-range.csv) | Set `outcome` on data row 9 (`outcome`) from `'1'` to `'2'`. | O23 | None |
| [incorrect-copied-expectation.csv](incorrect-copied-expectation.csv) | Set `expectation` on data row 9 (`outcome`) from `'55'` to `'999'`. | O24 | None |
| [incorrect-copied-expectation-rt.csv](incorrect-copied-expectation-rt.csv) | Set `expectation_rt` on data row 9 (`outcome`) from `'171'` to `'-1'`. | O25 | None |
| [incorrect-copied-first-move-rt.csv](incorrect-copied-first-move-rt.csv) | Set `expectation_first_move_rt` on data row 9 (`outcome`) from `'44'` to `'-1'`. | O26 | None |
| [incorrect-prediction-error.csv](incorrect-prediction-error.csv) | Set `rpe` on data row 9 (`outcome`) from `'45'` to `'101'`. | O27 | None |
| [incorrect-previous-outcome.csv](incorrect-previous-outcome.csv) | Set `prev_outcome` on data row 43 (`expectation`) from `'1'` to `'2'`. | O29 | None |
| [incorrect-previous-rpe.csv](incorrect-previous-rpe.csv) | Set `prev_rpe` on data row 43 (`expectation`) from `'44'` to `'101'`. | O30 | None |
| [incorrect-expectation-update.csv](incorrect-expectation-update.csv) | Set `update_from_prev` on data row 43 (`expectation`) from `'1'` to `'101'`. | O31 | None |
| [invalid-rating-phase.csv](invalid-rating-phase.csv) | Set `rating_timing` on data row 26 (`emotion_rating`) from `'pre'` to `'unknown'`. | O32 | None |
| [incorrect-copied-pre-emotion.csv](incorrect-copied-pre-emotion.csv) | Set `pre_emotion` on data row 28 (`emotion_rating`) from `'18'` to `'101'`. | O34 | None |
| [incorrect-copied-post-emotion.csv](incorrect-copied-post-emotion.csv) | Set `post_emotion` on data row 28 (`emotion_rating`) from `'18'` to `'101'`. | O35 | None |
| [incorrect-emotion-change.csv](incorrect-emotion-change.csv) | Set `emotion_change` on data row 28 (`emotion_rating`) from `'0'` to `'201'`. | O36 | None |
| [incomplete-typing.csv](incomplete-typing.csv) | Set `typing_completed` on data row 13 (`typing_task`) from `'true'` to `'false'`. | O37 | None |
| [incorrect-typing-count.csv](incorrect-typing-count.csv) | Set `typing_count` on data row 13 (`typing_task`) from `'20'` to `'19'`. | O38, Q14 | None |
| [invalid-memory-response.csv](invalid-memory-response.csv) | Set `memory_response` on data row 50 (`memory_check`) from `'yes'` to `'unknown'`. | O42 | None |
| [negative-memory-rt.csv](negative-memory-rt.csv) | Set `memory_rt` on data row 50 (`memory_check`) from `'215'` to `'-1'`. | O43 | None |
| [wrong-memory-correct-answer.csv](wrong-memory-correct-answer.csv) | Set `memory_correct_answer` on data row 50 (`memory_check`) from `'no'` to `'yes'`. | O44 | None |
| [incorrect-memory-score.csv](incorrect-memory-score.csv) | Set `memory_correct` on data row 50 (`memory_check`) from `'false'` to `'true'`. | O45 | None |
| [incorrect-memory-one-back-score.csv](incorrect-memory-one-back-score.csv) | Set `matches_one_back` on data row 50 (`memory_check`) from `'false'` to `'true'`. | O46 | None |
| [invalid-attention-check-number.csv](invalid-attention-check-number.csv) | Set `check_number` on data row 86 (`attention_check`) from `'1'` to `'99'`. | O47 | None |
| [invalid-attention-attempt-count.csv](invalid-attention-attempt-count.csv) | Set `attention_failed_attempts` on data row 86 (`attention_check`) from `'0'` to `'-1'`. | O50 | None |
| [invalid-comprehension-page.csv](invalid-comprehension-page.csv) | Set `page` on data row 35 (`comprehension_check`) from `'1'` to `'3'`. | O51 | None |
| [incorrect-comprehension-score-first-page.csv](incorrect-comprehension-score-first-page.csv) | Set `comprehension_score_p1` on data row 35 (`comprehension_check`) from `'2'` to `'-1'`. | O52 | None |
| [incorrect-comprehension-score-second-page.csv](incorrect-comprehension-score-second-page.csv) | Set `comprehension_score_p2` on data row 36 (`comprehension_check`) from `'1'` to `'-1'`. | O53 | None |
| [incorrect-comprehension-answer-key.csv](incorrect-comprehension-answer-key.csv) | Set `strategy_comp_correct_answer` on data row 36 (`comprehension_check`) from `<value with 118 characters>` to `'unrecognized'`. | O54 | None |
| [incorrect-ignore-option-flag.csv](incorrect-ignore-option-flag.csv) | Set `chose_ignore_option` on data row 36 (`comprehension_check`) from `'false'` to `'true'`. | O55 | None |
| [incorrect-total-comprehension-score.csv](incorrect-total-comprehension-score.csv) | Set `comprehension_score` on data row 36 (`comprehension_check`) from `'3'` to `'4'`. | O56 | None |
| [unexpected-self-describe-text.csv](unexpected-self-describe-text.csv) | Set `gender_self_describe` on data row 373 (`demographics_gender`) from `''` to `'Synthetic test text'`. | O60 | None |
| [unexpected-other-race-text.csv](unexpected-other-race-text.csv) | Set `race_other_text` on data row 374 (`demographics_race`) from `''` to `'Synthetic test text'`. | O61 | None |
| [negative-onset.csv](negative-onset.csv) | Set `onset_ms` on data row 39 (`fixation`) from `'76000'` to `'-1'`. | O64, I1 | None |
| [negative-response-timestamp.csv](negative-response-timestamp.csv) | Set `response_ms` on data row 8 (`expectation`) from `'14171.0'` to `'-1'`. | O65, I2 | None |
| [negative-offset.csv](negative-offset.csv) | Set `offset_ms` on data row 40 (`expectation`) from `'77250'` to `'-1'`. | O66 | None |
| [negative-refresh-rate.csv](negative-refresh-rate.csv) | Set `refresh_hz_est` on data row 1 (`preload`) from `'60'` to `'-60'`. | O67 | None |
| [incorrect-late-frame-count.csv](incorrect-late-frame-count.csv) | Set `late_frames` on data row 40 (`expectation`) from `'0'` to `'-1'`. | O68, I3 | None |
| [missing-user-agent.csv](missing-user-agent.csv) | Set `user_agent` on data row 1 (`preload`) from `'Synthetic A7 test browser'` to `''`. | O69, I5 | None |
| [zero-window-width.csv](zero-window-width.csv) | Set `window_width` on data row 39 (`fixation`) from `'1280'` to `'0'`. | O70 | None |
| [negative-window-height.csv](negative-window-height.csv) | Set `window_height` on data row 39 (`fixation`) from `'800'` to `'-1'`. | O71 | None |
| [truncated-frame-intervals.csv](truncated-frame-intervals.csv) | Set `frame_intervals_ms` on data row 40 (`expectation`) from `<value with 451 characters>` to `'[16.67]'`. | I3 | None |
| [truncated-refresh-sample.csv](truncated-refresh-sample.csv) | Set `refresh_samples_ms` on data row 1 (`preload`) from `<value with 1141 characters>` to `'[16.67]'`. | I3 | None |
| [combined-trial-and-rating-faults.csv](combined-trial-and-rating-faults.csv) | Set `response` on data row 8 (`expectation`) from `'55'` to `'101'`. Duplicated data row 355 (`expectation`) immediately after the original. | D5, O12, Q10 | None |
