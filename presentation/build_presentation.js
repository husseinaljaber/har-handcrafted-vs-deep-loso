// Term-project presentation, styled after the course slides (Dr. Samet Kaya, BAT 2026 Fall)
const pptxgen = require("pptxgenjs");
const { applyTheme } = require(process.env.PPTX_SKILL + "/scripts/apply_theme.js");

const NAVY = "1F3864", BLUE = "2E5395", ORANGE = "C55A11", CARD = "F3F6FB", ICE = "DCE6F1",
  INK = "1A1A1A", GREY = "595959", LGREY = "A6A6A6", WHITE = "FFFFFF", GREEN = "3B7D4F";

const THEME = {
  name: "BAT Course",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: INK, lt1: WHITE, dk2: NAVY, lt2: CARD,
    accent1: NAVY, accent2: ORANGE, accent3: BLUE, accent4: ICE, accent5: GREY, accent6: GREEN,
    hlink: BLUE, folHlink: NAVY,
  },
};

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5
pres.theme = { headFontFace: "Cambria", bodyFontFace: "Calibri" };
pres.author = "Hüseyin ALCABİR";
pres.title = "HAR: Handcrafted Features vs. End-to-End Deep Learning under Subject-Independent Evaluation";
const C = pres.SchemeColor;

const TAG = "HAR · Term Project";
// ---------- layouts ----------
pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: WHITE },
  objects: [
    { text: { text: TAG, options: { x: 10.2, y: 0.22, w: 2.55, h: 0.3, fontSize: 10, color: GREY, align: "right", margin: 0 } } },
    { ellipse: { x: 12.83, y: 0.3, w: 0.14, h: 0.14, fill: { color: ORANGE }, line: { color: ORANGE } } },
    { text: { text: "Hüseyin ALCABİR · VEM25501 Scientific Research Techniques and Publication Ethics", options: { x: 0.6, y: 7.02, w: 9, h: 0.3, fontSize: 10, color: LGREY, margin: 0 } } },
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.55, w: 12.1, h: 0.8, fontFace: "Cambria", fontSize: 30, bold: true, color: NAVY, valign: "middle", align: "left", margin: 0 }, text: "" } },
  ],
  slideNumber: { x: 12.3, y: 7.0, w: 0.45, h: 0.3, fontSize: 10, color: LGREY, align: "right" },
});
pres.defineSlideMaster({
  title: "DARK",
  background: { color: NAVY },
  objects: [],
});

// ---------- helpers ----------
function card(s, x, y, w, h, fill = CARD, name = "card") {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, {
    x, y, w, h, rectRadius: 0.08, fill: { color: fill }, line: { color: fill }, objectName: name,
    shadow: { type: "outer", color: "000000", opacity: 0.12, blur: 6, offset: 2, angle: 90 },
  });
}
function numBadge(s, x, y, label, d = 0.5, color = ORANGE, fs = 14) {
  s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color }, line: { color } });
  s.addText(label, { x, y, w: d, h: d, align: "center", valign: "middle", fontSize: fs, bold: true, color: WHITE, margin: 0, isTextBox: true });
}
function bullets(s, items, opts) {
  const runs = items.map((t, i) => {
    const o = { bullet: true, breakLine: i < items.length - 1, paraSpaceAfter: 6 };
    if (Array.isArray(t)) return t.map((r, j) => ({ text: r.text, options: { ...r.options, ...(j === 0 ? { bullet: true } : {}), ...(j === t.length - 1 ? { breakLine: i < items.length - 1, paraSpaceAfter: 6 } : {}) } }));
    return [{ text: t, options: o }];
  }).flat();
  s.addText(runs, { fontSize: 16, color: INK, valign: "top", margin: [0, 4, 0, 0], isTextBox: true, ...opts });
}
function statBlock(s, x, y, w, big, small, color = NAVY) {
  s.addText(big, { x, y, w, h: 0.65, fontFace: "Cambria", fontSize: 34, bold: true, color, margin: 0, valign: "bottom", isTextBox: true });
  s.addText(small, { x, y: y + 0.68, w, h: 0.6, fontSize: 13, color: GREY, margin: 0, valign: "top", isTextBox: true });
}
const chartText = { catAxisLabelFontFace: "Calibri", valAxisLabelFontFace: "Calibri", legendFontFace: "Calibri", dataLabelFontFace: "Calibri", titleFontFace: "Calibri",
  catAxisLabelColor: GREY, valAxisLabelColor: GREY, catAxisLabelFontSize: 11, valAxisLabelFontSize: 11, legendFontSize: 11, legendColor: GREY };

