#!/usr/bin/env python3
"""v3.5 Post-Registration PDF generator.

Combined and Two-Stage Discriminators with the Measured Fit Term -- results of the registered run.
Every number is read from the registered outputs (v35_prereg_results.json), the analytic expectation
frozen before the run (analytic_expectations_v35.json) and the published v3.4 per-seed file.
"""
import os, sys, io, json, hashlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
                                HRFlowable, KeepTogether, Image as RLImage)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

_DIR = os.path.dirname(os.path.abspath(__file__))

POST_DOI = '10.5281/zenodo.24917540'
PRE_DOI = '10.5281/zenodo.24857386'
V34_POST = '10.5281/zenodo.24827079'
V34_PRE = '10.5281/zenodo.24772514'
V33_POST = '10.5281/zenodo.24750810'
V32_POST = '10.5281/zenodo.24694717'
DATE = '2026-12-07'
PRE_SHA = '0ba1b88dcc82e5baece5b4e4a5b263189a0dcfc9d4350ec2c4affb3a018fde95'
RUNNER_MD5 = 'a748663ac862f0180b2de29888a7e784'

D = json.load(open(os.path.join(_DIR, 'v35_prereg_results.json')))
AN = json.load(open(os.path.join(_DIR, 'analytic_expectations_v35.json')))
AGG = D['aggregate']
GATES = D['gates']
PRED = {p['id']: p for p in D['predictions']}
VERDICT = D['overall_verdict']
XG = D['config']['x_grid']
NSEED = len(D['per_seed'])
RUNTIME = D['runtime_s']
EPS = D['config']['eps_targets']
ROWS = {(r['arm'], r['x'], o['seed_i']): r for o in D['per_seed'] for r in o['rows']}


def A(arm, x):
    return AGG[f'arm={arm},x={x}']


def col(arm, x, key):
    return np.array([ROWS[(arm, x, s)][key] for s in range(50, 50 + NSEED)], float)


def md5(f):
    return hashlib.md5(open(os.path.join(_DIR, f), 'rb').read()).hexdigest()


# ── fonts and styles ──
for name, path in [('DejaVu', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'),
                   ('DejaVu-Bold', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'),
                   ('DejaVu-Italic', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf'),
                   ('DejaVu-BoldItalic', '/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf')]:
    if os.path.exists(path):
        pdfmetrics.registerFont(TTFont(name, path))
from reportlab.pdfbase.pdfmetrics import registerFontFamily
registerFontFamily('DejaVu', normal='DejaVu', bold='DejaVu-Bold', italic='DejaVu-Italic',
                   boldItalic='DejaVu-BoldItalic')
FONT, FONTB, FONTI = 'DejaVu', 'DejaVu-Bold', 'DejaVu-Italic'
BLUE = HexColor('#2c5f8a'); GREY = HexColor('#888888'); LTGREY = HexColor('#dddddd')
WHITE = HexColor('#ffffff'); LTYELLOW = HexColor('#fff8e1'); LTGREEN = HexColor('#e8f5e9')
LTRED = HexColor('#fdecea')

sTitle = ParagraphStyle('Title', fontName=FONTB, fontSize=16, leading=20, textColor=BLUE,
                        alignment=TA_CENTER, spaceAfter=4*mm)
sSubTitle = ParagraphStyle('SubTitle', fontName=FONT, fontSize=10, leading=13, textColor=GREY,
                           alignment=TA_CENTER, spaceAfter=6*mm)
sH1 = ParagraphStyle('H1', fontName=FONTB, fontSize=13, leading=16, textColor=BLUE,
                     spaceBefore=8*mm, spaceAfter=3*mm, keepWithNext=1)
sH2 = ParagraphStyle('H2', fontName=FONTB, fontSize=11, leading=14, textColor=BLUE,
                     spaceBefore=5*mm, spaceAfter=2*mm, keepWithNext=1)
sBody = ParagraphStyle('Body', fontName=FONT, fontSize=9, leading=12, alignment=TA_JUSTIFY, spaceAfter=2*mm)
sBullet = ParagraphStyle('Bullet', fontName=FONT, fontSize=9, leading=12, leftIndent=6*mm,
                         firstLineIndent=-3*mm, spaceAfter=1.5*mm, alignment=TA_JUSTIFY)
sCap = ParagraphStyle('Caption', fontName=FONTI, fontSize=8, leading=10, textColor=GREY,
                      spaceAfter=3*mm, alignment=TA_JUSTIFY)
sFooter = ParagraphStyle('Footer', fontName=FONTI, fontSize=7.5, leading=10, textColor=GREY,
                         alignment=TA_CENTER, spaceBefore=3*mm)
sBox = ParagraphStyle('Box', parent=sBody, backColor=LTYELLOW, borderPadding=4, spaceBefore=2*mm, spaceAfter=4*mm)
sResult = ParagraphStyle('Result', parent=sBody, backColor=LTGREEN, borderPadding=4, spaceBefore=2*mm, spaceAfter=4*mm)
sWarn = ParagraphStyle('Warn', parent=sBody, backColor=LTRED, borderPadding=4, spaceBefore=2*mm, spaceAfter=4*mm)
sTH = ParagraphStyle('TH', fontName=FONTB, fontSize=8, leading=10, textColor=WHITE)
sTD = ParagraphStyle('TD', fontName=FONT, fontSize=8, leading=10, alignment=TA_CENTER)
sTDL = ParagraphStyle('TDL', fontName=FONT, fontSize=8, leading=10, alignment=TA_LEFT)
sTDB = ParagraphStyle('TDB', fontName=FONTB, fontSize=8, leading=10, alignment=TA_CENTER)

lp = "λ<sub>pos</sub>"
ffit = "f<sub>fit</sub>"
epss = "ε*"
ULf = "UL<sub>full</sub>"
UL2 = "UL<sub>2s</sub>"
ULp = "UL<sub>pos</sub>"
f4 = lambda v: f"{v:.4f}"
f3 = lambda v: f"{v:.3f}"
f5 = lambda v: f"{v:.5f}"
pc = lambda v: f"{v * 100:.1f}%"
g5 = lambda v: "0.0" if abs(v) < 5e-7 else f"{v * 1e5:.1f}"


def P(t, s=sBody):
    return Paragraph(t, s)


def H(cells):
    return [P(c, sTH) for c in cells]


def table(header, rows, widths):
    t = Table([header] + rows, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), BLUE), ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.4, LTGREY),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [WHITE, HexColor('#f7f9fc')]),
        ('TOPPADDING', (0, 0), (-1, -1), 2), ('BOTTOMPADDING', (0, 0), (-1, -1), 2)]))
    return t


