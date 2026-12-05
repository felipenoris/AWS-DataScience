"""Builds the A4 schedule report as HTML; Chrome headless prints it to PDF."""

import datetime as dt
from pathlib import Path

OUT = Path(__file__).parent / "out" / "report.html"
OUT.parent.mkdir(exist_ok=True)

# The revision the data was read at, and the source it was read from.
GENERATED = "04/12/2026, 19:00 BRT"
BRANCH = "claude/review-calendar-0862ec"
PR = "#472"
COMMIT = "ae05f216"

# Border and fill of each kind of entry; "cond" is a sitting that runs only if its condition holds.
HUE = {
    "sandbox": ("#2a78d6", "rgba(42,120,214,.13)"),
    "warehouse": ("#eb6834", "rgba(235,104,52,.14)"),
    "release": ("#1baf7a", "rgba(27,175,122,.16)"),
    "cond": ("#1baf7a", "rgba(27,175,122,.06)"),
    "none": ("#9a9893", "rgba(154,152,147,.17)"),
    "deadline": ("#c0392b", "rgba(192,57,43,.08)"),
    "done": ("#cfcdc6", "rgba(154,152,147,.07)"),
}

WEEKDAYS = ("Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom")

# Whose hand a step is: the user's, Claude's, or a write Claude runs on the user's word naming it.
YOU = '<span class="who">você</span>'
CLA = '<span class="who">Claude</span>'
CLZ = '<span class="who">Claude⚡</span>'


def day(iso):
    return dt.date.fromisoformat(iso)


def dm(date):
    return f"{date.day:02d}/{date.month:02d}"


def wd(date):
    return WEEKDAYS[date.weekday()]


def chips(stages):
    return "".join(f'<span class="chip">{s}</span>' for s in stages)


def dur(text):
    """A step's estimated duration, from promotion.md N.12.1."""
    return f'<span class="dur">≈ {text}</span>'


def cmd(text):
    """A command that may wrap at its spaces and after each comma, never inside a token."""

    def token(word):
        return ",<wbr>".join(f'<span class="nw">{x}</span>' for x in word.split(","))

    return '<code class="cmd">' + " ".join(token(w) for w in text.split(" ")) + "</code>"


def bullets(items):
    return "<ul>" + "".join(f"<li>{x}</li>" for x in items) + "</ul>"


def ordered(items):
    return "<ol>" + "".join(f"<li>{x}</li>" for x in items) + "</ol>"


def foot(p, n):
    return (
        f'<div class="footer"><span>Cronograma do plano · gerado em {GENERATED}, do branch '
        f"<code>{BRANCH}</code> (PR {PR}, ainda não mesclado) em <code>{COMMIT}</code></span>"
        f"<span>{p}/{n}</span></div>"
    )


# ---------------------------------------------------------------- page 1: the month
TODAY = day("2026-12-04")
CAL_FIRST = day("2026-11-30")  # a Monday
CAL_WEEKS = 4
CAL_EVENTS = [
    # first day, last day, kind, title, line, stages, estimated hours ("" for a deadline or a sitting that ran)
    (
        "2026-12-01",
        "2026-12-01",
        "done",
        "Sem ambiente",
        "o 8.1 a 8.3 e o xix do Stage 21",
        ["21"],
        "",
    ),
    (
        "2026-12-03",
        "2026-12-04",
        "done",
        "R3",
        "<code>app-genai</code> <code>v0.1.1</code> e <code>app-etl</code> <code>v0.7.1</code>; backups à mão",
        ["17"],
        "",
    ),
    (
        "2026-12-04",
        "2026-12-04",
        "done",
        "Pass 8 do Stage 21",
        "e, sem ambiente, os applies do 10.7, do 9.8, do xiv e do 10.2 do 6f",
        ["21", "17", "19", "6f"],
        "",
    ),
    (
        "2026-12-05",
        "2026-12-05",
        "none",
        "Sem ambiente",
        "o saldo do trial, os tars, o 8.15",
        ["5b", "17", "21"],
        "45 min",
    ),
    (
        "2026-12-05",
        "2026-12-05",
        "sandbox",
        "SB2",
        "o xiv; os passes 9 dos Stages 20 e 21; o §U; o 10.7 e o 9.8",
        ["19", "20", "21", "6h", "17"],
        "5,5 h",
    ),
    (
        "2026-12-06",
        "2026-12-06",
        "release",
        "R4",
        "<code>app-genai</code> e <code>app-ml</code> <code>v0.2.0</code>; a imagem da casa; um backup à mão",
        ["17", "9"],
        "5,5 h",
    ),
    (
        "2026-12-07",
        "2026-12-07",
        "sandbox",
        "SB1",
        "o pass 4; o 6.4; o 2.8 e o restante do 6d; o delete do <code>test-experimentation</code>",
        ["17", "6e", "6d", "6f"],
        "6 h",
    ),
    (
        "2026-12-07",
        "2026-12-10",
        "none",
        "Escrita, 07 a 10/12",
        "o 10.11 e o 9.8",
        ["17", "6d"],
        "10 h",
    ),
    (
        "2026-12-11",
        "2026-12-11",
        "sandbox",
        "SB3",
        "o loop do 10.11 com o harness do 10.8; o pipeline de ML do 9.8",
        ["17"],
        "5 h",
    ),
    (
        "2026-12-12",
        "2026-12-12",
        "release",
        "R5",
        "<code>app-genai</code> e <code>app-ml</code> <code>v0.3.0</code>; um backup à mão",
        ["17"],
        "5,5 h",
    ),
    (
        "2026-12-13",
        "2026-12-13",
        "none",
        "Sem ambiente",
        "o pass 8 do Stage 17; os stages com tudo feito fecham",
        ["17"],
        "3 h",
    ),
    (
        "2026-12-15",
        "2026-12-15",
        "none",
        "Sem ambiente",
        "a wheel do dbt 1.12 no PyPI; a leitura quinzenal dos upstreams",
        ["20"],
        "1 h",
    ),
    (
        "2026-12-16",
        "2026-12-17",
        "cond",
        "dbt 1.12, se houver wheel",
        "o loop no <code>app-dbt-dev</code> e o release, à sua escolha",
        ["20"],
        "6 h",
    ),
    (
        "2026-12-18",
        "2026-12-18",
        "deadline",
        "Fim do suporte crítico do dbt Core 1.11",
        "",
        ["20"],
        "",
    ),
    (
        "2026-12-19",
        "2026-12-19",
        "deadline",
        "Fim do free trial do Redshift no Sandbox",
        "",
        ["5b", "6h", "19", "21"],
        "",
    ),
    (
        "2026-12-21",
        "2026-12-21",
        "warehouse",
        "O warehouse depois do trial",
        "uma hora sem query, depois uma query em <code>lab</code>",
        ["5b", "6h"],
        "2 h",
    ),
    (
        "2026-12-23",
        "2026-12-23",
        "none",
        "Sem ambiente",
        "o Cost Explorer de 20 a 22/12",
        ["5b", "6h"],
        "30 min",
    ),
]


def event(kind, title, line, stages, hours, first):
    border, fill = HUE[kind]
    body = f'<div class="el">{line}</div>' if line and first else ""
    took = f'<span class="eh">≈ {hours}</span>' if hours and first else ""
    # A short title shares its line with the duration; a long one leaves it to the chips' line.
    head, foot = (took, "") if len(title) <= 4 else ("", took)
    return (
        f'<div class="ev k-{kind}" style="border-left-color:{border};background:{fill}">'
        f'<div class="et">{head}{title}</div>{body}<div class="ec">{foot}{chips(stages)}</div></div>'
    )


