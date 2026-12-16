"""Public grant records shared by the deck and the documents. Ordered by issue date."""
from typing import NamedTuple

class Grant(NamedTuple):
    number: str
    kind: str
    issue: str
    application: str
    title: str
    heading: str
    claim: str

    @property
    def url(self):
        return 'https://patents.justia.com/patent/' + self.number.replace(',', '')

SUBSTITUTIONS = 'Optimizing molecule toxicity by replacing target fragments with bioisosteres'
TREES = 'Identifying drivers of molecule toxicity using toxicity analysis trees'
GRANTS = (
    Grant('12,367,951', 'B1', '22 July 2025', '19/009,895', SUBSTITUTIONS,
          'Finding replacement fragments',
          'A computer compares numerical representations of molecular fragments, selects similar replacements and predicts toxicity for each modified molecule. It returns the alternatives with their predictions.'),
    Grant('12,437,846', 'B2', '7 October 2025', '19/009,903', TREES,
          'Tracing toxicity to parts of a molecule',
          'A branching series of molecular changes helps estimate which fragments contribute to predicted toxicity. The method uses those scores to select a variant with lower predicted toxicity and includes synthesizing it.'),
    Grant('12,755,815', 'B2', '6 October 2026', '19/321,122', SUBSTITUTIONS,
          'Comparing alternatives across doses',
          'The method scores fragments using predictions from a tree of molecular variants. It compares dose–response curves for the original and redesigned molecules and includes synthesizing a molecule chosen from that comparison.'),
    Grant('12,776,391', 'B2', '27 October 2026', '19/349,879', SUBSTITUTIONS,
          'Building a liver toxicity training dataset',
          'A two-dimensional hepatocyte assay links images, cell features and biochemical measurements from each well to the compound representation and concentration. The resulting dataset is supplied for training a liver toxicity model.')
)
GRANTED_PATENTS = [(g.number, g.kind, g.title, int(g.issue[-4:])) for g in GRANTS]

def render(source):
    """Use the white paper's type, theme and print defaults."""
    shell=source.split('<main>')[0]
    import re
    shell=re.sub('<title>.*?</title>','<title>U.S. patent record | Datum Line</title>',shell)
    css="""<style>
    .grant{break-inside:avoid;border-top:1px solid var(--rule);padding:26px 0 24px}
    .grant .metadata,.grant .official{font:400 13px/1.5 'IBM Plex Mono',monospace;color:var(--mute)}
    .grant .metadata{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap}
    .grant h2{margin:12px 0 6px;line-height:1.18}
    .grant p{margin:7px 0}
    .grant a,.ver a{color:var(--gtx,#0c7559);text-underline-offset:3px;text-decoration:underline}
    .grant .metadata a{font-weight:500;font-size:16px}
    .grants article:last-child{border-bottom:1px solid var(--rule)}
    .ver{font-size:15px;margin:24px 0}
    .grants article:first-child{border-top:0}
    .grants .caption{color:var(--soft);font-size:15px}
    @media print{
     @page{size:letter;margin:.58in .68in}
     .mast{padding-bottom:12px;margin-bottom:6px}.mast h1{font-size:32px;margin:10px 0}
     .mast .sub{font-size:15px;line-height:1.3;margin-bottom:6px}.byline{display:none}
     .grant{padding:10px 0 9px}.grant p{font-size:13.3px;line-height:1.29;margin:4px 0}
     .grant .metadata,.grant .official{font-size:11px}.grant .metadata a{font-size:12px}
     .grant h2{font-size:19px;margin:4px 0}.grants .caption,.ver{font-size:12.5px;line-height:1.3}
     .ver{margin:10px 0}.grant a,.ver a{color:#0c7559}
    }
    .group{padding:0 0 18px;margin:30px 0 0;break-after:avoid}
    .group h2{margin:9px 0 0;font-size:25px;line-height:1.15;text-wrap:balance}
    .group .eyebrow{color:var(--grn)}.grant h3{font-size:21px;letter-spacing:-.02em;margin:12px 0 6px;color:var(--ink)}
    @media print{.group{margin:12px 0 0;padding:0 0 8px}.group h2{margin:3px 0 0;font-size:18px}.grant h3{font-size:15.5px;line-height:1.15;margin:6px 0 2px}.grant{padding:9px 0 7px}.group .eyebrow{font-size:10px}.ver{margin-top:9px}.mast .sub{font-size:14px}}
    </style>"""
    intro="""<main><header class="mast">
    <div class="eyebrow"><span>Datum Line</span><span class="grn">Research background</span></div>
    <h1>Four U.S. <span class="grn">patent grants</span></h1>
    <p class="sub">Each names Katherine Lynn Titterton as a co-inventor and AxiomBio, Inc. as the assignee. The four grants have two titles. Each summary below describes its first claim.</p>
    <div class="byline"><a class="back" href="./">All documents</a> &nbsp; <a class="back" href="../#02a">Founder slide</a> &nbsp; <a class="back" href="patents.pdf">PDF</a></div></header>
    <div class="grants">"""
    rows=[]
    for grant in sorted(GRANTS,key=lambda x:x.title!=SUBSTITUTIONS):
        if grant is GRANTS[0] or grant.title==TREES:
            count="Three related grants" if grant.title==SUBSTITUTIONS else "One grant"
            rows.append(f'<section class="group"><div class="eyebrow">{count}</div><h2>{grant.title}</h2></section>')
        extra=''
        if grant.number=='12,776,391':
            extra='<p class="caption"><b>Controls in this grant.</b> Claim 2 specifies primary human hepatocytes. Claims 14–17 add control wells, spatial checks and normalization of assay results or features against controls within this workflow.</p>'
        rows.append(f'''<article class="grant" id="us{grant.number.replace(",","")}">
        <div class="metadata"><a href="{grant.url}" aria-label="Read U.S. patent {grant.number} {grant.kind} and all claims">US {grant.number} {grant.kind} ↗</a>
        <span>{grant.issue} &nbsp; Application {grant.application}</span></div>
        <h3>{grant.heading}</h3>
        <p>{grant.claim}</p>{extra}</article>''')
    end="""</div><p class="ver">The two October 2026 grants are continuations of application 19/239,610, which continues the filing that became US 12,367,951. Each grant number links to its claims and inventors. The <a href="https://patents.justia.com/assignee/axiombio-inc">assignee index</a> lists four issued U.S. patents as of 15 December 2026.</p></main></body></html>"""
    return shell.replace('</head>',css+'</head>')+intro+''.join(rows)+end
