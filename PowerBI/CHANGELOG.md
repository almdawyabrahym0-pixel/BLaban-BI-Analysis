# Change log - report layer only

The semantic model (`BLaban.SemanticModel/`, DAX, relationships, RLS) was untouched in builds v1-v22. **v23 adds 32 display measures** (`Card <measure>`, display folder `99 KPI cards`); no existing measure, relationship or table was changed.

| Build | Change |
|---|---|
| v1-v8 | PBIP repair so the project opens (schemas, .platform, hierarchy ordinals, ambiguous relationship, name collisions), then the first light redesign of all seven pages |
| v9 | Superstore-style layout: dark sidebar with stacked filter panels, KPI strip, card grid |
| v10 | HOME page removed (six pages), KPI cards with emoji label above a centred value, centred chart titles, filters as option lists |
| v11 | Slicer mode forced to a vertical list so the panels fill with options; KPI label 10 px |
| v12 | Filter panels restyled (light panel, white option rows with a frame); KPI label 12 px in accent blue |
| v13 | Header bar with title, insight and "Data as of"; three filters per page; larger charts; donut percent labels; bars sorted descending; teal accent |
| v14 | Enterprise Premium palette (#071B33 / #0B2D50 / #12466B / #29B6E6 / #22B8A7 / #F0B84B), theme rewritten, sidebar page navigation added, deliverables packaged |
| v18 | Sidebar matched to the user's mockup: bordered panel per filter, chip grids sized from the option labels (no scrollbars), PAGES pill buttons with the active page outlined cyan. KPI cards: white label with a larger emoji on top, 30pt centred number. Donut labels off with a right legend; axis fonts and colours set; tables tightened so they fit without a scrollbar. Subcategory slicer replaced by a Product dropdown on Sales & Products. |
| v19 | KPI card reduced to one flat colour (card visual's own background, no border, no second shape): measure name top-left, emoji 16pt and the 30pt number on the same line beneath it. Matches the mockup's card treatment. |
| v20 | Filters switched from the classic slicer to the tile (button) slicer `advancedSlicerVisual`: every option is a rounded tile laid out in an explicit row/column grid (Quarter 1x4, Region 4x2, Channel 3x2), white 10pt text, selected tile dark with a cyan outline and bold cyan text. KPI number set to 24pt in a wider box so long values stop clipping. |
| v21 | Tile slicer text was clipping ("Ale...", "Del...") because two columns left each tile too narrow; every filter except Quarter is now a single full-width tile per row, 9pt left-aligned, 22px rows. Nav buttons given a lighter fill and outline so the inactive ones read as buttons. |
| v22 | Card matched to the mockup: rounded card with a thin outline and one fill colour, measure name centred on top, 17pt emoji and 26pt number on the line below. |
| v23 | KPI cards now read a display measure (`Card <measure>`) that returns the emoji plus the formatted value as one string, so the emoji and the number are centred together exactly like the mockup. Values scale to K/M automatically. Adds 32 measures to the semantic model; nothing existing was changed. |
| v24 | Card value font 20pt so `emoji + value` fits without clipping; non-percent card formats cut to one decimal. Filters returned to the classic slicer as full-width chip rows (every name complete, no scrollbar) because the tile slicer clips long labels and does not let the tile width be set. |
| v25 | The three filters moved out of the sidebar into a horizontal strip under the header (Quarter 140px, Region 490px, Channel 350px), classic slicer with horizontal orientation so every option is a chip in one row with its full name. Cards and the chart rows shifted down; the page nav is bottom-anchored in the sidebar. |
| v26 | Filters back in the sidebar (the horizontal strip did not work) with a larger centred panel label. KPI card reduced to one visual: the card's own rounded background and border with its native label on top and the value under it, so there is no second rectangle inside the card. |
| v27 | Card keeps one rounded rectangle, but its native label is hidden and the friendly name is a textbox inside the card (the card's own label was showing the measure name, e.g. "Card Net Sales"). |
| v28 | Filter panels given 22px per option so no option is cut and no scrollbar appears; page nav tightened to 22px steps to keep everything inside the sidebar. |
| v29 | Model parameter `CsvRoot` corrected to `D:\DA.HEMA\Data\MY-Work\BLaban_Project_v8\BLABAN_DAHEMA_ANALYTICS\data\processed` (it still pointed at `C:\BLABAN_DAHEMA_ANALYTICS\data\processed`, so the refresh failed once the model cache was replaced). Change it in Transform data > Edit parameters if the project lives somewhere else. |