def month():
    out = ['<table class="month"><thead><tr>']
    out.extend(f"<th>{name}</th>" for name in WEEKDAYS)
    out.append("</tr></thead><tbody>")
    for week in range(CAL_WEEKS):
        out.append("<tr>")
        for offset in range(7):
            date = CAL_FIRST + dt.timedelta(days=7 * week + offset)
            cls = "today" if date == TODAY else ("past" if date < TODAY else "")
            label = dm(date) + (' <span class="hoje">hoje</span>' if date == TODAY else "")
            cell = [f'<td class="{cls}"><div class="dn">{label}</div>']
            for first, last, kind, title, line, stages, hours in CAL_EVENTS:
                if day(first) <= date <= day(last):
                    cell.append(event(kind, title, line, stages, hours, date == day(first)))
            cell.append("</td>")
            out.append("".join(cell))
        out.append("</tr>")
    out.append("</tbody></table>")
    return "".join(out)


LEGEND = (
    '<div class="legend">'
    + "".join(
        f'<span><span class="sw k-{k}" style="background:{HUE[k][1]};border-left-color:{HUE[k][0]}">'
        f"</span>{t}</span>"
        for k, t in [
            ("sandbox", "Sandbox: hub + grupos"),
            ("release", "Release: hub + GitLab + egress dos alvos"),
            ("cond", "Condicional"),
            ("warehouse", "Warehouse: hub + Sandbox com <code>redshift</code>"),
            ("none", "Sem ambiente: custo zero"),
            ("deadline", "Prazo"),
            ("done", "Feito"),
        ]
    )
    + '<span><span class="eh">≈ 5 h</span> a duração estimada</span>'
    + '<span><span class="chip">17</span> o stage tratado</span></div>'
)

RULES = [
    "Cada sessão com ambiente começa na sua palavra, porque é medida; antes de qualquer write na AWS, Claude avisa as outras sessões do laptop.",
    "O que não precisa de nada no ar roda antes da sessão; uma sessão que não precisa do GitLab não o sobe; uma aplicação chega a um espaço do Sandbox como um tar construído no laptop (§N.6).",
    "Cada dia corre em duas trilhas, as suas mãos no portal e as de Claude no terminal, unidas só onde um passo cita o resultado do outro. Um trail ou um log é lido uma vez por bloco, depois do seu atraso; o que leva minutos começa antes do passo que não precisa dele.",
    f"{CLZ} é um write na AWS que Claude executa na sua palavra, nomeando o ato. Um ato no GitLab ou um login de persona vai para outro perfil de navegador: um login como outro usuário do Identity Center encerra a sessão do portal.",
    "Toda sessão termina com <code>make status</code> em 0,0000 USD/h, as abas do portal fechadas antes do <code>make down ENV=sandbox</code>; o endpoint do pass 4, no ar depois do SB1, o <code>make status</code> não vê.",
]


def page1(p, n):
    return f"""
<section class="page">
  <div class="kicker">AWS Data Science · planejamento da execução</div>
  <h1>Cronograma do que falta no plano</h1>
  <p class="sub">Replanejado em 04/12/2026 com o ambiente fora do ar: <code>make status</code> leu 0,0000 USD/h às
  12:20 BRT (15:20 UTC). As datas são as mais cedo possíveis, cada sessão no dia seguinte ao daquilo que ela espera, e
  uma sessão pode escorregar. O calendário dá datas e durações estimadas (≈), não horários: cada sessão com ambiente
  começa na sua palavra. A ordem, as datas e as durações são as do <code>promotion.md</code> §N.12, que registra em
  UTC. Os stages 11, 12, 13 e 15 ficam fora deste cronograma, a seu pedido.</p>
  <div class="tiles">
    <div class="tile"><div class="l">Próxima sessão</div><div class="v">Sáb 05/12</div><div class="d">as leituras sem ambiente, depois o SB2</div></div>
    <div class="tile"><div class="l">Releases</div><div class="v">06 e 12/12</div><div class="d">o R4 e o R5: <code>app-genai</code> e <code>app-ml</code></div></div>
    <div class="tile"><div class="l">dbt Core 1.11</div><div class="v">18/12</div><div class="d">fim do suporte crítico; a wheel do 1.12 lida em 15/12</div></div>
    <div class="tile"><div class="l">Trial do Sandbox</div><div class="v">19/12</div><div class="d">281,57 de 300,00 USD em 04/12</div></div>
    <div class="tile"><div class="l">Última subida</div><div class="v">21/12</div><div class="d">o warehouse, lido em 23/12</div></div>
  </div>
  <h2>O calendário</h2>
  {LEGEND}
  {month()}
  <p class="sub" style="margin-top:1.6mm">Depois do calendário: 03 e 04/01/2027, os backups à mão do R3 saem do
  bucket; 08/01/2027, o sucessor do Sonnet 4.5; 21/01/2027, o fim do free trial do Redshift em Production. Os prazos
  estão na última página.</p>
  <div class="box rules">
    <h3>Regras de cada sessão com ambiente</h3>
    {bullets(RULES)}
  </div>
  {foot(p, n)}
</section>"""


# ---------------------------------------------------------------- page 2: the sittings, date by date
HUB = "<b>hub</b>"
GITLAB = "<b>GitLab</b>"


def raised(*parts):
    """A raise in the table's notation, which RAISE_KEY spells as commands."""
    return "<br>".join(parts)


def unbroken(names):
    return ", ".join(f'<span class="nw">{x}</span>' for x in names)


def sandbox(*groups):
    return "<b>Sandbox</b>: " + unbroken(groups)


def targets(*groups):
    return "<b>alvos</b>: " + unbroken(groups)