# ── headline numbers ──
M0, M200, M400 = A('M', 0), A('M', 200), A('M', 400)
K = {
    'C1': M0['gain_comb'], 'C2': M0['ffit_0.95'], 'C3': M0['rho2s_0.95'], 'C4': M200['pos_over_2s_0.95'],
    'S1': M0['ffit_0.99'], 'S2': M400['ffit_step_0.95'], 'S3': M200['rho2s_0.95'],
    'S4g': A('M0', 200)['gain_comb'], 'S4r': A('M0', 200)['rho2s_0.95'], 'S4p': A('M0', 200)['pos_over_2s_0.95'],
    'D1': M0['gain_comb_TminusArm'], 'D2': M200['gain_comb'],
}
r95 = col('M', 0, 'ul2s_0.95') / col('M', 0, 'ul_full')
r99 = col('M', 0, 'ul2s_0.99') / col('M', 0, 'ul_full')
n_ge_101 = int((r95 >= 1.01).sum())
SE_C3 = r95.std(ddof=1) / np.sqrt(NSEED)
S_full0, S2s0 = col('M', 0, 'S_full').mean(), col('M', 0, 'S2s_0.95').mean()
B_full0, B2s0 = col('M', 0, 'B_full').mean(), col('M', 0, 'B2s_0.95').mean()
SAVED95 = 1 - M0['ffit_0.95']
SAVED99 = 1 - M0['ffit_0.99']
NONE0 = int(sum(ROWS[('M', 0, i)]['t_comb_p'] is None for i in range(50, 50 + NSEED)))
NONE200 = int(sum(ROWS[('M', 200, i)]['t_comb_p'] is None for i in range(50, 50 + NSEED)))
BMAX0 = max(col('M', 0, 'B_full').max(), col('M', 0, 'B2s_0.95').max())
LOW95 = float((1 - col('M', 200, 'ul2s_0.95') / col('M', 200, 'ul_pos')).mean())
LOW99 = float((1 - col('M', 200, 'ul2s_0.99') / col('M', 200, 'ul_pos')).mean())
_e = np.array([ROWS[k][f'eps1_{e:.2f}'] - e for k in ROWS for e in EPS])
EPS_EQ, EPS_N, EPS_MEAN = int((_e == 0).sum()), len(_e), float(_e.mean())
TMAX_SEEN = max(max(col(a, x, 't_comb_f').max(), col(a, x, 't_comb_p').max(), col(a, x, 't2s_0.95').max())
                for a in ('T', 'M', 'M0') for x in XG)


# ── figure ──
def fig_results():
    from matplotlib.lines import Line2D
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.3), dpi=200)
    cols = {'0.99': '#1f6fb4', '0.95': '#d0611a', '0.90': '#2a9d5c'}
    mk = {'0.99': 'o', '0.95': 's', '0.90': '^'}
    xi = np.arange(len(XG))
    ax = axes[0]
    for e in ('0.99', '0.95', '0.90'):
        ax.plot(xi, [A('M', x)[f'ffit_{e}'] for x in XG], '-', marker=mk[e], ms=3.5, lw=1.5, color=cols[e])
        ek = e.rstrip('0') if e == '0.90' else e
        ax.plot(xi, [AN[str(x)][f'q_f_fit_{ek}'] for x in XG], ':', marker=mk[e], ms=3, lw=1.0, color=cols[e],
                mfc='none')
    ax.set_yscale('log'); ax.set_ylim(1e-4, 3)
    ax.set_xticks(xi); ax.set_xticklabels([str(x) for x in XG], fontsize=6.5)
    ax.tick_params(labelsize=6.5)
    ax.set_xlabel(r'$x = s\cdot\mu_\mathrm{PU}$', fontsize=8)
    ax.set_ylabel(r'$f_\mathrm{fit}$ (fraction of conversions still fitted)', fontsize=7.5)
    ax.set_title('(a) toy cost proxy, arm M', fontsize=8, loc='left')
    h = [Line2D([0], [0], color=cols[e], marker=mk[e], ms=3.5, lw=1.5, label=f'{epss} = {e}') for e in ('0.99', '0.95', '0.90')]
    h += [Line2D([0], [0], color='#444444', lw=1.5, label='solid: registered run'),
          Line2D([0], [0], color='#444444', lw=1.0, ls=':', label='dotted: analytic, pre-run')]
    ax = axes[1]
    for e in ('0.99', '0.95', '0.90'):
        ax.plot(xi, [(A('M', x)[f'rho2s_{e}'] - 1) * 100 for x in XG], '-', marker=mk[e], ms=3.5, lw=1.5,
                color=cols[e], label=f'{epss} = {e}')
    ax.axhline(1.0, color='#888888', lw=0.8, ls='--'); ax.axhline(2.0, color='#888888', lw=0.8, ls=':')
    ax.text(0.05, 1.05, 'C3 margin (1%)', fontsize=5.5, va='bottom', ha='left', color='#555555')
    ax.text(0.05, 2.05, 'S3 margin (2%)', fontsize=5.5, va='bottom', ha='left', color='#555555')
    ax.set_ylim(-0.2, 6.2)
    ax.set_xticks(xi); ax.set_xticklabels([str(x) for x in XG], fontsize=6.5)
    ax.tick_params(labelsize=6.5)
    ax.set_xlabel(r'$x = s\cdot\mu_\mathrm{PU}$', fontsize=8)
    ax.set_ylabel(r'$(\mathrm{UL}_\mathrm{2s}/\mathrm{UL}_\mathrm{full} - 1)\times 100\,\%$', fontsize=7.5)
    ax.set_title('(b) sensitivity cost of stage 1, arm M', fontsize=8, loc='left')
    fig.tight_layout(rect=[0, 0.1, 1, 1])
    fig.legend(handles=h, fontsize=6.5, frameon=False, loc='lower center', ncol=5)
    buf = io.BytesIO(); fig.savefig(buf, format='png'); plt.close(fig); buf.seek(0)
    return buf