// =====================================================================
// 1. Title
// =====================================================================
{
  const s = pres.addSlide({ masterName: "DARK" });
  s.addShape(pres.shapes.OVAL, { x: 10.6, y: -1.2, w: 3.6, h: 3.6, fill: { color: BLUE }, line: { color: BLUE } });
  s.addShape(pres.shapes.OVAL, { x: 11.3, y: 5.3, w: 3.2, h: 3.2, fill: { color: ORANGE }, line: { color: ORANGE } });
  s.addImage({ path: "fsmvu_logo.png", x: 0.8, y: 0.6, w: 0.85, h: 0.85, altText: "Fatih Sultan Mehmet Vakıf University logo" });
  s.addText("VEM25501 · TERM PROJECT · FALL 2026–2027", { x: 0.8, y: 1.85, w: 9, h: 0.35, fontSize: 13, color: ICE, charSpacing: 2, margin: 0, isTextBox: true });
  s.addText("Human Activity Recognition from Smartphone and Wearable Sensors", { x: 0.8, y: 2.3, w: 9.6, h: 1.5, fontFace: "Cambria", fontSize: 38, bold: true, color: WHITE, margin: 0, valign: "top", isTextBox: true });
  s.addText("Handcrafted Features vs. End-to-End Deep Learning under Subject-Independent Evaluation", { x: 0.8, y: 3.85, w: 9.4, h: 0.8, fontSize: 20, color: ICE, margin: 0, valign: "top", isTextBox: true });
  s.addText([
    { text: "Hüseyin ALCABİR", options: { bold: true, color: WHITE, fontSize: 18, breakLine: true } },
    { text: "M.Sc. Artificial Intelligence and Data Engineering · 2662392502", options: { color: ICE, fontSize: 14, breakLine: true } },
    { text: "Instructor: Asst. Prof. Dr. Samet Kaya", options: { color: ICE, fontSize: 14 } },
  ], { x: 0.8, y: 5.05, w: 9, h: 1.1, margin: 0, valign: "top", isTextBox: true });
  s.addText("Fatih Sultan Mehmet Vakıf University · Graduate School", { x: 0.8, y: 6.75, w: 9, h: 0.3, fontSize: 11, color: LGREY, margin: 0, isTextBox: true });
  s.addNotes("Good morning. My project asks a simple question: when we evaluate activity recognition the way it is actually used, on people the model has never seen, does deep learning still beat classical handcrafted features? I will show that the evaluation protocol matters more than the model family.");
}

// =====================================================================
// 2. Motivation
// =====================================================================
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Why This Study?", { placeholder: "title" });
  bullets(s, [
    "HAR recognises walking, sitting, eating … from phone and watch accelerometers and gyroscopes: health monitoring, elderly care, sports",
    "Two families: handcrafted time/frequency features + classical classifiers, or end-to-end deep networks on raw signals",
    "Surveys report that deep models win, often with 95–99% accuracy",
    "But many of those numbers use random window-level splits: the same person appears in training and test",
  ], { x: 0.6, y: 1.65, w: 6.3, h: 4.2 });

  // visual: random vs subject-wise split
  const subjColors = [NAVY, BLUE, ORANGE, "7F9CC8", GREY];
  const x0 = 7.4, sq = 0.42, gap = 0.08;
  card(s, 7.15, 1.6, 5.55, 4.95, CARD, "split-card");
  s.addText("Random split (leaky)", { x: x0, y: 1.8, w: 5, h: 0.35, fontSize: 15, bold: true, color: NAVY, margin: 0, isTextBox: true });
  const rnd = [0, 1, 2, 3, 4, 0, 1, 2, 3, 4];
  const rndTest = [1, 4, 7];
  rnd.forEach((c, i) => {
    const isTest = rndTest.includes(i);
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: x0 + i * (sq + gap), y: 2.25, w: sq, h: sq, rectRadius: 0.05, fill: { color: subjColors[c], transparency: isTest ? 0 : 55 }, line: { color: isTest ? INK : subjColors[c], width: isTest ? 2 : 0.5 } });
  });
  s.addText("Test windows (outlined) come from people already seen in training", { x: x0, y: 2.75, w: 5.05, h: 0.55, fontSize: 13, color: GREY, margin: 0, valign: "top", isTextBox: true });

  s.addText("Subject-wise split (main protocol)", { x: x0, y: 3.55, w: 5, h: 0.35, fontSize: 15, bold: true, color: NAVY, margin: 0, isTextBox: true });
  const sw = [0, 0, 1, 1, 2, 2, 3, 3, 4, 4];
  sw.forEach((c, i) => {
    const isTest = c === 4;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: x0 + i * (sq + gap), y: 4.0, w: sq, h: sq, rectRadius: 0.05, fill: { color: subjColors[c], transparency: isTest ? 0 : 55 }, line: { color: isTest ? INK : subjColors[c], width: isTest ? 2 : 0.5 } });
  });
  s.addText("All test windows belong to an unseen person, which is the real use case", { x: x0, y: 4.5, w: 5.05, h: 0.55, fontSize: 13, color: GREY, margin: 0, valign: "top", isTextBox: true });
  s.addText("Colour = subject · outlined = test", { x: x0, y: 5.85, w: 5, h: 0.3, fontSize: 11, italic: true, color: GREY, margin: 0, isTextBox: true });
  s.addText("The model may learn the person, not the activity.", { x: 0.6, y: 6.05, w: 6.3, h: 0.45, fontFace: "Cambria", italic: true, fontSize: 17, color: NAVY, margin: 0, isTextBox: true });
  s.addNotes("Most HAR papers split windows at random. Because windows overlap by 50% and come from the same people, the test set contains people the model has already seen. That is data leakage. In real use the model meets a new user, so the right protocol is subject-wise: all windows of a test person are held out.");
}