SITTINGS = [
    # first day, label of the date, kind, sitting, estimated hours, what runs, raise, waits on, stages
    (
        "2026-12-05",
        "",
        "none",
        "Sem ambiente",
        "≈ 45 min",
        f"Antes da subida do SB2. {YOU} O saldo do free trial do Redshift do Sandbox, o dia seguinte à sessão do pass 8 do Stage 21 (5b 0.3a). {CLA} Os tars do <code>app-genai</code> e do <code>app-ml</code> do <code>main</code>, cada um com o seu digest (<code>sagemaker-application.md</code> §D); o do Stage 20 foi feito em 04/12 (9.2). {CLA} Depois do meio-dia UTC (09:00 BRT), o 8.15 do Stage 21, a sua metade de Cost Explorer para 04/12 (xxvi).",
        "—",
        "o Cost Explorer com 04/12, a partir do meio-dia UTC (<code>SUP-142</code>)",
        ["5b", "17", "21"],
    ),
    (
        "2026-12-05",
        "",
        "sandbox",
        "SB2",
        "≈ 5,5 h no ar, de 5 a 8 h",
        "O xiv do Stage 19, uma view materializada Iceberg sobre o <code>app_etl.trades_notional</code> do Sandbox, em volta do pass 9 do Stage 20, a linhagem do Glue 6.1 no <code>app-etl-dev</code>, o grant (9.4) na sua palavra depois do merge do #451; o pass 9 do Stage 21, uma assinatura da tabela do catálogo federado; o §U do <code>redshift.md</code> para o <code>test-experimentation</code>. Lado a lado, o loop do 10.7 no <code>app-genai-dev</code>, a metade <code>dev</code> do li, e o endpoint do 9.8 no <code>app-ml-dev</code>.",
        raised(
            HUB, sandbox("mwaa", "bedrock-base", "bedrock-agent", "sagemaker-runtime", "redshift")
        ),
        "a linha acima; o #476 mesclado, que põe <code>bedrock:ApplyGuardrail</code> no escopo do endpoint <code>bedrock-runtime</code> do <code>sandbox/egress</code>, pois o <code>triage</code> do 10.7 o chama primeiro por esse endpoint; os applies do 10.7 e do 9.8 e as declarações do xiv, feitos em 04/12",
        ["19", "20", "21", "6h", "17"],
    ),
    (
        "2026-12-06",
        "",
        "release",
        "R4",
        "≈ 1 h sem ambiente, depois ≈ 4,5 h no ar, de 4 a 6 h",
        f"<code>app-genai</code> <code>v0.2.0</code> (10.7) e <code>app-ml</code> <code>v0.2.0</code> (o endpoint do 9.8; a cadeia de Production iniciada por {CLZ} depois do <code>app-ml-score</code>; o xvii do Stage 9 lido nas execuções dos dois alvos) pelos dois alvos; o release da imagem da casa com os nomes do grupo <code>bedrock-agentcore</code> (10.11); o <code>OR-10</code>, o <code>OR-11</code> e o <code>ListEndpoints</code> do xxxv depois dos legs; um backup do GitLab à mão.",
        raised(HUB, GITLAB, targets("bedrock-base", "bedrock-agent", "sagemaker-runtime")),
        "os loops do SB2",
        ["17", "9"],
    ),
    (
        "2026-12-07",
        "",
        "sandbox",
        "SB1",
        "≈ 5,5 h no ar, de 4,5 a 7 h; o delete, ≈ 30 min",
        f"O pass 4 do Stage 17 (4.1 a 4.6), o endpoint no ar depois dele, a 2,76 USD por dia, até que o membro do projeto o apague (decisão 6); a sessão do 6.4 do 6e; os passos 2 e 3 do 2.8 do 6d no <code>test-experimentation</code>, os dois writes do passo 3 na sua palavra; o restante do 6d por último. Depois, {YOU} o <code>test-experimentation</code> apagado no portal pelo dono (6f 10.2), e as sobras na sua palavra.",
        raised(HUB, sandbox("bedrock-base", "sagemaker-runtime")),
        "nada; o delete espera também o pass 9 do SB2",
        ["17", "6e", "6d", "6f"],
    ),
    (
        "2026-12-07",
        "07 a 10/12",
        "none",
        "Sem ambiente",
        "Claude ≈ 8 h, de 6 a 10 h; você ≈ 2 h",
        f"{CLA} O 10.11 do Stage 17 e o pipeline de ML do 9.8 escritos sobre as leituras de 24/11 (liii, liv, lvii) e o desenho de 04/12: o código do agente e o <code>build-agent-code</code>, os workflows, a tag <code>vpc</code> com o <code>acr-code-*</code> no gateway S3 (liii), os três slices de egress no <code>vpc-egress-v0.21.1</code>, cujo grupo <code>bedrock-agentcore</code> o v0.20.0 recusa, com <code>on.aws.</code> e <code>*.on.aws.</code> nas allow-lists do DNS Firewall dos dois alvos, para o <code>*.dkr-ecr.us-west-2.on.aws</code> do <code>ecr.dkr</code>, o papel de execução, os dois service-linked roles, o boundary, o Transaction Search com o seu preço e a regra do lint que lê um arquivo de definição (lxi). {YOU} A emenda do threat model, cada apply pelo nome, o push e o merge no <code>awsds-workflows</code>; depois do SB1, a imagem da casa, o <i>Update project</i> (6d 2.7 passo 8) e os espaços movidos para ela.",
        "—",
        "as tags do R4, para que nenhum dos incrementos vá nelas; o release da imagem do R4",
        ["17", "6d"],
    ),
    (
        "2026-12-11",
        "",
        "sandbox",
        "SB3",
        "≈ 5 h no ar, de 4,5 a 8 h",
        "O loop do 10.11 no <code>app-genai-dev</code> (lv, lvi) com o harness do 10.8 e o seu job de avaliação, a exportação dispensada (decisão 29 (b)); o pipeline de ML do 9.8 no <code>app-ml-dev</code>.",
        raised(HUB, sandbox("mwaa", "bedrock-base", "bedrock-agent", "bedrock-agentcore")),
        "os applies e o pin da imagem de 10/12, e o <code>sandbox/egress</code> no <code>vpc-egress-v0.21.1</code>",
        ["17"],
    ),
    (
        "2026-12-12",
        "",
        "release",
        "R5",
        "≈ 1 h sem ambiente, depois ≈ 4,5 h no ar, de 4 a 6 h",
        "<code>app-genai</code> <code>v0.3.0</code> (10.11) e <code>app-ml</code> <code>v0.3.0</code> (o pipeline de ML do 9.8) pelos dois alvos; um backup do GitLab à mão. O leg de teste de Staging roda o <code>app-ml-endpoint</code> desde o R4 e pede antes ao EC2 o endpoint <code>sagemaker.runtime</code> (9.8).",
        raised(
            HUB,
            GITLAB,
            targets("bedrock-base", "bedrock-agent", "bedrock-agentcore", "sagemaker-runtime"),
        ),
        "os loops do SB3; nos alvos, o egress no <code>vpc-egress-v0.21.1</code> com <code>on.aws.</code> e <code>*.on.aws.</code> nas allow-lists do DNS Firewall, a tag <code>vpc</code>, o <code>genai.tf</code> e o boundary aplicados, e o teto simulado como cada papel de projeto de deployment (10.11)",
        ["17"],
    ),
    (
        "2026-12-13",
        "",
        "none",
        "Sem ambiente",
        "≈ 3 h",
        "O pass 8 do Stage 17, o fechamento, com as contas do MLflow App e do vector store tiradas do Cost Explorer (xx, xxiii); todo stage com os itens feitos fecha como os Stages 8, 9 e 10 fecharam (N.6 item 12).",
        "—",
        "o R5",
        ["17"],
    ),
    (
        "2026-12-15",
        "",
        "none",
        "Sem ambiente",
        "≈ 1 h",
        f"{CLA} O PyPI, atrás de uma wheel do <code>dbt-core-experimental-parser</code> que o dbt Core 1.12 aceite (Stage 20 decisão 6), nenhuma em 04/12; a leitura quinzenal do <code>upstream-releases.md</code>.",
        "—",
        "nada",
        ["20"],
    ),
    (
        "2026-12-16",
        "16 e 17/12",
        "cond",
        "Se houver wheel",
        "≈ 6 h, 4 delas no ar",
        "À sua escolha: a mudança do <code>app-dbt</code> para o 1.12, o seu loop no <code>app-dbt-dev</code> e o seu release pelos dois alvos, antes de 18/12.",
        raised(
            HUB,
            sandbox("mwaa"),
            f"depois {GITLAB} e <b>alvos</b> sem grupo, o Athena no conjunto base",
        ),
        "a leitura de 15/12",
        ["20"],
    ),
    (
        "2026-12-21",
        "",
        "warehouse",
        "Warehouse",
        "≈ 2 h no ar",
        "O warehouse depois do trial (§N.12.7): o compute no ar por uma hora sem query (a primeira metade do x do 5b), depois uma query em <code>lab</code> (o xii do 6h) e a metade de banco de dados do segredo do admin, e então a descida.",
        raised(HUB, sandbox("redshift")),
        "o fim do trial em 19/12; a sua palavra sobre a subida",
        ["5b", "6h"],
    ),
    (
        "2026-12-23",
        "",
        "none",
        "Sem ambiente",
        "≈ 30 min",
        f"{CLA} O Cost Explorer de 20 a 22/12 (§N.12.7): o x do 5b, a linha de compute de 21/12 e o armazenamento de 20 e 22/12; o xii do 6h.",
        "—",
        "a subida de 21/12",
        ["5b", "6h"],
    ),
]