OUT_PDF = os.path.join(_DIR, 'ALP-ttbar_Toy-MC_v3.5_Post-Registration_Combined-and-Two-Stage-'
                       f'Discriminators-with-the-Measured-Fit-Term_Results_{DATE}.pdf')
doc = SimpleDocTemplate(OUT_PDF, pagesize=A4, leftMargin=20*mm, rightMargin=20*mm, topMargin=18*mm,
                        bottomMargin=18*mm, title='ALP-ttbar Toy MC v3.5 Post-Registration', author='W. S. Paik')
S = []
S.append(P("ALP → e<super>+</super>e<super>−</super> Toy MC v3.5 — Post-Registration", sTitle))
S.append(P("Combined and Two-Stage Discriminators with the Measured Fit Term — Results",
           ParagraphStyle('SubMain', parent=sSubTitle, fontSize=11, textColor=BLUE)))
S.append(P(f"W. S. Paik (Independent Researcher, Auckland, New Zealand)&nbsp;&nbsp;|&nbsp;&nbsp;"
           f"DOI: {POST_DOI}&nbsp;&nbsp;|&nbsp;&nbsp;{DATE}<br/>Pre-registration: DOI {PRE_DOI}", sSubTitle))
S.append(HRFlowable(width="100%", thickness=0.5, color=GREY))
S.append(Spacer(1, 4*mm))

# ── 1. Abstract ──
S.append(P("1. Abstract", sH1))
S.append(P(
    f"v3.5 (pre-registration DOI {PRE_DOI}) tested two uses of the position channel that the v3.4 "
    f"post-registration (DOI {V34_POST}) left open, on the v3.4 samples (arms T, M, M0; seeds 50–99; "
    f"x ∈ {{0, 25, 50, 100, 200, 400}}; the v3.4 threshold grid). A <b>combined</b> discriminator accepts a "
    f"vertex if λ ≥ t<sub>f</sub> and {lp} ≥ t<sub>p</sub>. A <b>two-stage</b> scheme applies {lp} ≥ t<sub>1</sub> "
    f"first, with t<sub>1</sub> set so that a fraction {epss} = 0.99, 0.95 or 0.90 of the base signal passes, and "
    f"the full tag only to the survivors; {ffit}, the fraction of conversion candidates that reach the full "
    f"fit, is the toy cost proxy (not a CPU time). No combined or two-stage quantity had been computed on "
    f"any registered seed before the pre-registration was frozen."))
S.append(P(
    f"<b>Registered verdict: {VERDICT}.</b> Gates G0, G1 and G2 passed (G0: 900 published v3.4 rows "
    f"reproduced exactly; G2: worst fraction of seeds at the ceiling {GATES['g2']['worst_fraction']:.0%}). "
    f"Three of four Core predictions were confirmed and C3 was refuted: at x = 0 in arm M the two-stage "
    f"scheme at {epss} = 0.95 gives mean {UL2}/{ULf} = {f4(K['C3'])}, against the registered margin 1.01. "
    f"All four Secondary and both Diagnostic predictions were confirmed. The combined discriminator adds "
    f"essentially nothing to the full tag (mean gain {f5(K['C1'])} at x = 0). The two-stage scheme at "
    f"{epss} = 0.95 sends {ffit} = {f3(K['C2'])} of the conversion candidates to the full fit ({pc(SAVED95)} "
    f"spared) at a {(K['C3'] - 1) * 100:.2f}% toy sensitivity cost; at {epss} = 0.99 the cost is "
    f"{(r99.mean() - 1) * 100:.3f}% and {pc(SAVED99)} are spared.", sResult))
S.append(P(
    f"The verdict follows from a margin that was fixed in advance and is not changed here. Section 5 "
    f"states what the refuted prediction got wrong; Section 6 lists observations that were not "
    f"pre-registered; Section 8 states the conclusion; Sections 9 and 10 give possible implications and future directions, which are "
    f"post hoc interpretation and not registered results. The study is a toy: nothing is calibrated to a "
    f"detector."))

# ── 2. Execution and integrity ──
S.append(P("2. Execution and Integrity", sH1))
S.append(P(
    f"The pre-registration (DOI {PRE_DOI}) was published on Zenodo with publication date 2026-12-06; the "
    f"pre-registration PDF is dated 2026-12-05 (SHA-256 {PRE_SHA[:16]}…). The registered run "
    f"was started after the Zenodo upload list showed the record as published (screenshot at 06:37 NZDT, i.e. 17:37 UTC; run "
    f"started at 17:38:52 UTC on 2026-12-06), with the runner whose MD5 is the one listed in the archive "
    f"({RUNNER_MD5}). The exact minute of publication is not separately recorded in the archive."))