// =====================================================================
// 3. Research questions
// =====================================================================
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Research Questions and Hypotheses", { placeholder: "title" });
  const rq = [
    ["RQ1", "Protocol", "Does a random window-level split inflate macro-F1 compared with a subject-wise split?", "H1: Yes, significantly."],
    ["RQ2", "Model family", "Under subject-wise evaluation, do deep models on raw signals beat handcrafted features?", "H2: 1D-CNN and CNN-LSTM achieve higher macro-F1 than LR, RF, SVM."],
    ["RQ3", "Window and size", "How do window length and model size (edge-device suitability) affect the results?", "H3: 5.12 s beats 1.28 s; a narrower CNN performs worse."],
  ];
  rq.forEach((r, i) => {
    const x = 0.6 + i * 4.1, w = 3.85;
    card(s, x, 1.65, w, 4.3, CARD, "rq-" + (i + 1));
    numBadge(s, x + 0.3, 1.95, r[0], 0.75, ORANGE, 15);
    s.addText(r[1], { x: x + 1.2, y: 2.05, w: w - 1.4, h: 0.55, fontFace: "Cambria", fontSize: 19, bold: true, color: NAVY, margin: 0, valign: "middle", isTextBox: true });
    s.addText(r[2], { x: x + 0.3, y: 2.95, w: w - 0.6, h: 1.5, fontSize: 16, color: INK, margin: 0, valign: "top", isTextBox: true });
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: x + 0.3, y: 4.6, w: w - 0.6, h: 1.1, rectRadius: 0.06, fill: { color: ICE }, line: { color: ICE } });
    s.addText(r[3], { x: x + 0.45, y: 4.6, w: w - 0.9, h: 1.1, fontSize: 14, bold: true, color: NAVY, margin: 0, valign: "middle", isTextBox: true });
  });
  s.addText("Hypotheses and the analysis plan were fixed before running the experiments (preregistration logic: no p-hacking, no HARKing).", { x: 0.6, y: 6.25, w: 12.1, h: 0.45, fontSize: 14, italic: true, color: GREY, margin: 0, isTextBox: true });
  s.addNotes("Three questions. RQ1 is about the protocol, RQ2 about the model family, RQ3 about window length and model size for edge devices. The hypotheses were written down before the experiments, so the results could not shape them.");
}

// =====================================================================
// 4. Data and design
// =====================================================================
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Data and Experimental Design", { placeholder: "title" });
  const ds = [
    ["UCI HAR", "Smartphone on the waist", ["30 subjects · 6 activities", "50 Hz · 9 channels", "10,299 windows of 2.56 s"]],
    ["WISDM", "Smartwatch on the dominant wrist", ["51 subjects · 18 activities", "20 Hz · 6 channels", "130,931 windows of 2.56 s"]],
  ];
  ds.forEach((d, i) => {
    const y = 1.65 + i * 2.2;
    card(s, 0.6, y, 4.9, 2.0, CARD, "ds-" + d[0]);
    s.addText(d[0], { x: 0.85, y: y + 0.15, w: 4.4, h: 0.45, fontFace: "Cambria", fontSize: 20, bold: true, color: NAVY, margin: 0, isTextBox: true });
    s.addText(d[1], { x: 0.85, y: y + 0.6, w: 4.4, h: 0.3, fontSize: 13, italic: true, color: GREY, margin: 0, isTextBox: true });
    bullets(s, d[2], { x: 0.85, y: y + 0.95, w: 4.4, h: 1.0, fontSize: 15 });
  });
  s.addText("Both CC BY 4.0, official UCI repository (#240, #507), downloaded 29 Nov 2026. Classes nearly balanced; macro-F1 is the primary metric.", { x: 0.6, y: 6.1, w: 4.9, h: 0.75, fontSize: 12, color: GREY, margin: 0, valign: "top", isTextBox: true });

  const hdr = (t) => ({ text: t, options: { bold: true, color: WHITE, fill: { color: NAVY }, fontSize: 14 } });
  const rows = [
    [hdr("Variable"), hdr("Levels / setting")],
    ["Model (independent)", "LR (baseline), RF, SVM · 1D-CNN, CNN-LSTM"],
    ["Protocol (independent)", "Subject-wise 5-fold (main) · random 5-fold (leaky) · LOSO check"],
    ["Window (independent)", "2.56 s · 1.28 and 5.12 s on UCI HAR, 50% overlap"],
    ["CNN width (independent)", "k ∈ {8, 16, 32, 64, 128}"],
    ["Metrics (dependent)", "Accuracy, macro-F1, per-class F1, size, latency"],
    ["Controlled", "Same windows, folds, seeds; fixed hyperparameters; same CPU"],
    ["Repetitions", "UCI HAR 5 seeds (LOSO 3) · WISDM 3 seeds"],
  ].map((r, i) => i === 0 ? r : r.map((c, j) => ({ text: c, options: { fontSize: 14, color: INK, bold: j === 0, fill: { color: i % 2 ? WHITE : CARD } } })));
  s.addTable(rows, { x: 5.9, y: 1.65, w: 6.8, colW: [2.35, 4.45], rowH: 0.52, border: { type: "solid", pt: 0.5, color: ICE }, valign: "middle", margin: [0.04, 0.1, 0.04, 0.1], objectName: "design-table" });
  s.addNotes("Two public datasets with different devices: a waist phone and a wrist watch. WISDM is much harder: 18 activities including five eating activities. The design table lists independent, dependent and controlled variables. All models share exactly the same windows, folds and seeds, so comparisons are paired.");
}

