# Keyboard smoke test — p1 (automated, partial)

> Automated Tab/arrow-key probe in headless Edge/Chrome against the running app (synthetic data). It is **not** an accessibility sign-off: a human keyboard pass and a screen-reader pass remain [TO VERIFY].

- Visible interactive candidates on the first tab: 20 (14 expected via Tab, 6 in arrow-key groups: tabs and radios).
- Tab presses: 80; distinct focus stops: 15; candidates never focused by Tab: 8 — button[] Show/hide columns tabindex=null; button[] Download as CSV tabindex=null; button[] Search tabindex=null; button[] Fullscreen tabindex=null; button[] Show/hide columns tabindex=null; button[] Download as CSV tabindex=null; button[] Search tabindex=null; button[] Fullscreen tabindex=null.
- Keyboard trap (same element keeps focus for 25+ consecutive Tab presses): none. Longest run: 0 extra presses on `-` (Streamlit data grids are canvases that use Tab to move across cells and then release focus; runs ≈ column count are expected).
- ArrowRight moves focus between tabs: True.
- Stops with zero size: 0.
- Stops with NO style change versus the pre-interaction state on the element or 5 ancestors (heuristic for a missing focus indicator; false negatives possible): 1 — main[] <style>@import url('https://fonts.google.

First stops: a[] Skip to main content; div[] <div class="sa-side-name"><b>Stephany Al; main[] <style>@import url('https://fonts.google; div[tab] Executive Overview; button[] Help for Payment success (M02); button[] Help for Attempt auth rate (M01); button[] Help for Approved TPV (M07, BRL); button[] Help for Attempts per payment (M12); summary[] keyboard_arrow_right Data table; summary[] keyboard_arrow_right Data table; div[tab] Executive Overview; button[] Help for Payment success (M02).
