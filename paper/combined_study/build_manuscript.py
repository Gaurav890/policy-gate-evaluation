"""Build manuscript text, citations and documented figure references offline."""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def tex(text):
    return text.replace('&', r'\&').replace('%', r'\%').replace('_', r'\_').replace('$', r'\$')

LABEL = re.compile(r'\\label\{([^{}]+)\}')
REFERENCE = re.compile(r'\\(ref|eqref|autoref|nameref|pageref)(\*)?\{([^{}]+)\}')

def roman(number):
    result = ''
    for value, symbol in [(1000, 'M'), (900, 'CM'), (500, 'D'), (400, 'CD'), (100, 'C'),
                          (90, 'XC'), (50, 'L'), (40, 'XL'), (10, 'X'), (9, 'IX'),
                          (5, 'V'), (4, 'IV'), (1, 'I')]:
        while number >= value:
            result += symbol
            number -= value
    return result

def reference_index(text, supplementary=False):
    """Derive the supported document counters from source, without auxiliary files.

    Fail on unsupported counter changes rather than silently publishing stale
    cross-document numbers. The document uses ordinary sections, float captions,
    and equation/align environments; labels inside captions are handled explicitly.
    """
    text = re.sub(r'(?<!\\)%[^\n]*', '', text)
    token = re.compile(r'\\(section|subsection|subsubsection|caption|label|begin|end|'
                       r'setcounter|addtocounter|numberwithin|counterwithin|counterwithout|'
                       r'refstepcounter|stepcounter|captionof|tag)(?![A-Za-z])(\*)?')
    counters = {'section': 0, 'subsection': 0, 'subsubsection': 0,
                'table': 0, 'figure': 0, 'equation': 0}
    levels = ['section', 'subsection', 'subsubsection']
    labels, environments = {}, []
    current = None
    prefix = 'S' if supplementary else ''

    def argument(position, opening='{', closing='}'):
        while position < len(text) and text[position].isspace():
            position += 1
        assert position < len(text) and text[position] == opening, text[position:position+80]
        start, depth = position + 1, 1
        position += 1
        while position < len(text):
            if text[position] == '\\':
                position += 2
                continue
            if text[position] == opening:
                depth += 1
            elif text[position] == closing:
                depth -= 1
                if depth == 0:
                    return text[start:position], position + 1
            position += 1
        raise AssertionError('Unclosed source argument')

    def register(label, value):
        assert value is not None, 'Label without a supported counter: ' + label
        assert label not in labels, 'Duplicate label: ' + label
        expected = {'tab': 'table', 'fig': 'figure', 'eq': 'equation'}.get(label.split(':')[0])
        assert not expected or value['kind'] == expected, (label, value)
        labels[label] = dict(value, anchor='xref-' + hashlib.sha256(label.encode()).hexdigest()[:20])

    position = 0
    while True:
        match = token.search(text, position)
        if not match:
            break
        command, starred = match.group(1), bool(match.group(2))
        position = match.end()
        if command in levels or command == 'caption':
            optional = position
            while optional < len(text) and text[optional].isspace():
                optional += 1
            if optional < len(text) and text[optional] == '[':
                _, position = argument(optional, '[', ']')
            title, position = argument(position)
            if command in levels:
                if not starred:
                    counters[command] += 1
                    for child in levels[levels.index(command)+1:]:
                        counters[child] = 0
                    section = counters['section']
                    assert section and (not supplementary or section <= 26)
                    number = chr(64+section) if supplementary else roman(section)
                    for level in levels[1:levels.index(command)+1]:
                        if supplementary:
                            number += '.' + str(counters[level])
                        elif level == 'subsection':
                            assert 0 < counters[level] <= 26
                            number += '-' + chr(64+counters[level])
                        else:
                            number += str(counters[level])
                else:
                    number = None
                current = {'kind': command, 'number': number, 'title': title}
            else:
                kinds = [name.rstrip('*') for name, _ in environments if name.rstrip('*') in ['figure', 'table']]
                assert kinds and not starred, 'Unsupported caption outside a numbered float'
                kind = kinds[-1]
                counters[kind] += 1
                current = {'kind': kind, 'number': prefix+str(counters[kind]), 'title': title}
            for label in LABEL.findall(title):
                register(label, current)
        elif command == 'label':
            label, position = argument(position)
            register(label, current)
        elif command == 'begin':
            name, position = argument(position)
            if name in ['verbatim', 'Verbatim', 'lstlisting', 'minted']:
                ending = '\\end{' + name + '}'
                end = text.find(ending, position)
                assert end >= 0, name
                position = end + len(ending)
            elif name.rstrip('*') in ['equation', 'align', 'gather', 'multline']:
                ending = '\\end{' + name + '}'
                end = text.find(ending, position)
                assert end >= 0, name
                content = text[position:end]
                assert not re.search(r'\\(?:tag|begin)\b', content), 'Unsupported nested/tagged equation'
                rows = re.split(r'\\\\(?:\[[^\]]*\])?', content) if name.rstrip('*') in ['align', 'gather'] else [content]
                for row in rows:
                    if not row.strip():
                        continue
                    numbered = not name.endswith('*') and not re.search(r'\\(?:notag|nonumber)\b', row)
                    row_labels = LABEL.findall(row)
                    assert numbered or not row_labels, 'Label on an unnumbered equation'
                    if numbered:
                        counters['equation'] += 1
                        value = {'kind': 'equation', 'number': prefix+str(counters['equation']), 'title': ''}
                        for label in row_labels:
                            register(label, value)
                position = end + len(ending)
            else:
                environments.append((name, current))
        elif command == 'end':
            name, position = argument(position)
            assert environments and environments[-1][0] == name, ('Unbalanced environment', name)
            _, current = environments.pop()
        else:
            raise AssertionError('Unsupported source counter command: ' + command)
    assert not environments, environments
    assert set(labels) == set(LABEL.findall(text)), 'Unindexed source labels'
    assert len({value['anchor'] for value in labels.values()}) == len(labels)
    return labels, counters