// =====================================================================
// 5. Pipeline
// =====================================================================
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Two Approaches on the Same Windows", { placeholder: "title" });
  const box = (x, y, w, h, title, sub, fill, tc) => {
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: fill }, line: { color: fill } });
    s.addText([{ text: title, options: { bold: true, fontSize: 16, color: tc, breakLine: true } }, { text: sub, options: { fontSize: 13, color: tc } }],
      { x: x + 0.15, y, w: w - 0.3, h, margin: 0, valign: "middle", isTextBox: true });
  };
  const arrow = (x1, y1, x2, y2) => s.addShape(pres.shapes.LINE, { x: x1, y: y1, w: x2 - x1, h: y2 - y1, flipV: y2 < y1, line: { color: LGREY, width: 2, endArrowType: "triangle" } });
  box(0.6, 3.05, 2.3, 1.3, "Raw signals", "acc + gyro, x-y-z", NAVY, WHITE);
  arrow(2.9, 3.7, 3.4, 3.7);
  box(3.4, 3.05, 2.3, 1.3, "Sliding windows", "2.56 s, 50% overlap", NAVY, WHITE);
  // top branch
  arrow(5.7, 3.4, 6.2, 2.4);
  box(6.2, 1.75, 2.9, 1.3, "Handcrafted features", "17 per channel · 213 / 142", ICE, NAVY);
  arrow(9.1, 2.4, 9.6, 2.4);
  box(9.6, 1.75, 3.1, 1.3, "Classical models", "LR (baseline) · RF · SVM", ICE, NAVY);
  // bottom branch
  arrow(5.7, 4.0, 6.2, 5.0);
  box(6.2, 4.35, 2.9, 1.3, "Standardised raw input", "per-channel, train fold only", ICE, NAVY);
  arrow(9.1, 5.0, 9.6, 5.0);
  box(9.6, 4.35, 3.1, 1.3, "Deep models", "1D-CNN · CNN-LSTM", ICE, NAVY);
  // features detail
  s.addText("Features: mean, std, min, max, median, IQR, MAD, skewness, kurtosis, energy, zero-crossing rate, first difference, dominant frequency, spectral centroid, spectral entropy, band-energy ratios, axis correlations.", { x: 0.6, y: 5.95, w: 12.1, h: 0.75, fontSize: 13, color: GREY, margin: 0, valign: "top", isTextBox: true });
  s.addText("Deep training: Adam, early stopping on 15% of training subjects, max 20 epochs", { x: 0.6, y: 1.75, w: 5.2, h: 0.9, fontSize: 13, italic: true, color: GREY, margin: 0, valign: "top", isTextBox: true });
  s.addNotes("Both pipelines start from identical windows. The classical branch extracts 17 time and frequency features per channel and feeds LR, RF and an RBF SVM approximated with Nyström. The deep branch uses the raw standardised window: a 3-block 1D-CNN and a compact CNN-LSTM inspired by DeepConvLSTM.");
}

// =====================================================================
// 6. Leakage prevention and statistics
// =====================================================================
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Leakage Prevention and Statistical Analysis", { placeholder: "title" });
  const cols = [
    ["Leakage prevention", [
      "Subject-wise GroupKFold is the main protocol; each seed reshuffles subjects to folds",
      "Scaling fitted on the training fold only",
      "Early-stopping set = 15% of training subjects",
      "Hyperparameters fixed from the literature; test fold used once",
      "Random split reported for comparison only",
    ]],
    ["Statistical analysis", [
      "Unit of observation = subject (n = 30 / 51)",
      "Two methods: Wilcoxon signed-rank + rank-biserial r + 95% bootstrap CI (10,000 resamples)",
      "All five models: Friedman + Nemenyi critical difference",
      "Mean ± std over seeds; α = 0.05",
    ]],
  ];
  cols.forEach((c, i) => {
    const x = 0.6 + i * 6.15;
    card(s, x, 1.65, 5.95, 4.2, i === 0 ? CARD : ICE, "col-" + i);
    numBadge(s, x + 0.3, 1.9, String(i + 1), 0.5);
    s.addText(c[0], { x: x + 0.95, y: 1.9, w: 4.8, h: 0.5, fontFace: "Cambria", fontSize: 19, bold: true, color: NAVY, margin: 0, valign: "middle", isTextBox: true });
    bullets(s, c[1], { x: x + 0.3, y: 2.65, w: 5.4, h: 3.1, fontSize: 16 });
  });
  s.addText("Every window is tested exactly once, so out-of-fold predictions give overall and per-subject macro-F1 for each seed.", { x: 0.6, y: 6.15, w: 12.1, h: 0.45, fontSize: 14, italic: true, color: GREY, margin: 0, isTextBox: true });
  s.addNotes("Leakage is prevented at every step: splits by subject, scaling learned from the training fold, early stopping on training subjects only, and fixed hyperparameters. For statistics, the subject is the unit, so the tests compare people, not correlated windows.");
}

// =====================================================================
// 7. RQ1
// =====================================================================
const models = ["LR", "RF", "SVM", "1D-CNN", "CNN-LSTM"];
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("RQ1: The Random Split Inflates Every Model", { placeholder: "title" });
  const common = {
    barDir: "col", barGrouping: "clustered", chartColors: [LGREY, NAVY], showLegend: true, legendPos: "b",
    showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 9, dataLabelColor: GREY, dataLabelFormatCode: "0.0", barGapWidthPct: 60,
    valGridLine: { color: "E5E5E5", size: 0.5 }, catGridLine: { style: "none" }, valAxisLabelFormatCode: "0",
    showTitle: true, titleFontSize: 14, titleColor: NAVY, valAxisTitle: "Macro-F1 (%)", showValAxisTitle: true, valAxisTitleFontSize: 11, valAxisTitleColor: GREY,
    ...chartText,
  };
  s.addChart(pres.charts.BAR, [
    { name: "Random 5-fold (leaky)", labels: models, values: [97.24, 98.20, 96.79, 95.94, 95.33] },
    { name: "Subject-wise 5-fold", labels: models, values: [93.16, 92.80, 93.37, 92.81, 91.52] },
  ], { x: 0.6, y: 1.6, w: 4.4, h: 4.9, title: "UCI HAR (phone)", valAxisMinVal: 85, valAxisMaxVal: 100, valAxisMajorUnit: 5, ...common, objectName: "rq1-uci" });
  s.addChart(pres.charts.BAR, [
    { name: "Random 5-fold (leaky)", labels: models, values: [71.23, 86.25, 77.45, 78.24, 79.89] },
    { name: "Subject-wise 5-fold", labels: models, values: [64.82, 67.37, 66.95, 63.02, 63.32] },
  ], { x: 5.15, y: 1.6, w: 4.4, h: 4.9, title: "WISDM (watch)", valAxisMinVal: 50, valAxisMaxVal: 100, valAxisMajorUnit: 10, ...JSON.parse(JSON.stringify(common)), objectName: "rq1-wisdm" });
  card(s, 9.85, 1.6, 2.85, 4.9, CARD, "rq1-stats");
  statBlock(s, 10.1, 1.75, 2.45, "+18.9", "points for RF on WISDM: 86.3% → 67.4%", ORANGE);
  statBlock(s, 10.1, 3.2, 2.45, "3.1–5.4", "points of inflation on UCI HAR");
  statBlock(s, 10.1, 4.65, 2.45, "p < 0.001", "for all 10 model × dataset pairs, rrb ≥ 0.90");
  s.addText("H1 supported", { x: 0.6, y: 6.55, w: 4, h: 0.35, fontSize: 14, bold: true, color: GREEN, margin: 0, isTextBox: true });
  s.addNotes("Every model scores higher with the leaky random split. On UCI HAR the gap is 3 to 5 points; on WISDM up to 19 points. Random forest gains the most because it can memorise subject-specific values, and it is the best model under the random split but not under the correct one. The difference is significant for all ten pairs at the subject level. H1 is supported.");
}

