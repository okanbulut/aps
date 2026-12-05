# Content for the three policy briefs. All facts come from the final report (Bulut et al., 2026).
CITE = ("Bulut, O., Mazzullo, E., Tan, B., Liu, X., McGee, A., &amp; Marchand, J. (2026). "
        "<cite>Identifying Adaptive Problem-Solving Profiles to Mitigate Systemic Barriers in Canada's Labour Market</cite>. "
        "Future Skills Centre.")

PROFILE_ROWS = [("Canada", 21.7, 17.9, 50.9, 9.5), ("Finland", 13.2, 11.3, 63.1, 12.3), ("Germany", 23.0, 14.8, 51.9, 10.4),
                ("Japan", 15.8, 10.6, 58.3, 15.3), ("Norway", 14.9, 13.9, 58.6, 12.6), ("United Kingdom", 25.7, 15.9, 48.7, 9.7)]
NAMES = ["Broadly low", "Near average", "Broadly high", "Very high"]

def legend():
    return ('<ul class="legend" aria-hidden="true">' + "".join(
        f'<li><span class="sw" style="background:var(--p{i+1})"></span>{n}</li>' for i, n in enumerate(NAMES)) + "</ul>")

def stacked_countries():
    rows = []
    for c, *v in PROFILE_ROWS:
        segs = "".join(f'<span class="seg p{i+1}" style="width:{x}%"><span>{x:.0f}</span></span>' for i, x in enumerate(v))
        label = ", ".join(f"{n} {x}%" for n, x in zip(NAMES, v))
        rows.append(f'<div class="srow{" hl" if c == "Canada" else ""}"><span class="lab">{c}</span>'
                    f'<span class="stack" role="img" aria-label="{c}: {label}">{segs}</span></div>')
    return ('<figure class="brief-fig"><figcaption>APS profiles by country (% of adults)</figcaption>' + legend()
            + '<div class="sbars">' + "".join(rows) + '</div><p class="src">Source: final report, Figure 3. PIAAC Cycle 2, adults aged 16 to 65 with scores on all eleven APS indicators.</p></figure>')

def hbars(title, rows, src, approx=()):
    out = []
    for lab, v in rows:
        mark = "≈" if lab in approx else ""
        out.append(f'<div class="hrow"><span class="lab">{lab}</span><span class="bar"><span style="width:{v}%"></span></span><span class="val">{mark}{v:.1f}%</span></div>')
    return f'<figure class="brief-fig"><figcaption>{title}</figcaption><div class="hbars">' + "".join(out) + f'</div><p class="src">{src}</p></figure>'

TEER = [("Management (TEER 0)", 58.7), ("University degree (TEER 1)", 47.5), ("College or apprenticeship, 2 to 3 years (TEER 2)", 27.2),
        ("College or apprenticeship, under 2 years (TEER 3)", 21.9), ("Secondary school (TEER 4)", 23.9), ("No formal education (TEER 5)", 10.0)]