RAISE_KEY = (
    "Na coluna Subida, <b>hub</b> é <code>make hub-up</code>; <b>Sandbox</b>, <code>make up ENV=sandbox</code>; "
    "<b>GitLab</b>, <code>make gitlab-up BUILD=1</code>; <b>alvos</b>, <code>make up ENV=staging ONLY=egress</code> "
    "e <code>make up ENV=production ONLY=workloads-egress</code>; os grupos vão em <code>GROUPS=</code>."
)

COST = (
    "Cada sessão Sandbox cobra pelas taxas do §N.9.7 e cada sessão de release pelas do §N.11.3, uns 4 a 6 "
    "USD; o endpoint do pass 4 soma 2,76 USD por dia enquanto existir, e o vector store do 10.7 e o runtime "
    "do 10.11 cobram parados o que o li e o lvi leram. O free trial absorve a conta dos warehouses até 19/12 "
    "no Sandbox e até 21/01/2027 em Production."
)

DURATION = (
    "Estimativas de 04/12 (§N.12.1): a soma dos passos de cada sessão, cada passo pelo que uma sessão anterior "
    "mediu ou pelo seu runbook; o teto da faixa cobre o que roda pela primeira vez. Da subida à descida, o R1 levou "
    "4 h 14 min, o R2 cerca de 3,5 h e o R3 cerca de 2,5 h; o dia 2 do N.9, cerca de 9,5 h contra 8 planejadas. Ao "
    "todo, ≈ 27 h no ar e ≈ 17 h sem ambiente; o dbt 1.12, se houver wheel, ≈ 6 h."
)


def sittings():
    out = [
        '<table class="sched sit"><thead><tr><th>Data</th><th>O que roda, com a duração estimada (≈)</th>'
        "<th>Subida</th><th>Espera</th></tr></thead><tbody>"
    ]
    for first, label, kind, name, hours, what, raise_, waits, stages in SITTINGS:
        date = day(first)
        when = label or f"{wd(date)} {dm(date)}"
        border = HUE[kind][0]
        style = "dashed" if kind == "cond" else "solid"
        out.append(
            f'<tr><td class="when" style="border-left:1mm {style} {border}">'
            f'<div class="wd">{when}</div><div class="sn">{name}</div>'
            f'<div class="sc">{chips(stages)}</div></td>'
            f'<td><span class="dur">{hours}</span> {what}</td><td class="rz">{raise_}</td><td class="wt">{waits}</td></tr>'
        )
    out.append("</tbody></table>")
    return "".join(out)


def page2(p, n):
    return f"""
<section class="page">
  <div class="kicker">O calendário do §N.12.1, linha a linha</div>
  <h2>As sessões, data a data</h2>
  <p class="sub">SB1 a SB3 são as sessões do Sandbox; R4 e R5, as de release depois do R1 ao R3. As marcas
  {YOU}, {CLA} e {CLZ} dizem de quem é a mão. {RAISE_KEY}</p>
  {sittings()}
  <div class="warn"><b>Custo.</b> {COST}</div>
  {foot(p, n)}
</section>"""


# ---------------------------------------------------------------- page 3: the next days
SB2_BEFORE = [
    f"{YOU} O saldo do free trial do Sandbox antes e depois do SB2, e de novo no dia seguinte (5b 0.3a).",
    "Os espaços de 22/11 no <code>app-ml-dev</code> e no <code>app-genai-dev</code> foram apagados em 23/11: o SB2 cria cada um de novo e copia a sua aplicação de <code>examples/</code> no <code>main</code>, implantada do seu tar antes de rodar (Lesson 90).",
]
SB2_WAREHOUSE = [
    f"{dur('10 min')} O espaço no <code>eighth-experimentation</code>, criado no início, ao lado do passo 2: o app leva cerca de nove minutos até a primeira linha (<code>SUP-456</code>).",
    f"{dur('45 min')} Os passos 1 a 3 do xiv do Stage 19, a view atualizada sobre a fonte como a execução do <code>app-etl-dev</code> de 15/11 a deixou.",
    f"{dur('45 min')} A Run A do Stage 20 (9.3), com o 9.2 a 9.5 do Stage 21 na sua espera e na leitura de Claude.",
    f"{dur('2 h')} O 9.4 do Stage 20, o grant, na sua palavra nomeando o apply, depois do merge do #451; então as Runs B e C e o restore (9.5 a 9.7).",
    f"{dur('45 min')} O passo 4 do xiv no snapshot do restore, depois os passos 5 e 6; o 9.6 a 9.8 do Stage 21.",
    f"{dur('15 min')} Os passos 1 e 5 do §U do <code>redshift.md</code> para o <code>test-experimentation</code>, o <code>DROP USER</code> na sua palavra.",
]
SB2_BLOCK_RULE = "Num estouro do limite de uso, os passos do bloco esperam a sua palavra enquanto os loops seguem (a regra do dia 1 do N.10)."
SB2_LOOPS = [
    f"{dur('2 h')} O loop do 10.7 no <code>app-genai-dev</code>, a metade <code>dev</code> do li; {dur('1,5 h')} o endpoint do 9.8 no <code>app-ml-dev</code>; um espaço em cada projeto.",
    "Um passo que espera uma criação, o <code>InService</code> do endpoint ou o job de ingestão, começa antes do passo do outro projeto que não precisa dele.",
    "A subida nomeia <code>sagemaker-runtime</code>, do <code>vpc-egress-v0.20.0</code>, para a invocação do 9.8 a partir do <code>app-ml-dev</code>.",
]
R4_STEPS = [
    f"{dur('1 h')} <b>Sem ambiente, no dia.</b> As outras sessões avisadas e <code>make status</code>; {YOU} o login como o usuário de infraestrutura, conta Production, permission set <code>InfrastructureAccess</code> (<code>./aws/login.py</code>); {CLA} os registros do SB2 e de 04/12, a fonte de treino do candidato contra a da tag, os jobs <code>test</code> offline, o <code>pip-audit</code> do <code>app-ml</code> no dia da tag, antes dela (Lesson 77), o script de deploy, a cota <code>ml.m5.large for endpoint usage</code>, as duas subidas planejadas e o parâmetro do Amazon Linux contra a imagem dos runners.",
    f"{dur('30 min')} <b>A subida e o mirror.</b>",
    f"{dur('40 min')} <b>A imagem da casa</b>, o release do <code>awsds/dev-env</code> com os nomes do grupo <code>bedrock-agentcore</code>: começa primeiro, e os passos 4 e 5 rodam na sua espera.",
    f"{dur('1 h')} <b><code>app-genai</code> <code>v0.2.0</code></b>, a knowledge base do 10.7.",
    f"{dur('1 h 45 min')} <b><code>app-ml</code> <code>v0.2.0</code></b>, o endpoint do 9.8; a cadeia de Production iniciada por {CLZ}.",
    f"{dur('30 min')} {CLA} <b>As leituras depois do último leg.</b>",
    f"{dur('15 min')} <b>O backup à mão e a imagem dos runners</b>, o backup por último antes do <code>make gitlab-down</code>.",
    f"{dur('20 min')} <b>A descida</b>, as outras sessões avisadas antes, cada uma {CLZ} com <code>AUTO=1</code>.",
]
R4_NOTES = [
    "Os legs de um release levam uma hora ou mais cada, e os outros atos da sessão ficam entre eles; o runner de deploy roda um job por vez, então os jobs dos releases fazem fila.",
    "Os atos no GitLab, de Claude como administrador local numa aba do navegador, cada um na sua palavra: os merge requests, os merges e as tags do <code>awsds/dev-env</code>, do <code>awsds/app-genai</code> e do <code>awsds/app-ml</code>, os gates, o <code>production-approve</code>, as três cadeias de Production e o backup.",
]
SB1_STEPS = [
    f"{dur('2 h')} O endpoint do pass 4 do Stage 17, minutos para criar, começa primeiro e fica no ar depois da sessão (decisão 6), fora do <code>make status</code>, a 2,76 USD por dia; depois o transform e os negativos (4.1 a 4.6).",
    f"{dur('1 h')} A hora do 6.4 do 6e não admite outra chamada ao Bedrock na conta; o pass 4 e o 2.8 não o chamam.",
    f"{dur('1,5 h')} Os passos 2 e 3 do 2.8 do 6d nos dois domínios do <code>test-experimentation</code>, no conjunto base da subida; cada sessão do Glue parada à mão assim que responde ou falha (Lesson 81); os dois writes do passo 3 na sua palavra.",
    f"{dur('1 h 15 min')} O restante do 6d por último, com os espaços do Stage 17 e do 2.8 parados, para que a janela do 7.5 não leia tráfego de terminal de Claude: num espaço de acesso remoto novo do dono (o <code>code</code> foi apagado em 23/11), a metade monitorada do 7.5 só pelo deep link (<code>SUP-398</code>) e o 7.7; a leitura do 6.1 (viii) e os registros do dia ocupam os trinta minutos do 7.7.",
]
SB1_AFTER = f"{dur('30 min')} {YOU} O delete do <code>test-experimentation</code> no portal, como dono, depois dos passos do 2.8 (6f 10.2), e as sobras na sua palavra."