// =====================================================================
// 8. RQ2
// =====================================================================
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("RQ2: Deep Models Did Not Beat Handcrafted Features", { placeholder: "title" });
  s.addChart(pres.charts.BAR, [
    { name: "UCI HAR", labels: models, values: [93.16, 92.80, 93.37, 92.81, 91.52] },
    { name: "WISDM", labels: models, values: [64.82, 67.37, 66.95, 63.02, 63.32] },
  ], {
    x: 0.6, y: 1.6, w: 6.4, h: 4.9, barDir: "col", barGrouping: "clustered", chartColors: [NAVY, ORANGE], showLegend: true, legendPos: "b",
    showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 10, dataLabelColor: GREY, dataLabelFormatCode: "0.0",
    valGridLine: { color: "E5E5E5", size: 0.5 }, catGridLine: { style: "none" }, valAxisMinVal: 50, valAxisMaxVal: 100, valAxisMajorUnit: 10,
    showTitle: true, title: "Subject-wise macro-F1 (%), mean over seeds", titleFontSize: 14, titleColor: NAVY, ...chartText, objectName: "rq2-chart",
  });
  const cards = [
    ["UCI HAR: no significant difference", "All five models within 1.9 points (91.5–93.4%). Friedman χ² = 6.3, p = 0.18."],
    ["WISDM: classical models win", "RF and SVM beat both deep models (Friedman χ² = 58.4, p < 0.001; Nemenyi CD = 0.85). SVM beats the 1D-CNN by 4.9 points; the CNN wins for only 6 of 51 subjects."],
  ];
  cards.forEach((c, i) => {
    const y = 1.6 + i * 2.15;
    card(s, 7.35, y, 5.35, 1.95, i === 0 ? CARD : ICE, "rq2-card-" + i);
    s.addText(c[0], { x: 7.6, y: y + 0.15, w: 4.9, h: 0.45, fontFace: "Cambria", fontSize: 17, bold: true, color: NAVY, margin: 0, isTextBox: true });
    s.addText(c[1], { x: 7.6, y: y + 0.65, w: 4.9, h: 1.2, fontSize: 14, color: INK, margin: 0, valign: "top", isTextBox: true });
  });
  s.addText([{ text: "H2 not supported", options: { bold: true, color: ORANGE } }, { text: ": on WISDM the opposite direction is significant.", options: { color: INK } }], { x: 7.35, y: 6.0, w: 5.35, h: 0.45, fontSize: 15, margin: 0, isTextBox: true });
  s.addNotes("Under the correct protocol, the deep models do not win. On UCI HAR all models are statistically tied. On WISDM, random forest and SVM are significantly better than both deep models according to Friedman and Nemenyi. So H2 is rejected, and on WISDM the opposite is true.");
}

// =====================================================================
// 9. Per-class
// =====================================================================
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Where They Differ: Sitting vs. Standing", { placeholder: "title" });
  const hdr = (t) => ({ text: t, options: { bold: true, color: WHITE, fill: { color: NAVY }, fontSize: 14, align: "center" } });
  const data = [["Walking", 95.7, 97.5], ["Walking upstairs", 93.8, 95.1], ["Walking downstairs", 95.4, 97.7], ["Sitting", 87.9, 83.0], ["Standing", 89.1, 84.6], ["Laying", 98.3, 98.9]];
  const rows = [[{ text: "UCI HAR class", options: { bold: true, color: WHITE, fill: { color: NAVY }, fontSize: 14 } }, hdr("SVM"), hdr("1D-CNN"), hdr("Δ")]].concat(
    data.map((r, i) => {
      const d = r[2] - r[1];
      const neg = d < 0;
      const f = { fill: { color: i % 2 ? CARD : WHITE } };
      return [
        { text: r[0], options: { fontSize: 15, color: INK, ...f } },
        { text: r[1].toFixed(1), options: { fontSize: 15, align: "center", color: INK, ...f } },
        { text: r[2].toFixed(1), options: { fontSize: 15, align: "center", color: INK, ...f } },
        { text: (d > 0 ? "+" : "−") + Math.abs(d).toFixed(1), options: { fontSize: 15, align: "center", bold: true, color: neg ? ORANGE : GREEN, ...f } },
      ];
    }));
  s.addTable(rows, { x: 0.6, y: 1.65, w: 6.2, colW: [2.9, 1.1, 1.1, 1.1], rowH: 0.55, border: { type: "solid", pt: 0.5, color: ICE }, valign: "middle", margin: [0.04, 0.1, 0.04, 0.1], objectName: "perclass-table" });
  s.addText("Per-class F1 (%), subject-wise, mean over seeds", { x: 0.6, y: 5.6, w: 6.2, h: 0.3, fontSize: 12, italic: true, color: GREY, margin: 0, isTextBox: true });

  card(s, 7.2, 1.65, 5.5, 2.4, CARD, "confusion-card");
  statBlock(s, 7.45, 1.8, 2.4, "15% / 16%", "sitting → standing / standing → sitting, 1D-CNN", ORANGE);
  statBlock(s, 10.1, 1.8, 2.4, "12% / 9%", "the same errors for the SVM");
  s.addText("Mean and gravity features encode device orientation explicitly, which separates the two static postures.", { x: 7.45, y: 3.25, w: 5.0, h: 0.75, fontSize: 14, color: INK, margin: 0, valign: "top", isTextBox: true });
  card(s, 7.2, 4.3, 5.5, 2.2, ICE, "wisdm-card");
  s.addText("WISDM: eating is hardest", { x: 7.45, y: 4.45, w: 5, h: 0.45, fontFace: "Cambria", fontSize: 17, bold: true, color: NAVY, margin: 0, isTextBox: true });
  s.addText("Sandwich, chips, soup, pasta and drinking reach only 25–57% F1 (RF). They differ mainly in subtle wrist orientation; 19% of sandwich windows are predicted as chips.", { x: 7.45, y: 4.95, w: 5.0, h: 1.45, fontSize: 14, color: INK, margin: 0, valign: "top", isTextBox: true });
  s.addNotes("The deep model is better on dynamic activities but worse on sitting and standing. Handcrafted mean and gravity features capture the phone's orientation, which is exactly what separates these two postures. On WISDM, the eating activities are the hardest for every model.");
}

