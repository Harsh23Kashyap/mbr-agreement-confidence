# UI-SPEC: execution agreement as a confidence signal

## Audience and job
A researcher in code generation (the paper's own field) who opens the page for two minutes. The page's job: show what MBR-EXEC does, how close our replay of the released samples came to the paper, and what we added, then let the reader pick one MBPP problem and see the two confidence scores for it.

## Object the design comes from
MBR-EXEC runs every sampled program on a test input and picks the program whose output most others share. The research object is a count: how many sampled programs agree with the winner, against how many actually pass. The page is drawn as a count board, the kind of sheet a teller keeps on election night: ticks in rows, struck through in groups.

## Type pairing
- Headings and labels: Avenir Next Condensed, weight 500 to 600, sentence case. Fallback: "Arial Narrow", sans-serif.
- Text: Iowan Old Style, weight 400, line height 1.6. Fallback: Georgia, serif.
- Task ids and figures: SF Mono, tabular figures. Fallback: Menlo, monospace.
All three are macOS system faces; no font is downloaded.

## Palette with contrast
Declared in palette.json and checked by `python3 -m prt contrast`. Light: paper #fbfaf6, raised sheet #f2f0e8, ink #26241f (text), pencil #5c584e (secondary text), rule #8a8476 (lines and tick marks), accent olive #487808 (the agreeing ticks, the share curve, focus ring). Dark: #1c1b17, #26241f, #ecebe4, #b4afa3, #8c8778, accent #a6cf6a. One accent, used on the thing that carries the finding: agreement. Log probability is drawn in pencil grey, dashed, so the two series differ by line style as well as colour.

## Spacing
4 px base. Steps 8, 16, 24, 32, 48. Sheet padding 24, gap between bench columns 24, heading margin 48 above and 8 below.

## Layout archetype
Count-board split. First screen: left column holds the question, the paper's result, our finding with its denominator and the control; right column holds one saved draw (MBPP task 260, draw 3) drawn as two tally rows, with a button that loads it into the bench. Then the paper half beside our half, each under a heading that names its own setting. Then the draw bench (one application view). Then one ROC chart. Then closed disclosures for methods, reproduction, extension, limits, evidence and sources.

## Signature visualisation
Tally rows. For one draw, the sampled programs are drawn as tick marks in groups of five, twice: in the first row the ticks that agree with the winner on the first test input are struck in olive, in the second row the ticks that pass all assertions are struck in ink. A wrong but confident winner shows as a short olive run over an empty second row. The rows are drawn from two saved fields per record (share and single-sample accuracy), so the drawing shows counts, never which program is which.

## Control states
Buttons and selects: 44 px tall, 1 px rule border, focus ring 3 px olive with 2 px offset, pressed state sets the sheet colour. Draw switch: radio buttons, the checked one filled with ink. Loading: status line with aria-busy. Error: one sentence and a Retry button. Disabled: none on this page.

## Motion
One user-started step-through on the bench: "Count the ticks" strikes the agreeing ticks one by one (about 120 ms a tick, at most 25 steps), with Pause. It stops when the tab is hidden. Under reduced motion the button is hidden and the full count is drawn at once.

## Copy tone
Plain, specific, with denominators. Numbers on the page come from claims.json or, for single cases, from the validated records. No exclamation marks, no hype words, sentence-case labels without trailing periods.

## References used
1. Shi et al. 2022, Figure 1 (the execution-based selection diagram): decided that the first screen explains agreement on one input before any chart.
2. Election-night tally sheets (ticks in fives, struck through): decided the signature and the grouping of ticks.
3. Fawcett 2006, "An introduction to ROC analysis": decided one ROC chart with both curves and the diagonal, instead of two bars for the AUROC values.
4. Unslop signs list (Damir Sokolovsky, CC BY 4.0): decided one accent, sentence-case labels, no glows or pills, neutral grid on the chart.
5. The /ui skill's spacing and type scale: decided the 4 px steps and the 1.25 type ratio.