def raise_line(*lines, took=""):
    label = f"Subida, ≈ {took}" if took else "Subida"
    return f'<p class="rl"><b>{label}:</b> ' + ", ".join(cmd(x) for x in lines) + ".</p>"


def page3(p, n):
    sb2 = raise_line(
        "make hub-up",
        "make up ENV=sandbox GROUPS=mwaa,bedrock-base,bedrock-agent,sagemaker-runtime,redshift",
        took="20 min",
    )
    r4 = raise_line(
        "make hub-up",
        "make gitlab-up BUILD=1",
        "make up ENV=staging ONLY=egress GROUPS=bedrock-base,bedrock-agent,sagemaker-runtime",
        "make up ENV=production ONLY=workloads-egress GROUPS=bedrock-base,bedrock-agent,sagemaker-runtime",
    )
    sb1 = raise_line(
        "make hub-up", "make up ENV=sandbox GROUPS=bedrock-base,sagemaker-runtime", took="15 min"
    )
    blue, green = HUE["sandbox"][0], HUE["release"][0]
    return f"""
<section class="page dense">
  <div class="kicker">Sábado 05/12, domingo 06/12 e segunda 07/12</div>
  <h2>Os próximos dias, em detalhe</h2>
  <p class="sub">A ordem dentro de cada sessão é a do §N.12.2; a do R4, a do §N.11.4. Sem horários: um passo começa
  quando o anterior termina ou quando o que ele espera chega, e leva a duração estimada (≈) do §N.12.1.</p>
  <h3 class="day" style="border-left-color:{blue}">Sábado, 05/12 · SB2 <span class="dh">≈ 5,5 h no ar, de 5 a 8 h, com a descida e o §R (≈ 30 min)</span></h3>
  {sb2}
  {bullets(SB2_BEFORE)}
  <div class="cols" style="margin-top:1.4mm">
    <div class="box" style="flex:1.25"><h3>O bloco do warehouse, nesta ordem <span class="dh">≈ 4,5 h</span></h3>{ordered(SB2_WAREHOUSE)}<p class="note">{SB2_BLOCK_RULE}</p></div>
    <div class="box"><h3>Os loops do Stage 17, ao lado</h3>{bullets(SB2_LOOPS)}</div>
  </div>
  <h3 class="day" style="border-left-color:{green}">Domingo, 06/12 · R4 <span class="dh">≈ 1 h sem ambiente, depois ≈ 4,5 h no ar, de 4 a 6 h</span></h3>
  {r4}
  <div class="cols">
    <div style="flex:1.5">{ordered(R4_STEPS)}</div>
    <div>{bullets(R4_NOTES)}</div>
  </div>
  <h3 class="day" style="border-left-color:{blue}">Segunda, 07/12 · SB1 <span class="dh">≈ 5,5 h no ar, de 4,5 a 7 h, com a descida e o §R (≈ 20 min)</span></h3>
  {sb1}
  <p>O <code>sagemaker-runtime</code> serve o <code>InvokeEndpoint</code> do pass 4 a partir de um espaço, que estoura
  o tempo sem ele desde que o <code>vpc-egress-v0.20.0</code> moveu <code>sagemaker.runtime</code> para esse grupo (03/12).</p>
  {ordered(SB1_STEPS)}
  <p style="margin-top:1mm">{SB1_AFTER}</p>
  {foot(p, n)}
</section>"""