S.append(P(
    f"<b>Two executions.</b> The first execution (started 17:38:52 UTC) left a log with only the four "
    f"module-integrity lines and wrote no result file; it was no longer running when checked at 17:46 UTC, "
    f"and the cause was not recorded. The same, unchanged runner was started again at 17:46:19 UTC and "
    f"completed in about {RUNTIME:.0f} s. Only the second execution produced results; every number in this "
    f"document comes from it, and the log of the first is kept in the archive. No code, grid, seed, margin "
    f"or decision rule differs between the two."))
S.append(P("Integrity of the registered output files:", sBody))
INT = [["v35_prereg_results.json", md5('v35_prereg_results.json')],
       ["v35_prereg_per_seed.csv", md5('v35_prereg_per_seed.csv')],
       ["v35_prereg_prediction_scorecard.csv", md5('v35_prereg_prediction_scorecard.csv')],
       ["run_v35_prereg.py (registered runner)", RUNNER_MD5]]
S.append(table(H(["File", "MD5"]), [[P(a, sTDL), P(b, sTD)] for a, b in INT], [75*mm, 85*mm]))
S.append(Spacer(1, 3*mm))
g0, g1, g2 = GATES['g0'], GATES['g1'], GATES['g2']
S.append(table(H(["Gate", "Result", "Detail"]), [
    [P("G0", sTDB), P("PASS", sTD), P(f"Reproduction of the published v3.4 per-seed rows: {g0['n_rows']} rows, "
                                      f"{g0['n_mismatches']} mismatches, maximum relative deviation "
                                      f"{g0['max_rel_deviation']:g}.", sTDL)],
    [P("G1", sTDB), P("PASS", sTD), P(f"Structure: t<sub>p</sub> = None slice equals the full tag in the UL proxy "
                                      f"(maximum relative deviation {g1['max_slice_rel_deviation']:.1e}; "
                                      f"{g1['slice_rows_with_other_tied_threshold']} rows with a different tied "
                                      f"threshold); UL<sub>comb</sub> ≤ UL<sub>full</sub>; ε<sub>1</sub> ≥ ε*; "
                                      f"{ffit} ordered in ε*.", sTDL)],
    [P("G2", sTDB), P("PASS", sTD), P(f"Ceiling: worst fraction of seeds with background left and the optimum "
                                      f"at λ = 100 is {g2['worst_fraction']:.2f} (limit {g2['limit']:.2f}); the "
                                      f"largest selected threshold in the registered run is "
                                      f"{TMAX_SEEN:.0f}.", sTDL)],
], [14*mm, 16*mm, 130*mm]))
S.append(P("All three gates were evaluated on the output of the single completed execution before any "
           "prediction, as the pre-registered decision order requires.", sCap))
RC = os.path.join(_DIR, 'repro_check.json')
if os.path.exists(RC):
    R = json.load(open(RC))
    S.append(P(
        f"<b>Reproduction.</b> After the registered run, the runner was executed once more from a fresh copy of "
        f"the archive files (started {R['start_utc']}; {R['runtime_s']:.0f} s). "
        f"The per-seed CSV is {'byte-identical' if R['per_seed_identical'] else 'NOT byte-identical'}, the "
        f"scorecard CSV is {'byte-identical' if R['scorecard_identical'] else 'NOT byte-identical'}, and the "
        f"results JSON is {'identical apart from timing fields' if R['json_identical_except_time'] else 'NOT identical apart from timing fields'}. "
        f"This copy is a check, not a second registered run; every number in this document comes from the "
        f"registered execution.", sBody))

# ── 3. Scorecard ──
sc = lambda st: P(st, sTDB)
S.append(P("3. Prediction Scorecard", sH1))
SC = [
    ["C1", "Core", f"g<sub>comb</sub>(M, x = 0) &lt; 0.01", f5(K['C1']), PRED['C1']['status']],
    ["C2", "Core", f"{ffit}(0.95; M, x = 0) &lt; 0.25", f4(K['C2']), PRED['C2']['status']],
    ["C3", "Core", f"{UL2}(0.95)/{ULf} (M, x = 0) &lt; 1.01", f4(K['C3']), PRED['C3']['status']],
    ["C4", "Core", f"{ULp}/{UL2}(0.95) (M, x = 200) &gt; 1", f4(K['C4']), PRED['C4']['status']],
    ["S1", "Secondary", f"{ffit}(0.99; M, x = 0) &gt; 0.5", f4(K['S1']), PRED['S1']['status']],
    ["S2", "Secondary", f"{ffit}(0.95; x = 400) − {ffit}(0.95; x = 0) &gt; 0 (M)", f"{K['S2']:+.4f}", PRED['S2']['status']],
    ["S3", "Secondary", f"{UL2}(0.95)/{ULf} (M, x = 200) &lt; 1.02", f4(K['S3']), PRED['S3']['status']],
    ["S4", "Secondary", f"M0, x = 200: g<sub>comb</sub> &lt; 0.01; {UL2}/{ULf} &lt; 1.02; {ULp}/{UL2} &gt; 1",
     f"{f5(K['S4g'])}; {f4(K['S4r'])}; {f4(K['S4p'])}", PRED['S4']['status']],
    ["D1", "Diagnostic", "g<sub>comb</sub><super>T</super>(0) − g<sub>comb</sub><super>M</super>(0) &gt; 0 (paired)",
     f"{K['D1']:+.5f}", PRED['D1']['status']],
    ["D2", "Diagnostic", f"g<sub>comb</sub>(M, x = 200) &lt; 0.01", f5(K['D2']), PRED['D2']['status']],
]
S.append(table(H(["ID", "Tier", "Criterion (means over seeds 50–99)", "Observed", "Status"]),
               [[P(a, sTDB), P(b, sTD), P(c, sTDL), P(d, sTD), sc(e)] for a, b, c, d, e in SC],
               [9*mm, 22*mm, 60*mm, 37*mm, 32*mm]))
