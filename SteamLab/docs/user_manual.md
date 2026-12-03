# User manual

Install and launch using the README. Select two distinct property symbols, enter numeric values, choose units and press Calculate. Inputs are marked in the results. Change output units using each result's menu; this changes only presentation. Reset clears the calculation. Load Example cycles through five phases. Errors clear the previous result. A pressure–temperature pair on saturation cannot determine quality: use pressure or temperature with quality instead.

The composition bar indicates vapor and liquid **mass**, not volume. Use the sidebar for T–s and P–v diagrams, history, theory and settings. Selecting a history entry reloads and recalculates it. CSV export and clipboard copy use the displayed units. History is kept in `~/.steamlab/history.json` and may be cleared in the app. Significant figures and appearance last for the current session.

Supported pairs: P–T, P–x, T–x, P–h, P–s, P–v, P–u, T–h, T–s, T–v and h–s. The underlying flash solver may reject a particular pair or state, including cases with no unique solution. Quality is meaningful only on the saturation boundary or in the two-phase region. Supercritical conditions are identified separately. Model validity, freezing and the library's limits constrain the valid domain.