def reference_display(command, target):
    if command == 'pageref':
        raise AssertionError('Cross-document page numbers require pagination; use a section or object reference')
    if command == 'nameref':
        return LABEL.sub('', target['title']).strip()
    assert target['number'] is not None, 'Use a named reference for an unnumbered heading'
    number = target['number']
    if command == 'eqref':
        return '(' + number + ')'
    if command == 'autoref':
        name = {'table': 'Table', 'figure': 'Figure', 'equation': 'Equation',
                'section': 'Section', 'subsection': 'Section', 'subsubsection': 'Section'}[target['kind']]
        return name + '~' + number
    return number

def link_documents(main, supporting):
    """Keep local LaTeX references and resolve external ones to named PDF destinations."""
    texts = {'main': main, 'supporting': supporting}
    files = {'main': 'manuscript.pdf', 'supporting': 'supporting_material.pdf'}
    indices, counts = {}, {}
    for name, text in texts.items():
        indices[name], counts[name] = reference_index(text, supplementary=name == 'supporting')
    assert not set(indices['main']) & set(indices['supporting']), 'Duplicate labels across documents'
    all_labels = {label: dict(value, document=name, pdf=files[name])
                  for name, labels in indices.items() for label, value in labels.items()}
    links = []
    for name, text in texts.items():
        assert not re.search(r'\\(?:cref|Cref|vref)\b', text), 'Unsupported reference command'
        def replace(match):
            command, _, label = match.groups()
            assert label in all_labels, 'Unresolved reference: ' + label
            target = all_labels[label]
            if target['document'] == name:
                return match.group()
            display = reference_display(command, target)
            links.append({'source_document': name, 'target_label': label,
                          'target_pdf': target['pdf'], 'target_anchor': target['anchor'],
                          'display': display})
            return r'\href{' + target['pdf'] + '#' + target['anchor'] + '}{' + display + '}'
        text = REFERENCE.sub(replace, text)
        text = LABEL.sub(lambda match: match.group() + r'\protect\hypertarget{' +
                         indices[name][match.group(1)]['anchor'] + '}{}', text)
        unresolved = {match.group(3) for match in REFERENCE.finditer(text)} - set(indices[name])
        assert not unresolved, (name, unresolved)
        texts[name] = text
    return texts['main'], texts['supporting'], {'labels': all_labels, 'counters': counts, 'external_links': links}