# ---------------------------------------------------------------- page 4: the order and the user's part
ORDER = [
    "O SB2 leva o que precisa rodar dentro do trial do Sandbox, o xiv do Stage 19 e o pass 9 do Stage 21, e os dois incrementos que o R4 publica: cada incremento muda a sua aplicação e as suas concessões num release só (Stage 17 9.8).",
    "Dentro do SB2, as execuções do Stage 20 escrevem <code>app_etl.trades_notional</code>, a fonte da view do xiv: os passos 1 a 3 do xiv rodam antes da Run A, e o passo 4 depois do restore.",
    "O SB1 não espera nada e só condiciona o delete do <code>test-experimentation</code>, por isso vem depois das sessões que condicionam outras; pode dividir o dia do R4, como o R2 dividiu o dia 2 do N.10. O delete vem depois dos dois: o pass 9 do Stage 21 assina o projeto no SB2, e os passos 2 e 3 do 2.8 do 6d rodam nos seus dois domínios no SB1.",
    "O 10.11 vem depois do 10.7, de cuja knowledge base a sua ferramenta recupera; o harness do 10.8 vai no loop do 10.11, de cujo grupo de endpoints precisa.",
    "O SB3 não sobe o GitLab, então a imagem da casa recebe os nomes do grupo no <code>BUILD=1</code> do R4, do <code>vpc-egress-v0.21.1</code>, cortado em 04/12.",
    "Os dois incrementos do 9.8 não dependem de nenhum passo do pass 10, então cada um vai nas sessões de um incremento do pass 10: o endpoint com o 10.7, o pipeline de ML com o 10.11.",
    "O pass 9 do Stage 20 não espera passo de outro stage e só precisa do grupo <code>mwaa</code>; o 9.1 e o 9.2 foram feitos em 04/12.",
    "A subida de 21/12 existe só para a primeira metade do x do 5b e o xii do 6h; você pode dispensar as duas, e a segunda metade do x, só o armazenamento, é lida do Cost Explorer de qualquer jeito.",
]
USER_BEFORE = [
    (
        "Antes do SB2 e do R4",
        "o saldo do free trial do Sandbox (5b 0.3a); o #476 mesclado antes da subida, que põe <code>bedrock:ApplyGuardrail</code> no escopo do endpoint <code>bedrock-runtime</code> do <code>sandbox/egress</code>: o <code>triage</code> do 10.7 o chama primeiro por esse endpoint, e o escopo só admite as duas ações de invoke. O #451 é mesclado na sessão, no 9.4 do Stage 20. Feitos em 04/12: o merge do #463, que leva os comandos do SB2; a emenda do <code>TM-36</code> para o papel de serviço do 10.7, aceita, e os applies do 10.7 e do 9.8; a tabela do xiv, escolhida, e as suas declarações em <code>sandbox/warehouse/</code>, aplicadas do <code>main</code> às 15:51:47 UTC.",
    ),
    (
        "Antes do SB1",
        "o <i>Update project</i> nos projetos cujos espaços ele cria, para que <i>Create space</i> ofereça o intervalo do idle timeout (<code>SUP-380</code>): feito em 24/11 nos cinco.",
    ),
    (
        "Antes do restante do 6d",
        "nada novo; nele, o item 1 do restante cria de novo o espaço de acesso remoto do dono, e a flag de proxy do Chrome é digitada na própria janela (<code>client-vpn-proxy-configuration.md</code> §4.1 [c]).",
    ),
    (
        "Antes do SB3 e do R5",
        "a emenda do threat model para o papel de execução do 10.11 e as ferramentas do <code>TM-28</code>, depois cada apply pelo nome, o do Transaction Search em cada conta entre eles; depois do SB1, a versão da imagem da casa aplicada em <code>data-governance/governance</code> e o <i>Update project</i> de cada dono, para que os espaços do SB3 levem os nomes do grupo <code>bedrock-agentcore</code>.",
    ),
    (
        "Antes de 21/12",
        "a sua palavra sobre a subida, ou a primeira metade do x do 5b e o xii do 6h dispensados.",
    ),
]
NO_DATE_ROWS = [
    (
        "6d",
        "as tentativas 1.1 e 1.2, o job recusado da persona e a tentativa de implicit deny, e o 6.1 (xvii), a de <code>GetEnvironmentCredentials</code>; a decisão 18, depois do 2.8, e, ao lado de qualquer opção, o relato à AWS, pelo feedback do console, de que o template do blueprint <code>SageMakerAIDomain</code> escreve o <code>ProjectS3Path</code> do domínio como o <code>shared/</code> da raiz do bucket de projetos (<code>SUP-379</code>, <code>SUP-519</code>)",
    ),
    (
        "6e",
        "a notificação de orçamento do 8.3 (decisão 6): um assinante de e-mail no budget a 50, 80 e 100% do teto, com o Cost Anomaly Detection ao lado, ambos no console de Management e ambos grátis",
    ),
    (
        "6h",
        "a metade <code>GRANT</code> do x: a remoção de outro projeto com o seu <code>GRANT</code> de pé, ou a metade dispensada",
    ),
    (
        "17",
        "as sobras do 9.11: decidir os dois log groups <code>_train</code> sob <code>/aws/mwaa-serverless/</code>; apagar os 18 objetos sob <code>models/app-etl/</code> dos buckets de outputs (13 em Staging, 5 em Production) e o workflow <code>app_etl_app_etl_dev_app_etl_train</code> do <code>app-etl-dev</code>; a metade <code>ApplyGuardrail</code> do l, que todas as camadas concedem: só um controle negativo numa sessão de release a responde, ou ela fica sem resposta",
    ),
    (
        "19",
        "o relatório da decisão 17 (d) (<code>SUP-346</code>), adiado por você em 14/11; o 7.1, manter ou apagar o data product e as listagens",
    ),
    (
        "20",
        "o 7.1, manter ou apagar: um delete dos eventos de linhagem precisa de uma identidade que o domínio admita (<code>SUP-401</code>); depois de 18/12 sem wheel, o 1.11 sem correções, decisão 6 (a), ou a wheel buscada à mão, 6 (b)",
    ),
    (
        "GitLab",
        "as correções de <code>gitlab/</code> do PR #465: um merge request no <code>awsds/dev-env</code> e outro no <code>awsds/deploy-image</code>, mesclados por você no GitLab, com o GitLab no ar",
    ),
    (
        "Gatilhos (§N.5)",
        "uma aplicação cuja cadeia consome o marcador de outra; um endpoint de <code>monitoring</code>; a 50ª versão de um workflow; um Amazon Linux novo com os runners no ar; uma regra de uso indevido disparando; a leitura de um Deployment Manager numa janela do trail",
    ),
    (
        "Fora dos stages",
        "se a seção git do <code>CLAUDE.md</code> nomeia as duas exceções que os logs registram, sessões na nuvem sem chamada AWS e um branch publicado rebaseado na sua palavra; a OQ 27, como um papel de projeto recebe uma concessão que as políticas do blueprint não têm sem um apply por projeto",
    ),
]


def page4(p, n):
    acts = "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in USER_BEFORE)
    later = "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in NO_DATE_ROWS)
    return f"""
<section class="page">
  <div class="kicker">A ordem e a sua parte</div>
  <h2>A ordem vem das dependências</h2>
  <p class="sub">O §N.12.1 põe cada sessão no dia seguinte ao daquilo que ela espera. O que fixa a ordem:</p>
  {bullets(ORDER)}
  <h3 style="margin-top:3.4mm">Os seus atos antes de cada sessão</h3>
  <table class="left-table"><tbody>{acts}</tbody></table>
  <h3 style="margin-top:3.4mm">Sem data: decisões e atos só seus</h3>
  <table class="left-table nd"><tbody>{later}</tbody></table>
  {foot(p, n)}
</section>"""


# ---------------------------------------------------------------- page 5: deadlines and what is left
DEADLINE_ROWS = [
    # first day, last day when it spans two, title, what changes, stages
    (
        "2026-12-18",
        "",
        "Fim do suporte crítico do dbt Core 1.11",
        "o <code>app-dbt</code> <code>v0.1.1</code> roda no 1.11 (Stage 20 decisão 6); nenhuma wheel do parser para o 1.12 no PyPI em 04/12. A leitura de 15/12 decide a mudança de 16 e 17/12; sem wheel, o que o stage faz depois de 18/12 é seu",
        ["20"],
    ),
    (
        "2026-12-19",
        "",
        "Fim do free trial do Redshift no Sandbox",
        "281,57 de 300,00 USD em 04/12, por volta das 14:43 UTC, depois do pass 8 do Stage 21; o xiv do Stage 19 e o pass 9 do Stage 21 rodam dentro dele, no SB2; as metades de conta do 5b (x) e do 6h (xii) ficam legíveis depois",
        ["5b", "6h", "19", "21"],
    ),
    (
        "2027-01-03",
        "2027-01-04",
        "Os backups à mão do R3 saem do bucket",
        "os mais novos enquanto o GitLab fica desligado, até os do R4 e do R5",
        ["7"],
    ),
    (
        "2027-01-08",
        "",
        "Sucessor do Sonnet 4.5 escolhido",
        "o <code>BS-8</code> do <code>bedrock-scope.py</code> falha nessa data; a AWS recusa os três modelos 5.5 à conta (<code>EXC-08</code>, 22/11), então a escolha é um pedido ao AWS Sales, que a recusa nomeia, ou outro id datado",
        ["6e"],
    ),
    (
        "2027-01-21",
        "",
        "Fim do free trial do Redshift em Production",
        "299,15 de 300,00 USD em 04/12; a conta do warehouse do Stage 9 fica legível",
        ["9"],
    ),
    ("2027-04-08", "", "Fim de vida do Sonnet 4.5", "", ["6e"]),
    (
        "2027-09-22",
        "",
        "Folhas TLS do GitLab reemitidas",
        "<code>gitlab.awsds.internal</code> e <code>*.awsds-pages.internal</code> vencem em 22/10/2027; o plano de <code>production/pki/</code> propõe a reemissão a partir daí",
        ["7"],
    ),
]