// =====================================================================
// 10. RQ3
// =====================================================================
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("RQ3: Window Length and Model Size", { placeholder: "title" });
  s.addChart(pres.charts.LINE, [
    { name: "LR", labels: ["1.28 s", "2.56 s", "5.12 s"], values: [91.98, 93.16, 94.77] },
    { name: "RF", labels: ["1.28 s", "2.56 s", "5.12 s"], values: [92.14, 92.80, 93.32] },
    { name: "SVM", labels: ["1.28 s", "2.56 s", "5.12 s"], values: [92.49, 93.37, 94.08] },
    { name: "1D-CNN", labels: ["1.28 s", "2.56 s", "5.12 s"], values: [92.42, 92.81, 92.59] },
    { name: "CNN-LSTM", labels: ["1.28 s", "2.56 s", "5.12 s"], values: [92.01, 91.52, 90.38] },
  ], {
    x: 0.6, y: 1.6, w: 5.9, h: 4.6, chartColors: [NAVY, BLUE, "7F9CC8", ORANGE, "E39A62"], lineSize: 2.5, lineDataSymbol: "circle", lineDataSymbolSize: 7,
    showLegend: true, legendPos: "b", valGridLine: { color: "E5E5E5", size: 0.5 }, catGridLine: { style: "none" },
    valAxisMinVal: 89, valAxisMaxVal: 95, valAxisMajorUnit: 1, valAxisLabelFormatCode: "0",
    showTitle: true, title: "UCI HAR subject-wise macro-F1 (%) vs. window length", titleFontSize: 14, titleColor: NAVY, ...chartText, objectName: "rq3-window",
  });
  s.addText("Longer windows help the classical models (+1.2 to +2.8 points, p < 0.003); the CNN is flat and the CNN-LSTM degrades (−1.8, p = 0.010).", { x: 0.6, y: 6.25, w: 5.9, h: 0.7, fontSize: 13, color: GREY, margin: 0, valign: "top", isTextBox: true });

  const hdr = (t) => ({ text: t, options: { bold: true, color: WHITE, fill: { color: NAVY }, fontSize: 13, align: "center" } });
  const eff = [["1D-CNN k = 8", "4.4 KB", "0.57", "89.4"], ["1D-CNN k = 32", "47.5 KB", "0.65", "92.2"], ["1D-CNN k = 64", "175 KB", "0.85", "92.8"], ["CNN-LSTM", "224 KB", "1.69", "91.5"], ["SVM", "4.8 MB", "44.4", "93.4"], ["RF", "11.9 MB", "70.5", "92.8"]];
  const rows = [[{ text: "UCI HAR model", options: { bold: true, color: WHITE, fill: { color: NAVY }, fontSize: 13 } }, hdr("Size"), hdr("ms / window"), hdr("Macro-F1")]].concat(
    eff.map((r, i) => r.map((c, j) => ({ text: c, options: { fontSize: 14, color: (i === 1) ? NAVY : INK, bold: i === 1, align: j ? "center" : "left", fill: { color: i === 1 ? ICE : (i % 2 ? CARD : WHITE) } } }))));
  s.addTable(rows, { x: 6.9, y: 1.6, w: 5.8, colW: [2.0, 1.2, 1.3, 1.3], rowH: 0.46, border: { type: "solid", pt: 0.5, color: ICE }, valign: "middle", margin: [0.04, 0.1, 0.04, 0.1], objectName: "eff-table" });
  s.addText("Single-thread CPU, batch 1; classical latency includes feature extraction. On WISDM, RF grows to 955 MB.", { x: 6.9, y: 4.95, w: 5.8, h: 0.55, fontSize: 12, italic: true, color: GREY, margin: 0, valign: "top", isTextBox: true });
  s.addText([{ text: "H3 partly supported", options: { bold: true, color: ORANGE } }, { text: ": a 12k-parameter CNN (48 KB) keeps almost all accuracy and runs 60–100× faster than the feature pipelines.", options: { color: INK } }], { x: 6.9, y: 5.65, w: 5.8, h: 0.85, fontSize: 14, margin: 0, valign: "top", isTextBox: true });
  s.addNotes("Longer windows help the classical models significantly, but not the deep ones; the CNN-LSTM even gets worse, probably because longer windows halve the number of training examples. For edge devices the picture flips: the CNNs are tiny and under 2 ms per window, while the classical pipelines spend 28 to 71 ms extracting features. Accuracy only drops below width 32.");
}