S.append(P(f"Overall verdict by the registered rule (NOT SUPPORTED if C2 or C3 is refuted): "
           f"<b>{VERDICT}</b>.", sBody))

# ── 4. Results ──
S.append(P("4. Results of the Registered Run", sH1))
S.append(P("4.1 Arm M across overlay strength", sH2))
hdr = ["x", "g<sub>comb</sub> (×10<super>−5</super>)", f"{ffit} 0.99", f"{ffit} 0.95", f"{ffit} 0.90",
       "ρ<sub>2s</sub> 0.99", "ρ<sub>2s</sub> 0.95", "ρ<sub>2s</sub> 0.90", f"{ULp}/{UL2} 0.95"]
rows = []
for x in XG:
    a = A('M', x)
    rows.append([P(str(x), sTD), P(g5(a['gain_comb']), sTD), P(f3(a['ffit_0.99']), sTD),
                 P(f3(a['ffit_0.95']), sTD), P(f"{a['ffit_0.90']:.4f}", sTD), P(f"{a['rho2s_0.99']:.5f}", sTD),
                 P(f4(a['rho2s_0.95']), sTD), P(f4(a['rho2s_0.90']), sTD), P(f4(a['pos_over_2s_0.95']), sTD)])
S.append(table(H(hdr), rows, [10*mm, 21*mm, 16*mm, 16*mm, 17*mm, 19*mm, 19*mm, 19*mm, 23*mm]))
S.append(P("Table 1. Means over seeds 50–99. g<sub>comb</sub> = UL<sub>full</sub>/UL<sub>comb</sub> − 1. "
           "ρ<sub>2s</sub> = UL<sub>2s</sub>/UL<sub>full</sub> at the stated ε*. All entries are registered outputs; the ε* = 0.90 columns enter no prediction.", sCap))
S.append(RLImage(fig_results(), width=170*mm, height=170*mm * 3.3 / 7.2))
S.append(P(f"Figure 1. (a) {ffit} against overlay strength in arm M. Solid: registered run. Dotted, open "
           f"markers: the analytic expectation frozen before the run (formula only, no toy sample). "
           f"(b) Sensitivity cost of stage 1 in arm M, in percent, with the C3 (1%) and S3 (2%) margins.", sCap))

S.append(P("4.2 Arms T and M0", sH2))
rowsT = []
for arm, x in (('T', 0), ('M', 0), ('M0', 200), ('M', 200), ('T', 200)):
    a = A(arm, x)
    rowsT.append([P(f"{arm}", sTD), P(str(x), sTD), P(g5(a['gain_comb']), sTD), P(f4(a['R_UL']), sTD),
                  P(f3(a['ffit_0.95']), sTD), P(f4(a['rho2s_0.95']), sTD), P(f4(a['pos_over_2s_0.95']), sTD)])
S.append(table(H(["Arm", "x", "g<sub>comb</sub> (×10<super>−5</super>)", f"R<sub>UL</sub> = {ULp}/{ULf}",
                  f"{ffit} 0.95", "ρ<sub>2s</sub> 0.95", f"{ULp}/{UL2} 0.95"]), rowsT,
               [14*mm, 12*mm, 28*mm, 32*mm, 22*mm, 26*mm, 26*mm]))
S.append(P(f"Table 2. Selected arm and overlay combinations. The truth-based arm T has the larger combined "
           f"gain at x = 0 (D1: paired difference {K['D1']:+.5f}), but both gains are below 0.0003. Arms M and M0 "
           f"differ only through the ad hoc fit noise, which is zero at x = 0.", sCap))

# ── 5. Interpretation ──
S.append(P("5. Interpretation", sH1))
S.append(P(
    f"The pre-registered interpretation map assigns to <i>C2 ✗ or C3 ✗</i> the reading: <i>a 5% stage-1 "
    f"budget does not remove most fits, or it costs 1% or more in toy sensitivity: the economic argument "
    f"for a position-based pre-selection is not supported in this toy.</i> C2 was confirmed, so the "
    f"reading rests on C3. In plain terms: in this toy, stage 1 at {epss} = 0.95 spares {pc(SAVED95)} of the "
    f"conversion candidates the full fit but costs {(K['C3'] - 1) * 100:.2f}% of the UL proxy, 0.35 percentage points more than the "
    f"registered tolerance. By the registered rule the economic argument, as formulated with a 1% tolerance, "
    f"is not supported.", sWarn))
S.append(P("What the refuted prediction got wrong:", sBody))
for t in [
    f"• <b>The reason given for C3 was too strong.</b> The pre-registration argued that the signal removed "
    f"by stage 1 at {epss} = 0.95 lies inside material bands ({lp} ≈ −3) and is already rejected by the full "
    f"tag. Measured: the two-stage optimum retains {S2s0 / S_full0 * 100:.2f}% of the signal that the full tag "
    f"retains at its own optimum ({S2s0:,.0f} against {S_full0:,.0f} weighted events in arm M at x = 0). The two-stage "
    f"scan could have kept the full-tag optimum's cut and mass window, so at least about 1.3% of the signal "
    f"that the full tag keeps has {lp} below t<sub>1</sub>. Whether that signal lies inside the material bands, "
    f"as the rationale assumed, is not recorded in the registered outputs.",
    f"• <b>The cost is a signal-efficiency cost.</b> In every seed the background left at the optimum "
    f"is below 2.25 events (largest {BMAX0:.2f}; means {B_full0:.2f} with the full tag and {B2s0:.2f} with "
    f"the two-stage scheme), so the UL proxy max(3, 2√B)/S equals 3/S. The mean ratio of the UL proxies "
    f"({f4(K['C3'])}) therefore matches the ratio of the retained signals ({S_full0 / S2s0:.4f}).",
    f"• <b>The refutation is not the result of a few seeds.</b> All {n_ge_101} of {NSEED} seeds give "
    f"{UL2}/{ULf} ≥ 1.01 at x = 0 (range {r95.min():.4f}–{r95.max():.4f}); the seed-to-seed standard error "
    f"of the mean is {SE_C3:.5f}, so the mean exceeds the margin by about {(K['C3'] - 1.01) / SE_C3:.0f} standard errors.",
    f"• <b>The margin was not tuned.</b> It was fixed at 1.01 before any combined or two-stage quantity "
    f"existed for the registered seeds, and it is not revised here.",
]:
    S.append(P(t, sBullet))