def deadlines():
    rows = []
    for first, last, title, text, stages in DEADLINE_ROWS:
        date = day(first)
        when, days = f"{dm(date)}/{date.year}", wd(date)
        if last:
            end = day(last)
            when, days = f"{date.day:02d} e {dm(end)}/{end.year}", f"{wd(date)} e {wd(end)}"
        rows.append(
            f"<tr><td class='t'>{when}<div class='wdl'>{days}</div></td><td><b>{title}</b>"
            + (f"<div>{text}</div>" if text else "")
            + f"</td><td class='stg'>{chips(stages)}</td></tr>"
        )
    return (
        "<table class='sched'><thead><tr><th>Data</th><th>Prazo e o que muda</th><th>Stages</th></tr></thead>"
        f"<tbody>{''.join(rows)}</tbody></table>"
    )


STAGE_ROWS = [
    (
        "5b · Warehouse do Sandbox",
        "o saldo do free trial no dia seguinte ao pass 8 do Stage 21 e o par do SB2 (0.3a); a metade de conta da verificação x depois do fim do trial: a subida de 21/12, lida em 23/12",
        "05/12; 21 e 23/12",
    ),
    (
        "6d · Unified Studio",
        "os passos 2 e 3 do 2.8 no SB1; o restante por último, num espaço de acesso remoto novo do dono: a metade monitorada do 7.5 só pelo deep link (<code>SUP-398</code>), o 7.7, o 6.1 (viii). Seus: a decisão 18, depois do 2.8; as tentativas 1.1, 1.2 e 6.1 (xvii)",
        "07/12; sem data",
    ),
    (
        "6e · Claude Code no Bedrock",
        "o volume de tokens do 6.4 no SB1. Seus: o sucessor do Sonnet 4.5 (<code>BS-8</code>) e a notificação de orçamento da decisão 6",
        "07/12; até 08/01",
    ),
    (
        "6f · Catálogo sobre o lake",
        "o 10.2, um delete: o dono apaga o <code>test-experimentation</code> no portal depois do pass 9 do Stage 21 e do 2.8 do 6d, e as sobras; depois, o fechamento",
        "07/12, após o SB1",
    ),
    (
        "6h · Conexão Redshift",
        "o x: a metade do mapa lida em 04/12 (6f 10.2), o <code>WH-12</code> com <code>--sql</code> numa subida, e os passos 1 e 5 do §U do <code>redshift.md</code> no SB2; o xii pela conta, na subida de 21/12. Sua: a metade <code>GRANT</code> do x",
        "05/12; 21 e 23/12",
    ),
    (
        "17 · ML no Sandbox",
        "o 10.7 e o endpoint do 9.8 no SB2 e no R4; o pass 4 no SB1, o endpoint mantido no ar, fora do <code>make status</code> (decisões 5 e 6); o 10.11 com o 10.8 e o pipeline do 9.8 no SB3 e no R5, o gateway S3 dos alvos devendo antes o <code>acr-code-*</code>; o pass 8 por último. Suas: as sobras do 9.11; a metade <code>ApplyGuardrail</code> do l",
        "05 a 13/12",
    ),
    (
        "19 · Data product nativo",
        "o xiv no SB2: uma view materializada Iceberg sobre o <code>app_etl.trades_notional</code> do Sandbox, as declarações aplicadas em 04/12. Seus: o relatório da decisão 17 (d), adiado; o 7.1",
        "05/12",
    ),
    (
        "20 · dbt e linhagem",
        "o pass 9, a linhagem do Glue 6.1, no SB2 (o 9.1 e o 9.2 feitos; o #451 no 9.4), depois a decisão 18; em 15/12, se o dbt 1.12 constrói (decisão 6), e a mudança em 16 e 17/12 se houver wheel. Seus: o que vem depois de 18/12 sem wheel; o 7.1",
        "05/12; 15 a 17/12",
    ),
    (
        "21 · Redshift e S3 como data products",
        "o 8.15, a sua metade de Cost Explorer para 04/12 (xxvi); o pass 9 no SB2, uma assinatura da tabela do catálogo federado, antes de 19/12; o fechamento",
        "05/12",
    ),
    (
        "7 · Operação do GitLab",
        "um backup à mão no R4 e no R5; as folhas TLS até 22/09/2027",
        "06 e 12/12",
    ),
    (
        "8 e 9 · Fechados",
        "cada sessão de release lê antes o Amazon Linux mais novo contra a imagem dos runners (a metade de plano do xxvii do Stage 8, §N.5); o xvii do Stage 9 nas execuções do endpoint dos dois alvos, no R4",
        "06 e 12/12",
    ),
]


def page5(p, n):
    rows = "".join(
        f"<tr><td>{a}</td><td>{b}</td><td class='qd'>{c}</td></tr>" for a, b, c in STAGE_ROWS
    )
    return f"""
<section class="page">
  <div class="kicker">Prazos e pendências</div>
  <h2>Prazos do plano</h2>
  {deadlines()}
  <h3 style="margin-top:3.4mm">O que falta, por stage, e quando</h3>
  <table class="left-table st"><thead><tr><th>Stage</th><th>O que falta</th><th>Quando</th></tr></thead><tbody>{rows}</tbody></table>
  <p class="sub" style="margin-top:2.4mm">Stages feitos: 0, 1a a 1d, 2, 3, 4, 5a, 6a, 6b, 6c, 6g, 6i, 7, 8, 9, 10, 16 e 18.
  Neste cronograma: 5b, 6d, 6e, 6f, 6h, 17, 19, 20 e 21. Os stages 11, 12, 13 e 15 ficam fora dele, a seu pedido, e
  as linhas deles na lista de espera continuam valendo.</p>
  <div class="warn" style="font-size:7.5pt"><b>As durações.</b> {DURATION}</div>
  {foot(p, n)}
</section>"""