// =====================================================================
// 10b. LOSO check
// =====================================================================
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Robustness Check: Leave-One-Subject-Out", { placeholder: "title" });
  s.addChart(pres.charts.BAR, [
    { name: "Subject-wise 5-fold", labels: models, values: [93.16, 92.80, 93.37, 92.81, 91.52] },
    { name: "LOSO (30 folds)", labels: models, values: [93.243, 93.160, 93.584, 92.646, 91.845] },
  ], {
    x: 0.6, y: 1.6, w: 7.2, h: 4.9, barDir: "col", barGrouping: "clustered", chartColors: [BLUE, ORANGE], showLegend: true, legendPos: "b",
    showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 10, dataLabelColor: GREY, dataLabelFormatCode: "0.0", barGapWidthPct: 60,
    valGridLine: { color: "E5E5E5", size: 0.5 }, catGridLine: { style: "none" }, valAxisMinVal: 85, valAxisMaxVal: 95, valAxisMajorUnit: 2,
    showTitle: true, title: "UCI HAR macro-F1 (%), mean over seeds", titleFontSize: 14, titleColor: NAVY, ...chartText, objectName: "loso-chart",
  });
  card(s, 8.15, 1.6, 4.55, 4.9, CARD, "loso-stats");
  statBlock(s, 8.4, 1.75, 4.1, "≤ 0.41", "points between LOSO and 5-fold, for every model (per subject)");
  statBlock(s, 8.4, 3.2, 4.1, "p = 0.22", "Friedman over 30 subjects: still no difference between models");
  statBlock(s, 8.4, 4.65, 4.1, "0 of 6", "deep-vs-classical pairs significant under LOSO (all p ≥ 0.10)", ORANGE);
  s.addText("The topic card prescribes LOSO; it confirms every UCI HAR conclusion.", { x: 0.6, y: 6.55, w: 12.1, h: 0.4, fontSize: 14, italic: true, color: GREY, margin: 0, isTextBox: true });
  s.addNotes("The topic card asks for leave-one-subject-out, so I ran it on UCI HAR: 30 folds, three seeds, all five models. LOSO and subject-wise 5-fold agree within 0.4 points for every model. The model comparison does not change: Friedman p equals 0.22, and none of the deep-versus-classical pairs is significant. So once subjects are separated, the exact subject-independent protocol matters little.");
}

// =====================================================================
// 11. Discussion
// =====================================================================
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Discussion: The Protocol Dominates", { placeholder: "title" });
  card(s, 0.6, 1.65, 4.1, 4.85, NAVY, "big-stat");
  s.addText("18.9", { x: 0.85, y: 1.95, w: 3.6, h: 1.1, fontFace: "Cambria", fontSize: 60, bold: true, color: WHITE, margin: 0, isTextBox: true });
  s.addText("points: largest protocol gap", { x: 0.85, y: 3.05, w: 3.6, h: 0.4, fontSize: 15, color: ICE, margin: 0, isTextBox: true });
  s.addText("4.4", { x: 0.85, y: 3.85, w: 3.6, h: 1.1, fontFace: "Cambria", fontSize: 60, bold: true, color: ORANGE, margin: 0, isTextBox: true });
  s.addText("points: best − worst model under the correct protocol (WISDM)", { x: 0.85, y: 4.95, w: 3.6, h: 0.8, fontSize: 15, color: ICE, margin: 0, valign: "top", isTextBox: true });
  const pts = [
    ["Agrees with the literature", "Matches Saeb et al. and Lockhart & Weiss, and explains the 95–99% reported with random splits (Ronao & Cho; Ignatov)."],
    ["Why deep learning did not win", "With 24–41 training subjects per fold the networks fit personal movement styles; engineered statistics transfer better across people. Short 20 Hz windows hurt on WISDM."],
    ["Practical implication", "For unseen users, handcrafted features are a strong default. Between-subject variation (≈60–100% per subject) matters more than the classifier."],
  ];
  pts.forEach((p, i) => {
    const y = 1.65 + i * 1.65;
    numBadge(s, 5.05, y + 0.08, String(i + 1), 0.5);
    s.addText(p[0], { x: 5.75, y, w: 6.95, h: 0.45, fontFace: "Cambria", fontSize: 17, bold: true, color: NAVY, margin: 0, valign: "middle", isTextBox: true });
    s.addText(p[1], { x: 5.75, y: y + 0.5, w: 6.95, h: 1.05, fontSize: 14, color: INK, margin: 0, valign: "top", isTextBox: true });
  });
  s.addNotes("The main message: the gap between protocols is several times larger than the gap between models. Choosing the protocol matters more than choosing the model. Our results agree with Saeb and with Lockhart and Weiss. Deep models can still win with more data, augmentation or adversarial training, but the advantage is not automatic.");
}