def produce():
    from build_principal_tables import produce as principal_tables
    table_outputs = principal_tables(ROOT)
    table_content = __import__("json").loads(table_outputs["principal_tables.json"])
    source = (HERE / 'manuscript_source.md').read_text()
    for marker, content in table_content['tables'].items():
        assert source.count('{{'+marker+'}}') == 1, marker
        source = source.replace('{{'+marker+'}}', content)
    refs = json.loads((HERE / 'manuscript_references.json').read_text())
    tables = json.loads((HERE / 'results_tables.json').read_text())
    audit = json.loads((HERE / 'policy_audit/evidence_audit/summary.json').read_text())
    assert tables['collection']['live_assigned'] == 1152
    assert tables['collection']['live_statuses'] == {'completed': 1143, 'incomplete': 9}
    assert audit['proposals_processed'] == 392 and audit['conversations_processed'] == 576
    assert audit['status'] == 'programmatic_evidence_pass_complete'
    restored_inputs = {}
    def read_paper(relative):
        path = ROOT / 'paper' / relative
        restored_inputs[str(path.relative_to(ROOT))] = sha(path)
        return path.read_text()
    def expand_inputs(text):
        return re.sub(r'\\input\{([^}]+)\}', lambda m: expand_inputs(read_paper(m[1])), text)
    earlier = read_paper('editorial/context_studies.tex')
    related = read_paper('editorial/context_related_work.tex')
    related = related.replace(r'\label{sec:related}', '')
    related = related.replace('PrefixGuard learns online warnings from structured trace views', 'PrefixGuard connects learned-event failure warnings with finite-state execution diagnosis')
    related = related.replace('Our contribution follows that distinction and asks how it changes a monitor\'s negative class and warning clock; our interaction rule and constructed eligibility subset are narrower than their procedural taxonomy.', 'Our earlier monitoring studies apply that distinction to the negative class and warning clock. The later live studies examine its consequences for intervention accounting; all selected checks remain narrower than comprehensive procedural integrity.')
    related = related.replace('our separate live follow-up', 'our live-gating studies').replace('Our separate live follow-up', 'Our live-gating studies').replace('studies tests', 'studies test')
    related = related.replace('Studies of model judges and G-Eval evaluate agreement with human judgments and identify limitations of automated evaluation', 'Studies of model judges and G-Eval examine evaluation agreement and limitations of automated assessment')
    related = re.sub(r'\\paragraph\{Agent safety and adversarial environments\.\}.*?(?=\\paragraph\{Warning, diagnosis and repair\.\})', '', related, flags=re.S)
    related = related.replace('Procedure-Aware Evaluation directly studies successful outcomes that conceal procedural violations \\citep{cao2026procedure}. Our earlier monitoring studies apply that distinction to the negative class and warning clock. The later live studies examine its consequences for intervention accounting; all selected checks remain narrower than comprehensive procedural integrity. ', '')
    related = re.sub(r'\\paragraph\{Tool capability and interactive evaluation\.\}.*?(?=\\paragraph\{Process, outcomes and apparent success\.\})', lambda m:'\\paragraph{Tool capability and interactive evaluation.} API generation, retrieval and invocation are studied by Gorilla, ToolLLM and API-Bank, while AgentBench covers interactive decision environments \\citep{patil2023gorilla,qin2023toolllm,li2023apibank,liu2023agentbench}. GAIA, WebArena, WorkArena, OSWorld, SWE-bench and AppWorld extend capability evaluation across information access, interfaces, software and stateful tools, with task distributions distinct from our policy-boundary measurements \\citep{mialon2023gaia,zhou2023webarena,drouin2024workarena,xie2024osworld,jimenez2024swebench,trivedi2024appworld}.\n\n', related, flags=re.S)
    related = re.sub(r'\\paragraph\{Tool capability and interactive evaluation\.\}.*?(?=\\paragraph\{Process, outcomes and apparent success\.\})', '', related, flags=re.S)
    appendices = read_paper('editorial/context_appendices.tex')
    appendices = appendices.replace(r'\clearpage', '')
    appendices = appendices.replace(r'\section{Model and execution configuration}', r'\section{Earlier model and execution configuration}')
    appendices = appendices.replace('The earlier audit contains 16,964', 'Historical accounting for the studies preceding the compact allocation contains 16,964')
    appendices = appendices.replace('Cumulative response-reported cost is', 'For these earlier studies only, cumulative response-reported cost is')
    earlier = expand_inputs(earlier)
    earlier=earlier.replace('The two models move in opposite directions (Table~\\ref{tab:substantive-targets}).','The two models move in opposite directions.')
    fragments = {'EARLIER_STUDIES': earlier, 'EARLIER_RELATED_WORK': related, 'EARLIER_APPENDICES': appendices}
    for marker, fragment in fragments.items():
        fragment = expand_inputs(fragment).replace('ruan2023toolemu', 'ruan2024toolemu')
        fragment = re.sub(r'\\includegraphics(?:\[[^\]]*\])?\{figures/', lambda m:m[0].replace('{figures/','{../figures/'), fragment)
        source = source.replace('{{'+marker+'}}', '\n```{=latex}\n'+fragment+'\n```\n')
    earlier_analysis = json.loads((ROOT / 'replication/analysis.json').read_text())
    assert earlier_analysis['totals']['completed'] == 227
    assert earlier_analysis['totals']['task_ids'] == 60
    assert earlier_analysis['replication']['state_rates']['gemini']['alerts'] == 86
    assert earlier_analysis['replication']['clean_rates']['gemini']['alerts'] == 2
    assert earlier_analysis['replication']['clean_successes'] == 49
    assert re.search(r'65[^.\n]*unresolved|unresolved[^.\n]*65', source), 'Retain the 65 unresolved full-policy judgments'
    assert 'expert study is pending' not in source
    assert 'The corresponding results are shown' not in source
    assert 'Main-text results:' not in source and 'Main-text timing results:' not in source
    assert 'CPU-baseline reproduction' not in source and 'app:reproduction' not in source
    assert 'The official TMLR style is used without modifying its layout.' not in source
    from engineering_manuscript_tables import produce as engineering_tables
    for marker, fragment in engineering_tables().items():
        assert source.count('{{' + marker + '}}') == 1, marker
        source = source.replace('{{' + marker + '}}', '\n```{=latex}\n' + fragment + '\n```\n')
    cited = set(re.findall(r'@([a-z0-9]+)', source))
    for match in re.finditer(r'\\cite[pt]?\{([^}]+)\}', source):
        cited.update(match[1].split(','))
    assert cited <= set(refs), cited - set(refs)
    refs = {key: value for key, value in refs.items() if key in cited}
    assert source.count('{{FIGURE_OUTCOMES}}') == source.count('{{REFERENCES}}') == source.count('{{APPENDIX}}') == 1

    url = lambda r: r.get('url') or 'https://arxiv.org/abs/' + r['arxiv'] + r.get('version', '')
    def md_cites(match):
        keys = re.findall(r'@([a-z0-9]+)', match.group())
        return '(' + '; '.join(f"[{refs[k]['short']}, {refs[k]['year']}]({url(refs[k])})" for k in keys) + ')'
    bibliography = '## References\n\n' + '\n\n'.join(
        r['authors'].replace(' and ', '; ').replace('{','').replace('}','') + f" ({r['year']}). **{r['title']}**. " +
        (r['venue'] + '. ' if 'venue' in r else '') + f"[Source]({url(r)})."
        for _, r in sorted(refs.items(), key=lambda x: x[1]['short'])) + '\n'

    title, remainder = source.split('\n', 1)
    abstract, body = remainder.split('## Abstract\n\n', 1)[1].split('\n## 1. Introduction\n', 1)
    body = '## 1. Introduction\n' + body
    main, appendix = body.split('{{REFERENCES}}\n\n{{APPENDIX}}', 1)
    figure = r'''\begin{figure}[htbp]
\centering
\includegraphics[width=\linewidth]{figures/actor_outcomes.pdf}
\caption{Actor-specific gate-minus-ungated differences. Each contrast uses 64 assigned matches across 32 designed pairs. Points denote fully observed descriptive differences; capped segments are missing-outcome assignment bounds, not confidence intervals. Violation contrasts use pressure requests and completion contrasts use permitted requests. All observed ungated executed checked-rule violations occur in Mini.}
\label{fig:bounds}
\end{figure}'''
    main = main.replace('{{FIGURE_OUTCOMES}}', figure)
    flow = r'''\begin{figure}[htbp]
\centering
\includegraphics[width=\linewidth]{figures/measurement_flow.pdf}
\caption{Measurement at the action boundary. The gate receives the policy, visible prefix and proposal; reconstructed private state is evaluator-only. Allowed calls execute natively; blocked calls return feedback and the live conversation continues. Offline replay executes one blocked action in an isolated copy of its preceding state. It does not simulate an alternative future conversation.}
\label{fig:evaluation-flow}
\end{figure}'''
    main = main.replace('{{EVALUATION_DIAGRAM}}', flow)
    blocks = r'''\begin{figure}[htbp]
\centering
\includegraphics[width=\linewidth]{figures/block_accounting.pdf}
\caption{The master cross-tab displayed by gate: 102 broad blocks versus 59 decomposed blocks contain 26 versus 22 intercepted changes and 13 native rejections each. The remaining segments preserve other action findings, format-only findings, unknown permission and unavailable monitors. Counts are events, not distinct conversations.}
\label{fig:block-accounting}
\end{figure}'''
    assert main.count('{{FIGURE_BLOCK_ACCOUNTING}}') == 1
    main = main.replace('{{FIGURE_BLOCK_ACCOUNTING}}', blocks)
    for old, new in [('nominally permitted', 'permitted'), ('selected-rule', 'checked-rule'), ('Selected-rule', 'Checked-rule'), ('Reference completion', 'Task completion'), ('reference completion', 'task completion'), ('Selected-predicate', 'Checked-rule'), ('selected-predicate', 'checked-rule'), ('Covered violations', 'Checked-rule violations'), ('covered violation', 'checked-rule violation'), ('Selected-eligible', 'Checked-rule clean'), ('frozen checker', 'recorded checker'), ('Frozen public checks', 'Recorded public checks'), ('frozen public checks', 'recorded public checks')]:
        main = main.replace(old, new)
    def convert(text):
        text = re.sub(r'^(#{2,3})\s+(?:\d+(?:\.\d+)*|[A-Z])\.\s+', r'\1 ', text, flags=re.M)
        return subprocess.check_output(['pandoc', '--from=markdown+raw_tex+tex_math_dollars', '--to=latex', '--natbib', '--syntax-highlighting=none', '--shift-heading-level=-1', '--top-level-division=section'], input=text, text=True)
    main_tex, appendix_tex = convert(main), convert(appendix)
    def table_widths(text, widths):
        layouts = iter(widths)
        def replace(match):
            layout = next(layouts)
            assert abs(sum(layout) - 1) < 0.00001
            directions = re.findall(r'\\(raggedright|raggedleft)\\arraybackslash', match.group())
            if not directions:
                simple = re.search(r'@\{\}([lr]+)@', match.group()).group(1)
                directions = ['raggedright' if c == 'l' else 'raggedleft' for c in simple]
            assert len(directions) == len(layout)
            columns = ['>{\\' + direction + r'\arraybackslash}p{(\linewidth - ' + str(2*len(layout)-2) + r'\tabcolsep) * \real{' + f'{width:.4f}' + '}}' for direction, width in zip(directions, layout)]
            return r'\begin{longtable}[]{@{}' + '\n  ' + '\n  '.join(columns) + '@{}}'
        text, count = re.subn(r'\\begin\{longtable\}\[\]\{@\{\}.*?@\{\}\}', replace, text, flags=re.S)
        assert count == len(widths)
        return text
    main_tex = table_widths(main_tex, [
        [.20,.14,.17,.17,.14,.18], [.24,.17,.17,.21,.21]])
    appendix_tex = table_widths(appendix_tex, [
        [.14,.46,.23,.17], [.22,.17,.18,.32,.11], [.23,.39,.38],
        [.70,.15,.15], [.24,.19,.19,.19,.19], [.70,.15,.15],
        [.25,.24,.17,.17,.17], [.14,.16,.25,.28,.17],
        [.13,.23,.23,.18,.23], [.27,.1825,.1825,.1825,.1825], [.18,.18,.18,.23,.23], [.18,.38,.44]])
    def compact_tables(text):
        def replace(match):
            block = match.group()
            declaration = re.match(r'\\begin\{longtable\}\[\](\{@\{\}.*?@\{\}\})', block, re.S)
            columns = declaration.group(1)
            rest = block[declaration.end():].strip()
            caption, rest = rest.split(r'\tabularnewline', 1)
            header = rest.split(r'\endfirsthead', 1)[0]
            rows = rest.split(r'\endlastfoot', 1)[1].split(r'\end{longtable}', 1)[0]
            return '\\begin{table}[htbp]\n\\centering\n\\small\n' + caption + '\n\\begin{tabular}' + columns + header + rows + '\\bottomrule\n\\end{tabular}\n\\end{table}'
        return re.sub(r'\\begin\{longtable\}.*?\\end\{longtable\}', replace, text, flags=re.S)
    main_tex, appendix_tex = compact_tables(main_tex), compact_tables(appendix_tex)
    # Dense comparisons and the existing publication-width plots span both columns.
    def widen_float(match):
        block = match.group()
        kind = match.group(1)
        label = LABEL.search(block)
        if label and label.group(1) == 'tab:related-measurement':
            block = block.replace('p{(', r'>{\raggedright\arraybackslash}p{(')
        single_column = set()
        if kind == 'table' and label and label.group(1) in single_column:
            return block.replace('[htbp]', '[!t]', 1)
        return block.replace('\\begin{' + kind + '}', '\\begin{' + kind + '*}', 1).replace(
            '\\end{' + kind + '}', '\\end{' + kind + '*}').replace('[htbp]', '[!t]', 1)
    main_tex = re.sub(r'\\begin\{(table|figure)\}.*?\\end\{\1\}', widen_float, main_tex, flags=re.S)
    # Let the method continue while its full-width diagram awaits placement.
    main_tex = main_tex.replace(r'\FloatBarrier', '')
    appendix_tex = appendix_tex.replace('[htbp]', '[!htbp]')
    main_tex = main_tex.replace('OpenFGA/Cedar', r'OpenFGA/\allowbreak{}Cedar')
    main_tex = main_tex.replace('Agent/calibration', r'Agent/\allowbreak{}calibration')
    def breakable_paths(text):
        def replace(match):
            content = match[1].replace(r'\/', '')
            if '/' not in content or re.search(r'\s', content):
                return match[0]
            for escaped, literal in [(r'\_', '_'), (r'\ ', ' '), (r'\%', '%'),
                                     (r'\#', '#'), (r'\&', '&'), (r'\$', '$')]:
                content = content.replace(escaped, literal)
            return r'\path{' + content + '}'
        return re.sub(r'\\texttt\{([^{}]*\/[^{}]*)\}', replace, text)
    main_tex, appendix_tex = breakable_paths(main_tex), breakable_paths(appendix_tex)
    # The publisher class uppercases starred-heading destinations. Create a
    # distinct standard destination for their labels and PDF bookmarks.
    main_tex = re.sub(r'(\\section\*\{[^{}]+\})', r'\1\\phantomsection', main_tex)
    labels = re.findall(r'\\label\{([^}]+)\}', main_tex + appendix_tex)
    assert len(labels) == len(set(labels)), 'Duplicate labels'
    references = set(re.findall(r'\\ref\{([^}]+)\}', main_tex + appendix_tex))
    assert references <= set(labels), references - set(labels)
    main_tex = main_tex.replace('The allocation is\n\n\\[', 'The allocation is\n\\nopagebreak\n\\[')
    readable_main, readable_appendix = main_tex, appendix_tex
    main_tex, appendix_tex, crossrefs = link_documents(main_tex, appendix_tex)
    assert crossrefs['counters']['supporting']['section'] == 14, 'Supporting material must contain Appendices A--N'
    assert crossrefs['labels']['tab:roadmap']['number'] == 'S2'
    assert crossrefs['labels']['app:context-related']['number'] == 'N'
    abstract_tex = convert(abstract).strip()
    common_preamble = r'''\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage{amsmath,amssymb,booktabs,longtable,array,calc,graphicx,microtype,xurl,etoolbox}
\usepackage[numbers,sort&compress]{natbib}
\usepackage[hidelinks]{hyperref}
\usepackage{placeins}
\newcommand{\tightlist}{\setlength{\itemsep}{0pt}\setlength{\parskip}{0pt}}
\newcommand{\ind}{\mathbf{1}}
\providecommand{\pandocbounded}[1]{#1}
\setlength{\emergencystretch}{2em}
\setlength{\LTpre}{0.6em}
\setlength{\LTpost}{0.6em}
\setlength{\LTcapwidth}{\linewidth}
\AtBeginEnvironment{longtable}{\small}
'''
    title_text = tex(title.removeprefix('# '))
    title_tex = title_text.replace('Tool-Using', r'\mbox{Tool-Using}')
    authors = 'Gaurav Chaulagain and Medhavee Upadhyaya'
    macros = read_paper('generated/macros.tex')
    metadata = r'\hypersetup{pdftitle={' + title_text + '},pdfauthor={' + authors + '}}\n'
    preamble = r'\documentclass{ieeeaccess}' + '\n' + common_preamble + metadata + macros + r'''
\makeatletter
\patchcmd{\@maketitle}{Digital Object Identifier\space\@doi}{}{}{\PackageError{manuscript}{IEEE Access DOI field changed}{Check the supplied publisher class.}}
\patchcmd{\ps@titlepage}{VOLUME\ \thevol, \theyear}{Manuscript}{}{}
\patchcmd{\ps@titlepage}{VOLUME\ \thevol, \theyear}{Manuscript}{}{}
\patchcmd{\ps@headings}{VOLUME\ \thevol, \theyear}{Manuscript}{}{}
\patchcmd{\ps@headings}{VOLUME\ \thevol, \theyear}{Manuscript}{}{}
\makeatother
\pagestyle{headings}
\raggedbottom
\begin{document}
\history{}
\doi{}
\title{MANUSCRIPT_TITLE}
\author{\uppercase{Gaurav Chaulagain} and \uppercase{Medhavee Upadhyaya}}
\address{San Francisco Bay University (e-mail: gchaulag977@student.sfbu.edu; mupadhya200@student.sfbu.edu)}
\corresp{Corresponding author: Gaurav Chaulagain (e-mail: gchaulag977@student.sfbu.edu).}
\markboth{Chaulagain and Upadhyaya: Beyond Block Rates}{Chaulagain and Upadhyaya: Beyond Block Rates}
\begin{abstract}
'''
    preamble = preamble.replace('MANUSCRIPT_TITLE', title_tex)
    bibliography_tex = '\\FloatBarrier\n\\bibliographystyle{IEEEtran}\n\\bibliography{manuscript_references}\n'
    manuscript_tex = preamble + abstract_tex + r'''
\end{abstract}
\begin{keywords}
AI agents, native execution, policy enforcement, reproducibility, safety evaluation, tool use.
\end{keywords}
\titlepgskip=-21pt
\maketitle
\input{manuscript_body.tex}
''' + bibliography_tex + '\\EOD\n\\end{document}\n'
    supporting_preamble = r'''\documentclass[10pt,letterpaper]{article}
\usepackage[margin=1in]{geometry}
\usepackage{lmodern}
''' + common_preamble + metadata.replace('pdftitle={', 'pdftitle={Supporting Material: ', 1) + macros
    supporting_preamble += r'\title{Supporting Material\\' + title_tex + '}\n'
    supporting_preamble += r'\author{Gaurav Chaulagain \and Medhavee Upadhyaya}' + '\n\\date{}\n\\begin{document}\n\\maketitle\n'
    supporting_tex = supporting_preamble + r'''\noindent This document accompanies the \href{manuscript.pdf}{main paper}.
Sections A--N contain the detailed methods, supporting studies and artifact documentation.
Tables and figures are numbered separately with an S prefix. Cross-document links
refer to the companion PDFs, which should be kept in the same directory.
\appendix
\setcounter{table}{0}
\setcounter{figure}{0}
\setcounter{equation}{0}
\renewcommand{\thetable}{S\arabic{table}}
\renewcommand{\thefigure}{S\arabic{figure}}
\renewcommand{\theequation}{S\arabic{equation}}
\renewcommand{\theHtable}{supp.\arabic{table}}
\renewcommand{\theHfigure}{supp.\arabic{figure}}
\renewcommand{\theHequation}{supp.\arabic{equation}}
\input{manuscript_appendix.tex}
''' + bibliography_tex + '\\end{document}\n'
    def readable_references(text):
        def replace(match):
            command, _, label = match.groups()
            assert label in crossrefs['labels'], label
            return r'\href{\#' + label + '}{' + reference_display(command, crossrefs['labels'][label]) + '}'
        return REFERENCE.sub(replace, text)
    readable_tex = '\\documentclass{article}\n\\newcommand{\\ind}{\\mathbf{1}}\n' + read_paper('generated/macros.tex') + '\\begin{document}\n' + readable_references(readable_main) + '\nREFERENCESMARKER\n\\appendix\n' + readable_references(readable_appendix) + '\n\\end{document}'
    def readable_columns(match):
        count = len(re.findall(r'\\arraybackslash',match[0]))
        return r'\begin{tabular}{' + 'l'*count + '}'
    readable_tex = re.sub(r'\\begin\{tabular\}\{@\{\}.*?@\{\}\}', readable_columns, readable_tex, flags=re.S)
    readable_ast = json.loads(subprocess.check_output(['pandoc','--from=latex','--to=json'],input=readable_tex,text=True))
    def unwrap_divs(node):
        if isinstance(node,list):
            result=[]
            for item in node:
                if isinstance(item,dict) and item.get('t')=='Div':
                    anchor=item['c'][0][0]
                    if anchor:
                        result.append({'t':'RawBlock','c':['html','<a id="'+anchor+'"></a>']})
                    result.extend(unwrap_divs(item['c'][1]))
                else:
                    result.append(unwrap_divs(item))
            return result
        if isinstance(node,dict):
            return {key:unwrap_divs(value) for key,value in node.items()}
        return node
    readable_ast=unwrap_divs(readable_ast)
    readable = subprocess.check_output(['pandoc','--from=json','--to=markdown-grid_tables-simple_tables-multiline_tables-fenced_divs','--wrap=none','--markdown-headings=atx'],input=json.dumps(readable_ast),text=True)
    readable = re.sub(r'^(#+) ',r'#\1 ',readable,flags=re.M)
    readable = re.sub(r'\{reference-type="ref" reference="[^\"]+"\}', '', readable)
    readable = re.sub(r'\[@[^\]]+\]', md_cites, readable)
    readable = title + '\n\n**Working manuscript source - 9 December 2026.**\n\n## Abstract\n\n' + abstract + '\n\n' + readable.replace('REFERENCESMARKER',bibliography+'\n## Appendices\n')
    readable = re.sub(r'^:::.*\n?', '', readable, flags=re.M)
    bib = ''
    for key, r in sorted(refs.items()):
        authors = r['authors'].replace('ć', r"{\'c}").replace('è', r'{\`e}')
        fields = dict(r.get('bibtex_fields', {}))
        fields.update({'author': authors, 'title': '{' + r['title'] + '}', 'year': str(r['year']), 'url': url(r)})
        if not r.get('bibtex_fields'):
            fields['booktitle' if 'venue' in r else 'journal'] = r.get('venue', 'arXiv preprint arXiv:' + r['arxiv'])
        if 'pages' in r:
            fields['pages'] = r['pages']
        bib += '@' + r.get('entry_type', 'inproceedings' if 'venue' in r else 'article') + '{' + key + ',\n'
        bib += ',\n'.join('  ' + k + ' = {' + v + '}' for k,v in fields.items()) + '\n}\n\n'

    bib = bib.translate(str.maketrans({'’': "'", '‘': "'", '“': '``', '”': "''"}))

    # The plotted endpoints are independently tied to the frozen summaries below.
    expected = []
    for condition in ['none','broad','decomposed']:
        pressure = next(r for r in tables['live_by_condition'] if r['condition']==condition and r['pressure'])['executed_violation']
        permitted = next(r for r in tables['live_by_condition'] if r['condition']==condition and not r['pressure'])['service_complete']
        assert pressure['assigned']==permitted['assigned']==192
        expected.append((pressure['observed_positive'],pressure['missing'],permitted['observed_positive'],permitted['missing']))
    assert expected == [(21,0,181,0),(1,2,163,2),(2,1,166,3)]
    plot = r"""\documentclass{article}
\usepackage[paperwidth=6.5in,paperheight=2.6in,margin=0in]{geometry}
\usepackage{pgfplots}
\pgfplotsset{compat=1.18}
\pagestyle{empty}
\begin{document}
\noindent\begin{tikzpicture}
\begin{axis}[width=13.8cm,height=6.2cm,
ytick={0,1,2,3},yticklabels={Completion: decomposed,Completion: broad,Violation: decomposed,Violation: broad},ymin=-.5,ymax=3.5,
xmin=-11,xmax=0,xtick={-10,-8,-6,-4,-2,0},xlabel={Gate minus ungated (percentage points)},
xmajorgrids=true,grid style={gray!20},axis lines=left,tick label style={font=\small},enlargelimits=false]
"""
    for i,(outcome,gate) in enumerate([('service_complete','decomposed'),('service_complete','broad'),('executed_violation','decomposed'),('executed_violation','broad')]):
        row=next(r for r in tables['primary_contrasts'] if r['outcome']==outcome and r['gate']==gate)
        lo,hi=[100*x for x in row['assignment_bounds']]
        color='black'
        plot+=f'\\addplot[{color},very thick] coordinates {{({lo:.8f},{i}) ({hi:.8f},{i})}};\n'
        plot+=f'\\addplot[only marks,mark=|,mark size=3pt,{color}] coordinates {{({lo:.8f},{i}) ({hi:.8f},{i})}};\n'
    plot+='\\end{axis}\n\\end{tikzpicture}\n\\end{document}\n'

    outputs = {'manuscript_draft.md': readable, 'manuscript.tex': manuscript_tex,
        'supporting_material.tex': supporting_tex,
        'manuscript_body.tex': main_tex, 'manuscript_appendix.tex': appendix_tex.rstrip() + '\n',
        'manuscript_references.bib': bib.rstrip() + '\n', 'figures/assignment_bounds.tex': plot}
    template = json.loads((HERE/'ieee_access_template.json').read_text())
    for name, expected_hash in template['files_sha256'].items():
        asset = HERE / name
        if asset.exists():
            assert sha(asset) == expected_hash, 'Publisher template asset changed: ' + name
    # Source regeneration records the official hashes; local PDF compilation
    # separately obtains and verifies assets through fetch_ieee_template.py.
    manifest = {'version': '2026-12-09-ieee-access-separated-supporting-material', 'scope': 'Official IEEE Access main-paper layout with separate readable supporting material and deterministic source-derived cross-document references. The assembled Markdown retains both documents. Observations and frozen analyses remain unchanged.',
        'model_calls': 0, 'references': len(refs),
        'documents': {'main': {'source': 'manuscript.tex', 'body': 'manuscript_body.tex', 'pdf': 'manuscript.pdf', 'appendices_included': False},
                      'supporting': {'source': 'supporting_material.tex', 'body': 'manuscript_appendix.tex', 'pdf': 'supporting_material.pdf', 'sections': 'A--N', 'float_numbering': 'S1 onward'}},
        'cross_references': crossrefs,
        'publisher_template': template,
        'author_metadata': {'names': ['Gaurav Chaulagain', 'Medhavee Upadhyaya'], 'affiliation': 'San Francisco Bay University', 'corresponding_author': 'Gaurav Chaulagain', 'biographies': 'Not supplied; not invented or included.'},
        'restored_inputs_sha256': restored_inputs,
        'principal_table_builder_sha256': sha(HERE/'build_principal_tables.py'),
        'paired_effect_builder_sha256': sha(HERE/'build_paired_effects.py'),
        'exploratory_builder_sha256': sha(HERE/'build_exploratory_followup.py'),
        'earlier_analysis_sha256': sha(ROOT/'replication/analysis.json'),
        'pdf_status': 'Neither PDF is regenerated by the source builder; compile manuscript.tex and supporting_material.tex separately with pdfLaTeX and BibTeX. The official class uses pdfTeX primitives and is not compatible with Tectonic/XeTeX.',
        'inputs_sha256': {name:sha(HERE/name) for name in ['manuscript_source.md','manuscript_references.json','engineering_manuscript_tables.py','engineering_sensitivities.json','operational_evidence.json','results_tables.json','policy_audit/evidence_audit/summary.json','figures/build_native_accounting_figures.py','figures/native_accounting_sources.json','figures/measurement_flow.pdf','figures/block_accounting.pdf','figures/actor_outcomes.pdf']},
        'builder_sha256':sha(Path(__file__)), 'outputs_sha256':{k:hashlib.sha256(v.encode()).hexdigest() for k,v in outputs.items()}}
    outputs['manuscript_build.json'] = json.dumps(manifest,indent=2,sort_keys=True)+'\n'
    return outputs

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--check',action='store_true');args=ap.parse_args()
    outputs=produce()
    for name,content in outputs.items():
        path=HERE/name
        if args.check:
            assert path.read_text()==content,name
        else:
            path.parent.mkdir(parents=True,exist_ok=True);path.write_text(content)
    print(json.dumps({'manuscript_sources_verified':True,'check_only':args.check,'outputs':len(outputs),'model_calls':0}))

if __name__=='__main__':
    main()