S.append(P("What the registered run does establish, within the toy:", sBody))
for t in [
    f"• The combined discriminator brings no sensitivity beyond the full tag: the gain is {f5(K['C1'])} at "
    f"x = 0 and {f5(K['D2'])} at x = 200 (C1, D2), and {K['S4g']:.5f} in arm M0 (S4). The reason is the regime: "
    f"with less than 2.25 background events left, the UL proxy is 3/S, so a further {lp} cut can only remove "
    f"signal. The combined optimum keeps no {lp} cut (t<sub>p</sub> = None) in {NONE0} of {NSEED} seeds at "
    f"x = 0 and {NONE200} of {NSEED} at x = 200, and t<sub>p</sub> = −3 otherwise.",
    f"• Stage 1 is a large lever on the cost proxy. At {epss} = 0.95, {ffit} is {f3(K['C2'])} at x = 0 and "
    f"{f3(A('M', 400)['ffit_0.95'])} at x = 400 (C2, S2); at {epss} = 0.99, {ffit} is {f3(K['S1'])} (S1).",
    f"• Under the overlay the two-stage scheme at {epss} = 0.95 keeps a lower UL proxy than {lp} alone "
    f"(x = 200: {ULp}/{UL2} = {f4(K['C4'])}, C4) and its cost falls to {(K['S3'] - 1) * 100:.2f}% (S3).",
    f"• None of this rests on the ad hoc fit noise (S4, arm M0 at x = 200).",
]:
    S.append(P(t, sBullet))
S.append(P(
    "What it does not establish: any property of a real detector or of a real reconstruction. "
    f"{ffit} counts conversion candidates that reach the fit. It is not a CPU time, a trigger rate or a "
    "memory cost, and the UL proxy is not an analysis sensitivity. The overlay is the uncalibrated v3.2 "
    "overlay without fake vertices, and x is a toy label.", sBody))

# ── 6. Descriptive observations ──
S.append(P("6. Descriptive Observations (Not Pre-Registered)", sH1))
S.append(P("The quantities below were recorded by the registered runner. No prediction uses them, and they "
           "are reported without a decision rule.", sBox))
for t in [
    f"• <b>The analytic expectation missed the magnitude of the cost proxy.</b> At x = 0 the analytic {ffit} was "
    f"{AN['0']['q_f_fit_0.99']:.3f}, {AN['0']['q_f_fit_0.95']:.3f} and {AN['0']['q_f_fit_0.9']:.4f} for "
    f"{epss} = 0.99, 0.95 and 0.90; the registered values are {f3(M0['ffit_0.99'])}, {f3(M0['ffit_0.95'])} and "
    f"{M0['ffit_0.90']:.4f}, so the expectation was too high at the first two budgets and too low at the third. The rise of {ffit}(0.95) from x = 0 to x = 400 was "
    f"{AN['400']['q_f_fit_0.95'] - AN['0']['q_f_fit_0.95']:+.3f} analytically and "
    f"{K['S2']:+.3f} in the run. The direction (a steep cliff between {epss} = 0.99 and 0.95) was right; "
    f"the magnitudes were not. The registered margins were wide enough for C2, S1 and S2 to hold anyway.",
    f"• <b>Stage-1 thresholds.</b> The mean {lp} threshold t<sub>1</sub> at x = 0 is {M0['t1_0.99']:.2f} "
    f"({epss} = 0.99), {M0['t1_0.95']:.2f} (0.95) and {M0['t1_0.90']:+.2f} (0.90, seed SD {M0['t1_0.90_sd']:.2f}), "
    f"i.e. the first lies inside the in-band range (λ<sub>pos</sub> ≈ −3.35 to −2.6 in the pre-registration) and the "
    f"other two above it, consistent with the cliff in {ffit} between these budgets. The realised signal fraction "
    f"ε<sub>1</sub> is never below ε* and exceeds it on average by about 10<super>−5</super> (equal to ε* in "
    f"{EPS_EQ} of {EPS_N} rows), as the integer rule implies.",
    f"• <b>Stage 1 at ε* = 0.90.</b> The cost grows from {(r99.mean() - 1) * 100:.3f}% ({epss} = 0.99) to "
    f"{(K['C3'] - 1) * 100:.2f}% (0.95) to {(M0['rho2s_0.90'] - 1) * 100:.2f}% (0.90) at x = 0. At "
    f"{epss} = 0.90 the two-stage UL proxy is higher than that of {lp} alone at x = 0 "
    f"({ULp}/{UL2} = {f4(M0['pos_over_2s_0.90'])}) and at x = 200 ({f4(M200['pos_over_2s_0.90'])}); it reaches 1 "
    f"only near x = 400 ({f4(M400['pos_over_2s_0.90'])}).",
    f"• <b>Overlay dependence of the cost.</b> {UL2}/{ULf} at {epss} = 0.95 falls with overlay strength "
    f"({f4(M0['rho2s_0.95'])} at x = 0, {f4(M200['rho2s_0.95'])} at 200, {f4(M400['rho2s_0.95'])} at 400), while "
    f"{ffit} rises. The mechanism was not studied: the two-stage scan re-optimises the full-tag cut and "
    f"the mass window at each x, so the change cannot be attributed to the overlap of the two cuts alone.",
    f"• <b>Arm T.</b> The truth-based fit term gives a combined gain of {A('T', 0)['gain_comb']:.5f} at x = 0, "
    f"larger than in arm M, as D1 predicted, and a two-stage cost of {(A('T', 0)['rho2s_0.95'] - 1) * 100:.2f}% at "
    f"{epss} = 0.95, similar to arm M.",
]:
    S.append(P(t, sBullet))