// =====================================================================
// 12. Threats
// =====================================================================
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Threats to Validity and Limitations", { placeholder: "title" });
  const th = [
    ["Internal", "Fixed rather than tuned hyperparameters; Nyström-approximated SVM; WISDM streams aligned by sample index."],
    ["Construct", "Window-level macro-F1 ignores temporal smoothing; latency measured on a laptop CPU, not on a phone or watch."],
    ["Statistical conclusion", "WISDM uses 3 seeds (1 for deep random-split runs); pairwise tests not corrected for multiple comparisons, though main WISDM results hold at p < 0.001."],
    ["External", "Window, size and LOSO analyses on UCI HAR only; two lab-like datasets, one phone position and one watch model."],
  ];
  th.forEach((t, i) => {
    const x = 0.6 + (i % 2) * 6.15, y = 1.65 + Math.floor(i / 2) * 2.5;
    card(s, x, y, 5.95, 2.3, i === 0 || i === 3 ? CARD : ICE, "threat-" + i);
    numBadge(s, x + 0.3, y + 0.25, String(i + 1), 0.5);
    s.addText(t[0], { x: x + 0.95, y: y + 0.25, w: 4.8, h: 0.5, fontFace: "Cambria", fontSize: 18, bold: true, color: NAVY, margin: 0, valign: "middle", isTextBox: true });
    s.addText(t[1], { x: x + 0.3, y: y + 0.9, w: 5.4, h: 1.3, fontSize: 15, color: INK, margin: 0, valign: "top", isTextBox: true });
  });
  s.addNotes("I report the limits honestly. The most important ones: hyperparameters were fixed, not tuned, which could favour the classical models; WISDM had fewer seeds because everything ran on a CPU; and the window and size analyses were done on UCI HAR only.");
}

// =====================================================================
// 13. Conclusion
// =====================================================================
{
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText("Conclusion and Future Work", { placeholder: "title" });
  const v = [["H1", "Supported", "Random splits inflate macro-F1 for all models, by up to 18.9 points.", GREEN],
    ["H2", "Not supported", "Deep models tie on UCI HAR (also under LOSO) and lose on WISDM.", ORANGE],
    ["H3", "Partly supported", "Longer windows help classical models; CNNs stay accurate down to k = 32.", BLUE]];
  v.forEach((r, i) => {
    const y = 1.65 + i * 1.3;
    card(s, 0.6, y, 7.0, 1.12, CARD, "verdict-" + i);
    numBadge(s, 0.85, y + 0.24, r[0], 0.64, r[3], 14);
    s.addText(r[1], { x: 1.7, y: y + 0.12, w: 5.7, h: 0.4, fontSize: 17, bold: true, color: r[3], margin: 0, isTextBox: true });
    s.addText(r[2], { x: 1.7, y: y + 0.52, w: 5.7, h: 0.5, fontSize: 14, color: INK, margin: 0, valign: "top", isTextBox: true });
  });
  s.addText("HAR studies should report subject-wise results as the primary protocol.", { x: 0.6, y: 5.65, w: 7.0, h: 0.8, fontFace: "Cambria", italic: true, fontSize: 18, color: NAVY, margin: 0, valign: "top", isTextBox: true });
  card(s, 8.0, 1.65, 4.7, 4.85, ICE, "future");
  s.addText("Future work", { x: 8.25, y: 1.85, w: 4.2, h: 0.45, fontFace: "Cambria", fontSize: 19, bold: true, color: NAVY, margin: 0, isTextBox: true });
  bullets(s, ["Nested hyperparameter tuning", "LOSO evaluation on WISDM", "Data augmentation and subject-adversarial / domain-adaptive training", "Hybrid feature + deep models", "On-device latency on phones and watches"], { x: 8.25, y: 2.45, w: 4.25, h: 3.9, fontSize: 15 });
  s.addNotes("To conclude: H1 supported, H2 rejected, H3 partly supported. The evaluation protocol, not the model family, dominates reported performance, so subject-wise results should be the primary protocol in HAR papers.");
}

// =====================================================================
// 14. Thank you
// =====================================================================
{
  const s = pres.addSlide({ masterName: "DARK" });
  s.addShape(pres.shapes.OVAL, { x: 10.6, y: -1.2, w: 3.6, h: 3.6, fill: { color: BLUE }, line: { color: BLUE } });
  s.addShape(pres.shapes.OVAL, { x: 11.3, y: 5.3, w: 3.2, h: 3.2, fill: { color: ORANGE }, line: { color: ORANGE } });
  s.addText("Thank you", { x: 0.8, y: 1.6, w: 9, h: 1.0, fontFace: "Cambria", fontSize: 44, bold: true, color: WHITE, margin: 0, isTextBox: true });
  s.addText("Questions and discussion", { x: 0.8, y: 2.6, w: 9, h: 0.6, fontSize: 22, color: ICE, margin: 0, isTextBox: true });
  s.addText([
    { text: "Open code, experiment log and all out-of-fold predictions", options: { bold: true, color: WHITE, breakLine: true } },
    { text: "github.com/husseinaljaber/har-handcrafted-vs-deep-loso", options: { color: ICE, hyperlink: { url: "https://github.com/husseinaljaber/har-handcrafted-vs-deep-loso" }, breakLine: true } },
    { text: "bash run_all.sh reproduces every table and figure · MIT license", options: { color: ICE } },
  ], { x: 0.8, y: 3.9, w: 9.5, h: 1.3, fontSize: 16, margin: 0, valign: "top", isTextBox: true });
  s.addText("AI use: Claude (Anthropic) was used as a support tool for code, analysis scripts and language editing, and to help run the LOSO check. Research questions, design, main experiments and verification by the author. Full statement in the paper.", { x: 0.8, y: 5.55, w: 9.6, h: 0.75, fontSize: 12, italic: true, color: ICE, margin: 0, valign: "top", isTextBox: true });
  s.addText("Hüseyin ALCABİR · Fatih Sultan Mehmet Vakıf University", { x: 0.8, y: 6.75, w: 9, h: 0.3, fontSize: 11, color: LGREY, margin: 0, isTextBox: true });
  s.addNotes("Everything is open on GitHub: the code, the experiment log and every out-of-fold prediction. One command reproduces the study. Thank you, I am happy to take questions.");
}

(async () => {
  const out = process.argv[2] || "HAR_Presentation_Alcabir_2026.pptx";
  await pres.writeFile({ fileName: out });
  await applyTheme(out, THEME);
  console.log("wrote", out);
})();
