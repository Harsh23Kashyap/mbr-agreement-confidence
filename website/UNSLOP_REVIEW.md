# Unslop review

Signs list: Unslop by Damir Sokolovsky, references/signs.md, CC BY 4.0, commit 620163e. Screens looked at as images: qa/screenshots/desktop-home.png, qa/screenshots/phone-text-250.png (full page, then its top 2,400 px cropped to private/tmp/phone250-top.png). 3 images opened in total.

## Direction
- Product: a one-page study of MBR-EXEC on MBPP for code-generation researchers, with a bench for single saved selections.
- Character: exact, tallied, quiet.
- World: an election-night count sheet, paper and pencil, ticks in fives.
- Moments: the tally rows of the saved draw, and the ROC chart.
- Signature: tally rows, ticks struck in olive where samples agree with the winner.

## Audit, first QA pass (desktop and phone 250%)
| Group | Sign found | Where | Fix |
|---|---|---|---|
| Copy | The primary claim printed three times on one page | first screen, extension card, chart caption | chart caption now shows the control claim |
| Components | Four equal cards in a 3 plus 1 row, last card orphaned | extension results | grid set to two columns, so the cards sit 2 by 2 |
| Type | Numbers in mixed formats: "2250" beside "2,250" | saved-draw note | count formatted with a thousands separator |
| Type | Automatic hyphenation splitting "ex-actly", "inter-val" | claim paragraphs | hyphenation off for paragraphs, list items and definitions |
| Spacing | Status line close to the kicker at 250% text | top of page | top padding of the app set in rem so it grows with the text |
| Copy | "a score that knows nothing", "calls it a safe pick" | chart text, saved note | replaced with plain statements |

Not found: gradients, glows, gradient text, emoji, pill badges, uppercase tracked labels, pulsing elements, hover scaling, hero blobs. One accent (olive) is used only for agreement ticks, the share curve, link underlines and the focus ring.

## Enlarged text
QA checks at 200% (tablet) and 250% (phone) pass with no overflow and no squeezed column after the fixes (first run flagged the evidence definition list and the saved-draw sheet; the list now stacks and sheet padding drops to 16 px on narrow screens). The cropped phone image reads cleanly: one column, no clipped words. The full-page phone image is too tall to judge at display scale; only its top was checked by eye.

## After
QA rerun after the fixes: see qa/qa-report.json.