# ── 7. Clarification ──
S.append(P("7. Clarification of the Pre-Registration Text", sH1))
S.append(P(
    f"The pre-registration states, for C3, that the full tag \"rejects almost all\" of the signal removed by "
    f"stage 1 (Section 5.1 of the pre-registration). Section 5 shows that at least about 1.3% of the full-tag signal has "
    f"{lp} below the stage-1 threshold at {epss} = 0.95; whether it lies inside the bands is not recorded. The statement was part of the rationale, not of any prediction, "
    f"margin or decision rule, and the published pre-registration is unchanged."))

# ── 8. Possible implications ──
S.append(P("8. Conclusion", sH1))
S.append(P("This section states only what the registered run established, within the toy.", sBox))
for t in [
    f"• <b>Verdict.</b> {VERDICT}, by the pre-registered rule: C3 was refuted ({UL2}/{ULf} = {f4(K['C3'])} at "
    f"{epss} = 0.95, x = 0, against the margin 1.01, which is not changed). C1, C2 and C4, the four Secondary "
    f"and both Diagnostic predictions were confirmed, and all three gates passed.",
    f"• <b>Combined discriminator.</b> It adds essentially nothing to the full tag (mean gain {f5(K['C1'])} at "
    f"x = 0, {f5(K['D2'])} at x = 200).",
    f"• <b>Two-stage scheme.</b> At {epss} = 0.95 it sends {K['C2'] * 100:.1f}% of the conversion candidates to the full fit at a "
    f"{(K['C3'] - 1) * 100:.2f}% toy sensitivity cost; at {epss} = 0.99, {K['S1'] * 100:.0f}% at a cost of about "
    f"{(r99.mean() - 1) * 100:.3f}%. In the UL proxy it is never meaningfully better than the full tag.",
    f"• <b>Against {lp} alone.</b> Under the overlay (x = 200), {ULp}/{UL2} = {f4(K['C4'])} at {epss} = 0.95 "
    f"and {f4(M200['pos_over_2s_0.99'])} at 0.99, i.e. the two-stage UL proxy is lower than that of {lp} alone by "
    f"{LOW95 * 100:.2f}% and {LOW99 * 100:.2f}% on average. At {epss} = 0.90 it is higher at x = 0 and x = 200, and "
    f"slightly lower at x = 400 ({ULp}/{UL2} = {f4(M400['pos_over_2s_0.90'])}).",
    "• <b>Scope.</b> These are toy results with a toy cost proxy (not a CPU time) and an uncalibrated overlay; "
    "they do not establish any property of a real detector.",
]:
    S.append(P(t, sBullet))

S.append(P("9. Possible Implications (Post Hoc; Hypotheses, Not Registered Results)", sH1))
S.append(P("This section interprets the registered numbers after the fact. It is not part of the "
           "registered verdict, none of its statements was pre-registered, and it makes no claim about any "
           "detector.", sBox))
for t in [
    f"• <b>A middle option where the fit is the bottleneck.</b> In a real setting where the full vertex fit is "
    f"the computational bottleneck, a two-stage configuration (a position-based pre-selection followed by the "
    f"full tag) may be an intermediate choice: higher sensitivity than the position-only tag and fewer full "
    f"fits than the full tag alone. Which signal-loss budget is appropriate would depend on the real "
    f"detector's fit cost and background conditions.",
    f"• <b>Neither tag alone is the best choice on every axis in the toy.</b> Among the single tags, the full "
    f"tag has the lower UL proxy at every overlay strength and the position-only tag needs no full fit. The two-stage scheme sits "
    f"between them, and at {epss} = 0.95 and 0.99 it beats the position-only tag on the UL proxy (x = 0: "
    f"{ULp}/{UL2} = {f4(M0['pos_over_2s_0.95'])} and {f4(M0['pos_over_2s_0.99'])}; x = 200: {f4(M200['pos_over_2s_0.95'])} "
    f"and {f4(M200['pos_over_2s_0.99'])}). At {epss} = 0.90 it does not at x = 0 or x = 200; at x = 400 the ratio is {f4(M400['pos_over_2s_0.90'])} (Section 6).",
    f"• <b>Mixing the two channels pays only as a cascade.</b> Using both as a joint cut adds "
    f"essentially nothing (mean gain below 0.0005 in every arm and x), whereas using the cheap one first "
    f"and the full one second keeps almost all of the full tag's toy sensitivity while sending only a "
    f"fraction of the conversion candidates to the full fit.",
    f"• <b>The loss budget is the free parameter.</b> At {epss} = 0.99 the toy sensitivity cost is "
    f"{(r99.mean() - 1) * 100:.3f}% and {pc(SAVED99)} of the conversion candidates are spared the fit; at {epss} = 0.95 the cost "
    f"is {(K['C3'] - 1) * 100:.2f}% and {pc(SAVED95)} are spared. Where a real reconstruction lies between the two "
    f"depends on the real cost of the full fit relative to the cheap pre-selection, and on how a percent of "
    f"UL proxy translates into physics reach, neither of which the toy provides.",
    f"• <b>For a future LHCb application</b> (Upgrade I or II), the toy suggests testing a two-stage "
    f"configuration with a loose position-based pre-selection, in a study that uses a measured cost model, "
    f"before preferring either the position-only tag or the full tag alone. This is a hypothesis for "
    f"such a test. The toy is not calibrated to either operating regime, and the trigger architecture would "
    f"need its own cost model.",
]:
    S.append(P(t, sBullet))