CSS = """
@page { size: A4; margin: 0; }
html, body { margin: 0; padding: 0; background: #ffffff; }
body { font-family: -apple-system, "Helvetica Neue", Helvetica, Arial, sans-serif; color: #1b1b1a;
  font-size: 8.4pt; line-height: 1.36; -webkit-print-color-adjust: exact; print-color-adjust: exact;
  font-variant-numeric: tabular-nums; }
.page { width: 210mm; height: 297mm; box-sizing: border-box; padding: 11mm 13mm 13mm; position: relative;
  overflow: hidden; break-after: page; }
.page:last-of-type { break-after: auto; }
.page.dense { font-size: 7.8pt; line-height: 1.3; }
.kicker { font-size: 7.2pt; letter-spacing: .07em; text-transform: uppercase; color: #6b6a66; font-weight: 600; }
h1 { font-size: 18.5pt; margin: 1.2mm 0 1mm; line-height: 1.15; font-weight: 700; letter-spacing: -.01em; }
h2 { font-size: 12.5pt; margin: 1mm 0 1mm; font-weight: 700; letter-spacing: -.005em; }
h3 { font-size: 9.6pt; margin: 3.2mm 0 1.2mm; font-weight: 700; }
h3.day { border-left: 1.2mm solid; padding-left: 1.8mm; margin-top: 3.2mm; }
p { margin: 0 0 1.4mm; }
.sub { color: #52514e; }
.note { color: #52514e; margin: 1mm 0 0; }
code { font-family: "SF Mono", Menlo, monospace; font-size: 7.3pt; background: #f2f1ee; padding: 0 .6mm;
  border-radius: .6mm; white-space: nowrap; }
code.cmd { white-space: normal; }
.who { display: inline-block; font-size: 6.4pt; font-weight: 700; text-transform: uppercase; letter-spacing: .04em;
  color: #3a3936; border: .25mm solid #bdbbb4; border-radius: .8mm; padding: 0 .7mm; line-height: 1.4;
  vertical-align: .2mm; }
.chip { display: inline-block; font-size: 6.6pt; font-weight: 650; border: .25mm solid #bdbbb4; background: #f7f6f3;
  color: #2b2a28; border-radius: 1mm; padding: 0 1mm; margin: 0 .5mm .5mm 0; line-height: 1.45; }
.tiles { display: flex; gap: 2.4mm; margin: 2.6mm 0 2.2mm; }
.tile { flex: 1; border: .25mm solid #dedcd5; border-radius: 1.5mm; padding: 1.8mm 2.4mm; }
.tile .l { font-size: 6.9pt; text-transform: uppercase; letter-spacing: .05em; color: #6b6a66; font-weight: 600; }
.tile .v { font-size: 13pt; font-weight: 700; margin: .4mm 0 .2mm; letter-spacing: -.01em; }
.tile .d { font-size: 7.2pt; color: #52514e; }
.tile code { font-size: 6.6pt; }
.legend { display: flex; flex-wrap: wrap; gap: 1.2mm 4mm; font-size: 7.4pt; color: #3a3936; margin: 1mm 0 0; }
.legend .sw { display: inline-block; width: 4.2mm; height: 2.8mm; border-radius: .6mm; border-left: 1mm solid;
  vertical-align: -0.4mm; margin-right: 1.2mm; box-sizing: border-box; }
.legend .sw.k-cond, .legend .sw.k-done { border-left-style: dashed; }
.legend code { font-size: 6.6pt; }
.month { table-layout: fixed; width: 100%; border-collapse: collapse; margin-top: 1.8mm; }
.month th { text-align: center; padding: .5mm 0; }
.month td { border: .2mm solid #e2e0d9; vertical-align: top; padding: .7mm .7mm .3mm; height: 17mm; }
.month td.past { background: #fbfaf8; }
.month td.today { outline: .5mm solid #1b1b1a; outline-offset: -.35mm; }
.month .dn { font-size: 6.8pt; font-weight: 700; color: #52514e; margin-bottom: .5mm; }
.month td.past .dn { color: #a3a19b; }
.month .hoje { font-size: 5.8pt; font-weight: 700; text-transform: uppercase; letter-spacing: .05em; color: #fff;
  background: #1b1b1a; border-radius: .6mm; padding: 0 .7mm; margin-left: .6mm; }
.month .ev { border-left: .9mm solid; border-radius: .8mm; padding: .5mm .8mm .3mm 1mm; margin-bottom: .7mm; }
.month .ev.k-cond, .month .ev.k-done { border-left-style: dashed; }
.month .ev.k-done { color: #6b6a66; }
.month .et { font-weight: 700; font-size: 6.9pt; line-height: 1.2; }
.month .ev.k-deadline .et { color: #8f2a1f; }
.month .el { font-size: 6.1pt; line-height: 1.24; color: #3a3936; margin-top: .3mm; }
.month .ev.k-done .el { color: #8a8984; }
.month .ec { margin-top: .4mm; line-height: 1; }
.eh { font-weight: 700; font-size: 6pt; color: #3a3936; white-space: nowrap; }
.month .eh { float: right; margin-left: .6mm; font-size: 5.8pt; line-height: 1.5; }
.month .et .eh { line-height: 1.2; font-size: 6.2pt; }
.legend .eh { font-size: 6.8pt; }
.month .chip { font-size: 5.7pt; padding: 0 .6mm; margin: 0 .3mm .3mm 0; }
.month .ev.k-done .chip { color: #8a8984; border-color: #dedcd5; background: #fbfaf8; }
.month code { font-size: 5.7pt; padding: 0 .3mm; white-space: normal; overflow-wrap: anywhere; }
.box { border: .25mm solid #dedcd5; border-radius: 1.5mm; padding: 2mm 2.6mm; }
.box h3 { margin-top: 0; }
.box.rules { margin-top: 2mm; font-size: 7.9pt; line-height: 1.32; }
.cols { display: flex; gap: 3mm; }
.cols > * { flex: 1; }
ul, ol { margin: 0; padding-left: 3.6mm; }
ol { padding-left: 4.2mm; }
li { margin-bottom: .7mm; }
table { border-collapse: collapse; width: 100%; }
th { text-align: left; font-size: 6.8pt; text-transform: uppercase; letter-spacing: .05em; color: #6b6a66;
  font-weight: 600; border-bottom: .3mm solid #d9d7d0; padding: .8mm 1.4mm; }
td { vertical-align: top; padding: 1.1mm 1.4mm; border-bottom: .2mm solid #ecebe6; }
td.t { white-space: nowrap; font-weight: 650; width: 21mm; }
td.t .wdl { font-weight: 400; color: #6b6a66; font-size: 7pt; }
td.stg { width: 21mm; }
.sched td { font-size: 7.9pt; }
.sit td { font-size: 7.1pt; line-height: 1.27; padding: .8mm 1.2mm; }
.sit td code { font-size: 6.4pt; }
.sit td.when { width: 19mm; }
.sit td.when .wd { font-weight: 700; white-space: nowrap; }
.sit td.when .sn { font-weight: 650; color: #3a3936; margin-bottom: .6mm; }
.sit td.when .chip { font-size: 6pt; padding: 0 .6mm; margin: 0 .3mm .3mm 0; }
.sit td.rz { width: 30mm; }
.nw { white-space: nowrap; }
.dur { display: inline-block; font-size: 6.3pt; font-weight: 700; color: #1b1b1a; background: #ecebe6;
  border-radius: .8mm; padding: 0 .8mm; margin-right: .6mm; white-space: nowrap; line-height: 1.45; vertical-align: .2mm; }
.dh { font-size: 7.6pt; font-weight: 600; color: #52514e; margin-left: 1.2mm; }
.sit td.wt { width: 32mm; color: #3a3936; }
.rl { margin: .6mm 0 1.2mm; }
.rl code { font-size: 6.8pt; }
.warn { border-left: 1mm solid #1b1b1a; background: #f6f5f2; padding: 1.6mm 2.4mm; border-radius: 0 1.2mm 1.2mm 0;
  margin-top: 2mm; font-size: 7.9pt; }
.footer { position: absolute; left: 13mm; right: 13mm; bottom: 6.5mm; font-size: 6.6pt; color: #8a8984;
  display: flex; justify-content: space-between; gap: 4mm; border-top: .2mm solid #ecebe6; padding-top: 1.2mm; }
.footer code { font-size: 6.2pt; background: none; padding: 0; }
.left-table td:first-child { font-weight: 700; width: 31mm; }
.left-table td { font-size: 7.6pt; }
.left-table td.qd { white-space: nowrap; color: #52514e; width: 22mm; }
.left-table.nd td:first-child { width: 22mm; }
.left-table.st td:first-child { width: 30mm; }
"""

PAGES = [page1, page2, page3, page4, page5]
body = "".join(page(i + 1, len(PAGES)) for i, page in enumerate(PAGES))
html = f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<title>Cronograma do plano</title><style>{CSS}</style></head><body>
{body}
</body></html>"""
OUT.write_text(html, encoding="utf-8")
print(OUT)