BRIEFS = [
 dict(slug="profiles-not-scores", n=1, audience="For policymakers",
  title="Beyond a single score: adaptive problem solving profiles and adult skills policy",
  short="Beyond a single score",
  desc="Policy brief for policymakers: what four adaptive problem solving profiles mean for adult skills policy in Canada.",
  key="Adaptive problem solving (APS) is better understood as a set of different profiles than as one score. One in five Canadian adults is in a broadly low profile, and Canada trails Finland, Japan and Norway. APS was linked to how well people's skills fit their jobs, and employers ask for it unevenly. Policy should aim to align people, tasks and technology, not simply to raise scores.",
  glance=[("21.7%", "of Canadian adults in the broadly low APS profile"), ("9.5%", "in the very high profile, the smallest share of the six countries"), ("30.2% → 35.6%", "of Canadian job postings asking for APS, 2021 to 2025")],
  found=[
   ("Four profiles, not one scale.", "Across Canada, Finland, Germany, Japan, Norway and the United Kingdom, adults fell into four APS profiles: broadly low, near average with a social weakness, broadly high and very high. The profiles differ in their pattern of cognitive, metacognitive, social, digital and contextual strengths, not only in overall level."),
   ("Canada has more adults at the low end than top performers.", "Just over half of Canadian adults (50.9%) were in the broadly high profile. But Canada had a larger broadly low share than Finland, Japan and Norway, the largest near average share and the smallest very high share of the six countries."),
   ("Some groups are more often in the broadly low profile.", "Adults born outside Canada (25.5% vs 19.4% of those born in Canada) and Indigenous respondents (28.0% vs 20.8%) were more often in the broadly low profile. Men and women had similar distributions."),
   ("APS was linked to work and health outcomes.", "Profile membership was among the most important predictors of problem solving at work, skills match, qualification match, current work situation and general health. It was not used to predict employment status, life satisfaction or social trust."),
   ("Demand is uneven and rising modestly.", "Over five years, 58.7% of management postings asked for APS, compared with 10.0% of postings needing no formal education. The overall share rose from 30.2% in 2021 to 35.6% in 2025; after adjusting for longer postings and changing sources, the rise is about 1.4 to 5.4 percentage points."),
  ],
  figure="countries",
  means_title="What this means for policy",
  means=[
   ("Look beyond individual skill levels.", "Consider how workers' abilities fit the demands of their jobs, the learning opportunities they have and the technologies they are expected to use."),
   ("Use occupational demand to target investment.", "Occupation-level patterns of APS demand can show where adult learning investment and evaluation are likely to be most valuable."),
   ("Test before scaling.", "The evidence shows where to look, not which supports work. Profile informed programs should be piloted and evaluated before they are rolled out."),
   ("Plan for AI.", "As AI takes on searching, generating and analysing, the parts of problem solving that stay with people, especially monitoring and evaluating solutions, may matter more."),
   ("Close the data gaps.", "Linking workers' APS to the demands of their own jobs, and following adults over time, would show where mismatches create barriers and whether training changes profiles."),
  ],
  limits="These are patterns of association, not causes, and prediction accuracy was modest. Profiles were estimated for adults with scores on all eleven indicators, about a third of PIAAC respondents. Job postings were labelled by AI models without a human check, so exact percentages may be too high; differences between occupations are more reliable. The study does not directly show that APS differences are systemic barriers.",
 ),
 dict(slug="teaching-aps", n=2, audience="For educators and training providers",
  title="Teaching for adaptive problem solving: one approach does not fit every learner",
  short="Teaching for adaptive problem solving",
  desc="Policy brief for educators and training providers: how four adaptive problem solving profiles can inform teaching and training.",
  key="Learners with similar overall problem solving scores can need very different support. Our study found four adaptive problem solving (APS) profiles with distinct strengths and weaknesses. Training providers could pilot approaches matched to these profiles, use labour market demand to decide where APS matters most, and give explicit attention to the metacognitive side of problem solving.",
  glance=[("4", "distinct APS profiles across six countries"), ("11", "APS indicators estimated for each adult, instead of one score"), ("21.7%", "of Canadian adults in the broadly low profile")],
  found=[
   ("APS is more than one skill.", "APS is the ability to reach a goal when a situation changes and no ready method exists. It has three stages (defining the problem, searching for a solution, applying it), each with cognitive work on the problem and metacognitive monitoring of that work, across physical, social and digital environments and work, personal and community contexts."),
   ("Four profiles with different needs.", "The <b>broadly low</b> profile is low on all eleven indicators. The <b>near average</b> profile is close to average overall but has a clear weakness in social problem solving, where it performs much like the broadly low group. The <b>broadly high</b> profile is high and even, with metacognitive and searching strengths. The <b>very high</b> profile is strongest in searching, digital environments, personal contexts and metacognitive application."),
   ("A single score hides these differences.", "Adults with similar overall APS can differ in where they are strong and weak. In Canada, 21.7% of adults were broadly low, 17.9% near average, 50.9% broadly high and 9.5% very high."),
   ("Where APS is demanded.", "Job postings asked for APS most often in natural and applied sciences (48.7%), senior management (40.6%), business, finance and administration (39.4%) and health (36.8%), and least in trades, manufacturing and natural resources (10.7% to 13.7%)."),
  ],
  figure="profiles",
  means_title="What this means for teaching and training",
  means=[
   ("Pilot profile informed approaches.", "Adults in the broadly low profile may benefit from training that builds several parts of APS at once; other profiles may need targeted practice in specific kinds of adaptation. Test whether this works better than general problem solving training."),
   ("Target the weak spot.", "For learners like the near average profile, social problem solving (working with and through other people) is the main gap."),
   ("Make the metacognitive side visible.", "Setting goals, checking understanding, judging whether a plan is feasible and monitoring progress are part of APS, and may matter more as AI handles routine searching and analysis."),
   ("Practise problems that change.", "APS is about revising a plan when conditions shift, so learning tasks should include problems where information is missing at first or changes along the way."),
   ("Use labour market demand.", "Occupational patterns of APS demand can help providers decide where APS development is most relevant to learners' goals."),
  ],
  limits="The profiles suggest hypotheses about training; the study did not test any intervention. It is not yet known whether profiles change over time or whether training can move people between them. Profiles were estimated for adults with scores on all eleven indicators, about a third of PIAAC respondents.",
 ),
 dict(slug="people-tasks-technology", n=3, audience="For employers and labour market analysts",
  title="Matching people, tasks and technology: where Canadian jobs ask for adaptive problem solving",
  short="Matching people, tasks and technology",
  desc="Policy brief for employers and labour market analysts: where Canadian job postings ask for adaptive problem solving and what it means for job design.",
  key="Demand for adaptive problem solving (APS) in Canadian job postings rises with the skill level of the job and varies widely within occupational groups. Workers in higher APS profiles are concentrated in the jobs that ask for it most. What matters may be less how strong a problem solver someone is than whether their abilities fit the job, and how work and technology are organised around them.",
  glance=[("16.2 million", "Canadian job postings analysed, 2021 to 2026"), ("58.7% vs 10.0%", "of management postings vs postings needing no formal education asked for APS"), ("56.9%", "of social and community service worker postings asked for APS, against 32.2% in their broad group")],
  found=[
   ("APS demand follows the skill level of the job.", "From June 2021 to May 2026, 58.7% of management postings and 47.5% of postings for jobs that usually need a university degree asked for APS, compared with 10.0% of postings with no formal education requirement. The pattern held for postings of similar length."),
   ("Broad groups hide large differences.", "In education, law and social, community and government services, 32.2% of postings asked for APS, but 56.9% did for social and community service workers. Sector averages are a poor guide to individual jobs."),
   ("Demand rose modestly.", "The share of postings asking for APS rose from 30.2% in 2021 to 35.6% in 2025. Part of this reflects longer postings and changes in where jobs were advertised; adjusted estimates put the rise at about 1.4 to 5.4 percentage points. The ranking of occupations stayed stable."),
   ("Workers and jobs line up, at the occupation level.", "Almost half (49.8%) of Canadian adults in the very high profile worked in management or university degree jobs, compared with 17.1% of adults in the broadly low profile."),
   ("APS is tied to job fit.", "APS profile was among the most important predictors of the problems people meet at work, skills match, qualification match and current work situation."),
  ],
  figure="teer",
  means_title="What this means for employers and analysts",
  means=[
   ("Design jobs that let people adapt.", "Check whether job design, supervision and workplace learning give workers chances to practise adapting to change, especially in roles that advertise high APS demand."),
   ("Look at the job, not the sector.", "Use detailed occupation data when judging APS demand; broad sector averages can hide the jobs where it is highest."),
   ("Think in terms of fit.", "Hiring and development can ask whether a worker's APS strengths match what the job demands, not only whether their skills are high or low."),
   ("Watch how AI changes the work.", "As AI takes on searching, generating and analysing, track which parts of problem solving stay with people and which workers are helped or left behind."),
  ],
  limits="Job postings were labelled by AI models that could not be checked against human coders, so exact percentages may be too high; differences between occupations and broad trends are more reliable. PIAAC respondents and job postings are not linked, so the comparison shows occupation-level patterns, not whether individual workers fit their own jobs. All results are associations, not causes.",
 ),
]