# ── 9. Future directions ──
S.append(P("10. Future Directions", sH1))
S.append(P("10.1 New Directions from v3.5", sH2))
for t in [
    f"• <b>A loss-budget scan between 0.95 and 0.99.</b> {ffit} falls from {f3(M0['ffit_0.99'])} to "
    f"{f3(M0['ffit_0.95'])} between the two registered budgets, and the cost rises from "
    f"{(r99.mean() - 1) * 100:.3f}% to {(K['C3'] - 1) * 100:.2f}%. The knee of the trade, if there is one, lies between. A "
    f"pre-registered scan (for example ε* = 0.97 and 0.98) on seeds not used here, with predictions frozen "
    f"before any run of those quantities, would locate it. The registered per-seed values are published, "
    f"so no further ε* values should be computed on seeds 50–99.",
    f"• <b>A defined cost model.</b> Replace the fraction {ffit} by a cost C = c<sub>pos</sub> + "
    f"{ffit}·c<sub>fit</sub> with a stated cost ratio, and pre-register a figure of merit that combines C and "
    f"the UL proxy. The break-even ratio c<sub>pos</sub>/c<sub>fit</sub> at which a two-stage scheme beats "
    f"the full tag is then a quantity to predict.",
    f"• <b>Locate the signal removed by stage 1.</b> Record where the signal that stage 1 removes but the "
    f"full tag would keep lies (inside or outside the material bands; by {lp}, decay length and angle), and "
    f"test whether a stage-1 criterion built from measured quantities only can spare it.",
    f"• <b>Calibrate the analytic expectation.</b> The frozen formula predicted the cliff but not "
    f"the magnitude of {ffit} (Section 6). A study that includes the UL proxy in the analytic expectation would make C3-type "
    f"predictions testable before a run.",
    f"• <b>Detector-level test.</b> A two-stage scheme in the LHCb VELO-like geometry of the v4.0 programme, "
    f"with a measured cost model, is the step that could turn the hypothesis of Section 9 into a result.",
]:
    S.append(P(t, sBullet))
S.append(P("10.2 Carried Forward from the v3.4 Post-Registration", sH2))
S.append(P(
    f"The directions of the v3.4 post-registration (DOI {V34_POST}, Section 8) stand, with two changes of "
    f"status. <i>Predictions without a pilot on the same quantity:</i> done in v3.5, whose predictions were "
    f"frozen without any run of the tested quantities. <i>Combined discriminator with the measured fit term:</i> tested; no sensitivity gain "
    f"(Section 5). The remaining items are unchanged: the normalisation explanation of the falling "
    f"conversion {chr(916)}χ² median, the measured transverse component, the timing-aware pile-up overlay, "
    f"material-budget variation, an independent strength axis, a fake-vertex component and the geometry "
    f"programme. The directions inherited from the v3.1 post-registration (§7.1–§7.12) are carried "
    f"forward through v3.4 §8.3. For §7.12 (cost and trigger arguments), v3.5 adds a toy-level result: a "
    f"position-based first stage sends only a few percent of the conversion candidates to the full fit at a 5% signal-loss budget, at a "
    f"toy sensitivity cost of about 1.3%; the cost and trigger arguments for a real detector remain "
    f"untested.", sBody))

# ── 10. DOI chain ──
S.append(P("11. DOI Chain", sH1))
chain = [
    ("<b>v3.5 post-reg</b>", POST_DOI, "Combined and Two-Stage Discriminators with the Measured Fit Term — results (this document)"),
    ("v3.5 prereg", PRE_DOI, "Combined and Two-Stage Discriminators with the Measured Fit Term"),
    ("v3.4 post-reg", V34_POST, "Measured-Quantity Fit Term on an Extended Threshold Grid — results (SUPPORTED)"),
    ("v3.4 prereg", V34_PRE, "Measured-Quantity Fit Term on an Extended Threshold Grid"),
    ("v3.3 post-reg", V33_POST, "Measured-Quantity Fit Term Under Toy Pile-Up — results (NOT SUPPORTED; grid-ceiling flaw)"),
    ("v3.2 post-reg", V32_POST, f"{lp} Robustness Under Toy Pile-Up — results"),
    ("v3.1 post-reg", "10.5281/zenodo.24627125", f"{lp}-Only Sensitivity &amp; C2 results"),
]
S.append(table(H(["Version", "DOI", "Description"]),
               [[P(a, sTDB if a.startswith('<b>') else sTD), P(b, sTD), P(c, sTDL)] for a, b, c in chain],
               [28*mm, 50*mm, 82*mm]))
S.append(P("Earlier versions are listed in the DOI chains of the v3.1 and v3.4 records.", sCap))

# ── 11. References ──
REFS = [
    "[E1] J. Alimena et al., arXiv:2610.38932 [hep-ph] (2026).",
    "[E3] A. L. Read, J. Phys. G 28 (2002) 2693.",
    "[E5] NumPy v1.26, numpy.org. [E6] ReportLab v5.0.1, reportlab.com. [E7] SciPy v1.14, scipy.org.",
    f"[I1] W. S. Paik, v3.5 pre-registration, DOI: {PRE_DOI}.",
    f"[I2] W. S. Paik, v3.4 post-registration, DOI: {V34_POST}.",
    f"[I3] W. S. Paik, v3.4 pre-registration, DOI: {V34_PRE}.",
]
S.append(KeepTogether([P("12. References", sH1), P(REFS[0])]))
for r in REFS[1:]:
    S.append(P(r))
S.append(Spacer(1, 5*mm))
S.append(HRFlowable(width="100%", thickness=0.5, color=GREY))
S.append(P(f"Frozen simulation modules unchanged since v3.0 (MD5-verified). Post-registration: DOI {POST_DOI}. "
           f"Pre-registration: DOI {PRE_DOI}.", sFooter))
doc.build(S)
print(OUT_PDF)
