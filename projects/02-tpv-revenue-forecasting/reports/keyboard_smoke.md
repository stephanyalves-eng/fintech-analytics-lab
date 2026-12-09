# Keyboard smoke test — p2 (automated, partial)

> Automated Tab/arrow-key probe in headless Edge/Chrome against the running app (synthetic data). It is **not** an accessibility sign-off: a human keyboard pass and a screen-reader pass remain [TO VERIFY].

- Visible interactive candidates on the first tab: 31 (20 expected via Tab, 11 in arrow-key groups: tabs and radios).
- Tab presses: 102; distinct focus stops: 37; candidates never focused by Tab: 3 — button[] Open tabindex=-1; button[] Open tabindex=-1; button[] Open tabindex=-1.
- Keyboard trap (same element keeps focus for 25+ consecutive Tab presses): none. Longest run: 9 extra presses on `canvas` (Streamlit data grids are canvases that use Tab to move across cells and then release focus; runs ≈ column count are expected).
- ArrowRight moves focus between tabs: True.
- Stops with zero size: 0.
- Stops with NO style change versus the pre-interaction state on the element or 5 ancestors (heuristic for a missing focus indicator; false negatives possible): 5 — main[] <style> @import url('https://fonts.googl; canvas[] ; canvas[] ; canvas[] ; canvas[] .

First stops: a[] Skip to main content; input[] 1; input[combobox] Metric; input[combobox] Forecast target; button[] Help for Model (forecast & comparison ta; input[combobox] Model (forecast & comparison tabs); main[] <style> @import url('https://fonts.googl; div[tab] Closing; a[] Link to heading; button[] Show/hide columns; button[] Download as CSV; button[] Search.
