# Skillmap notes (hand-maintained)

build-skillmap.py never touches this file. The generated index is skillmap.md; grep both together.
Skill root: the library folder (the one holding skillmap.md). To use a skill: grep skillmap.md, Read the SKILL.md at the listed path, follow it. Paths a skill mentions are relative to that skill's own folder.

## Planning and workflow
- icm-architect: designing a process or knowledge body into an ICM workspace (folders = agent architecture), or restructuring a folder, repo or vault that way.
- planning-with-files: long multi-step agent work that needs task_plan.md / findings.md / progress.md on disk, surviving context resets. Translated variants live under planning-with-files/skills/i18n (ar, de, es, zh, zht). Tool-specific copies (.codex, .cursor and similar) are ignored.
- 100x (repos/100x-engineer-skill): Tier 3, user-triggered only. Turns one brief into a finished, judged, screenshot-proven prototype (modes: mockup, overnight, wrapup, grind, bakeoff, status). Keeps its own `.100x/` state and decides alone while the owner is away; conflicts with karpathy-guidelines. Needs its CLI (`npm install -g`), not installed: ask first. Also ships standalone/prove-it.

## Caveman family (output style and token-lean workflow)
- Repo version under repos/caveman/skills/ is the newer one; prefer it over any older caveman, caveman-commit, caveman-compress, caveman-help or caveman-review copy in local/. Plugin copies under caveman/plugins/ are ignored.
- Builders: lean-build, surgical-patch, safe-refactor, migration. Debugger: investigate-first. Checker: verify-and-stop.
- Do not use by default: i-have-adhd (conflicts with caveman), cavecrew (needs agent types that are not installed). caveman-compress is a one-off tool; use it only when asked.
- megacave and ultracave trigger only on their own commands.

## Video and frontend design
- video-shotcraft: cinematic product videos from a frontend project or page with Remotion, real captures, shot cards, beat sync.
- design-taste-frontend (repo taste-skill) is NEWER and unrelated to the older taste, taste-application and taste-distillation video-style skills. Keep both.
- Video catalog: video/VIDEO-SKILLS.md, grouped by category (frameworks-toolkits, promo-demos, explainers, editing, shorts-social, avatars, stories-animation, motion-graphics, scripts-learning, music-videos). Grep it for a keyword; do not read it whole. Some picks wrap paid APIs (for example HeyGen), so ask the user before using one that spends money. Other non-curated clones sit in those folders; use them only if the catalog has no fit.

## Obsidian
- obsidian-skills repo: defuddle (HTML to Markdown), json-canvas, knap (templated note rendering), obsidian-bases, obsidian-cli, obsidian-headless (Sync/Publish on a server), obsidian-markdown.

## Personas and thinking frameworks (nuwa-skill)
- Source descriptions are in Chinese. Persona skills trigger only on explicit request ("use X's perspective"); they are not general-purpose.
- huashu-nuwa creates new persona skills from a person name or vague need. Examples live in nuwa-skill/examples/.

## Marketing (marketingskills)
- About 53 standalone skills (ab-testing, ads, cro, seo-audit, pricing, launch and so on). They overlap with older marketing-campaign and marketing-agent skills and the SEO section; these are newer.

## Security: bug bounty and red team (Claude-BugHunter) - AUTHORIZED TESTING ONLY
- WARNING: use these only on targets you are explicitly authorized to test (bug bounty scope, written pen-test or red-team engagement). Never run against third-party systems without permission.
- Entry points: bug-bounty, bb-methodology, hunt-dispatch. hunt-* skills cover one vulnerability class each; the rest cover recon, methodology, reporting and platform attack chains.
- Complements the older Security and compliance skills.

## References only (no skills to load)
- awesome-agent-skills: curated awesome-list; browse repos/awesome-agent-skills/README.md for links to find new skills.
- three.js: reference repo with no SKILL.md. For three.js work read AGENTS.md and llms.txt at the repo root, then docs/ (API), manual/ (guides) and examples/.

## Remotion (official skills)
- Start with remotion-best-practices: it is the router for all Remotion skills.
- The older monolithic remotion-best-practices (with rules/) and remotion-video-creation are superseded by the repo versions; prefer the repo paths.
- The repo's .agents/skills/ (about 68 maintainer-internal skills) is not for general use. Full docs are in the repo at packages/docs.

## claude-skills (alirezarezvani)
- About 500 skills across domains: engineering, engineering-team, marketing-skill, c-level-advisor, ra-qm-team, c-level-agents, product-team, productivity, research, compliance-os, project-management, finance, commercial, business-operations, business-growth, marketing, research-ops, agent-launcher, markdown-html, video, loop-library.
- Do not read a whole index. Grep skillmap.md (section repos/claude-skills) for a keyword, then Read the matching SKILL.md.
- Path pattern: repos/claude-skills/<domain>/<name>/SKILL.md.

## Duplicates
- Identical copies are hidden from skillmap.md and listed in skillmap-dupes.md. The "Duplicate names" footer of skillmap.md lists names whose copies differ; the section below says which copy to use. For a name not yet reviewed there, prefer the newest repo version unless a note above says otherwise.

## Same name, different content: which copy to use

Reviewed 2026-12-06 (165 groups). Use the kept path by default; the other copies stay on disk (git clones) and stay in skillmap.md. "different skills" means unrelated skills that share a name: pick by what each does.

- `100x`: keep `repos/100x-engineer-skill/skills/100x/SKILL.md`; canonical skills/ copy; plugin copy near-identical mirror
- `ad-creative`: keep `repos/marketingskills/skills/ad-creative/SKILL.md`; original repo, most complete (474 lines); others shorter forks/stub
- `agent-introspection-debugging`: keep `repos/ECC/skills/agent-introspection-debugging/SKILL.md`; canonical skills/ over .agents mirror, near-identical
- `agent-sort`: keep `repos/ECC/skills/agent-sort/SKILL.md`; canonical skills/ over .agents mirror, near-identical
- `agentic-engineering`: keep `repos/ECC/skills/agentic-engineering/SKILL.md`; canonical and fuller than .kiro mirror
- `api-design`: keep `repos/ECC/skills/api-design/SKILL.md`; canonical skills/ over mirrors, near-identical
- `article-writing`: keep `repos/ECC/skills/article-writing/SKILL.md`; canonical skills/ over mirrors, near-identical
- `autonomous-loops`: keep `repos/ECC/skills/autonomous-loops/SKILL.md`; canonical and slightly fuller than .kiro mirror
- `backend-patterns`: keep `repos/ECC/skills/backend-patterns/SKILL.md`; canonical skills/ over mirrors, near-identical
- `baocut`: keep `video/editing/baocut/skills/baocut/SKILL.md`; real skill (256 lines); other is a test fixture stub
- `benchmark-methodology`: keep `repos/ECC/skills/benchmark-methodology/SKILL.md`; canonical skills/ over .agents mirror, near-identical
- `brainstorming`: keep `plugins/superpowers/skills/brainstorming/SKILL.md`; full superpowers skill; openmotion copy is a 43-line stub
- `brand-discovery`: keep `repos/ECC/skills/brand-discovery/SKILL.md`; canonical skills/ over .agents mirror, near-identical
- `brand-guidelines`: keep `repos/claude-skills/marketing-skill/skills/brand-guidelines/SKILL.md`; fuller (93 vs 42 lines) than openmotion stub
- `brand-voice`: different skills; `repos/claude-howto/03-skills/brand-voice/SKILL.md` = brand voice/tone guideline enforcement; `repos/ECC/skills/brand-voice/SKILL.md` = builds writing style profile from real posts (.agents copy mirrors it)
- `bun-runtime`: keep `repos/ECC/skills/bun-runtime/SKILL.md`; canonical skills/ over mirrors, identical content
- `captions-overlay`: keep `repos/hyperframes/.agents/skills/captions-overlay/SKILL.md`; original hyperframes repo; reelmimic is a derived variant
- `caveman-commit`: keep `repos/caveman/skills/caveman-commit/SKILL.md`; repo copy (a locally merged variant may differ; the repo copy is the supported one)
- `caveman-compress`: keep `repos/caveman/skills/caveman-compress/SKILL.md`; repo copy (a locally merged variant may differ; the repo copy is the supported one)
- `caveman-help`: keep `repos/caveman/skills/caveman-help/SKILL.md`; repo copy (a locally merged variant may differ; the repo copy is the supported one)
- `caveman-review`: keep `repos/caveman/skills/caveman-review/SKILL.md`; repo copy (a locally merged variant may differ; the repo copy is the supported one)
- `caveman-stats`: keep `repos/caveman/skills/caveman-stats/SKILL.md`; canonical skills/ over plugin mirror, near-identical
- `caveman`: keep `repos/caveman/skills/caveman/SKILL.md`; repo copy (a locally merged variant may differ; the repo copy is the supported one)
- `churn-prevention`: keep `repos/marketingskills/skills/churn-prevention/SKILL.md`; original repo, more complete (434 vs 240 lines)
- `code-tour`: keep `repos/ECC/skills/code-tour/SKILL.md`; more complete (254 vs 140 lines), original source
- `codebase-onboarding`: keep `repos/ECC/skills/codebase-onboarding/SKILL.md`; far more complete (234 vs 84 lines)
- `coding-standards`: keep `repos/ECC/skills/coding-standards/SKILL.md`; canonical skills/ over mirrors, near-identical
- `cold-email`: keep `repos/marketingskills/skills/cold-email/SKILL.md`; original repo; 92% similar to fork, fork slightly longer
- `competitive-platform-analysis`: keep `repos/ECC/skills/competitive-platform-analysis/SKILL.md`; canonical skills/ over .agents mirror, near-identical
- `competitive-report-structure`: keep `repos/ECC/skills/competitive-report-structure/SKILL.md`; canonical skills/ over .agents mirror, near-identical
- `content-engine`: keep `repos/ECC/skills/content-engine/SKILL.md`; repo copy (a locally merged variant may differ; the repo copy is the supported one)
- `content-hash-cache-pattern`: keep `repos/ECC/skills/content-hash-cache-pattern/SKILL.md`; canonical skills/ over .kiro mirror, near-identical
- `content-strategy`: keep `repos/marketingskills/skills/content-strategy/SKILL.md`; original repo, more complete (444 vs 146 lines)
- `copy-editing`: keep `repos/marketingskills/skills/copy-editing/SKILL.md`; original repo, more complete (491 vs 240 lines)
- `copywriting`: keep `repos/marketingskills/skills/copywriting/SKILL.md`; original repo, most complete; openmotion is a 43-line stub
- `cpp-coding-standards`: keep `repos/ECC/skills/cpp-coding-standards/SKILL.md`; canonical skills/ over .kiro mirror, near-identical
- `cpp-testing`: keep `repos/ECC/skills/cpp-testing/SKILL.md`; canonical skills/ over .kiro mirror, near-identical
- `crosspost`: keep `repos/ECC/skills/crosspost/SKILL.md`; canonical and fuller (123 vs 111 lines) than .agents
- `cut-the-curve`: keep `repos/hyperframes/.agents/skills/cut-the-curve/SKILL.md`; original hyperframes repo; reelmimic copy near-identical
- `database-migrations`: keep `repos/ECC/skills/database-migrations/SKILL.md`; canonical and fuller (502 vs 420 lines) than .kiro
- `deck-guizang-editorial`: keep `video/frameworks-toolkits/openmotion/library/design/skills/deck-guizang-editorial/SKILL.md`; skills/ folder is the loadable one; templates copy is variant
- `deck-open-slide-canvas`: keep `video/frameworks-toolkits/openmotion/library/design/skills/deck-open-slide-canvas/SKILL.md`; skills/ folder is the loadable one; templates copy is variant
- `deck-swiss-international`: keep `video/frameworks-toolkits/openmotion/library/design/skills/deck-swiss-international/SKILL.md`; skills/ folder is the loadable one; templates copy is variant
- `deep-research`: keep `repos/ECC/skills/deep-research/SKILL.md`; canonical, newer wording, fuller than .agents/.kiro mirrors
- `deployment-patterns`: keep `repos/ECC/skills/deployment-patterns/SKILL.md`; canonical skills/ over .kiro mirror, near-identical
- `design-system`: different skills; `repos/claude-skills/markdown-html/skills/design-system/SKILL.md` = brand settings setup for markdown-to-HTML output; `repos/ECC/skills/design-system/SKILL.md` = generate or audit a design system from a codebase
- `design-taste-frontend`: keep `repos/taste-skill/skills/taste-skill/SKILL.md`; original repo; openmotion copy is 1233-line bundled variant
- `django-patterns`: keep `repos/ECC/skills/django-patterns/SKILL.md`; canonical skills/ over .kiro mirror, near-identical
- `django-security`: keep `repos/ECC/skills/django-security/SKILL.md`; canonical and fuller (641 vs 590 lines) than .kiro
- `dmux-workflows`: keep `repos/ECC/skills/dmux-workflows/SKILL.md`; canonical and fuller (197 vs 144 lines) than .agents
- `docker-patterns`: keep `repos/ECC/skills/docker-patterns/SKILL.md`; canonical and far fuller (559 vs 376 lines) than .kiro
- `documentation-lookup`: keep `repos/ECC/skills/documentation-lookup/SKILL.md`; canonical skills/ over mirrors, identical content
- `e2e-testing`: keep `repos/ECC/skills/e2e-testing/SKILL.md`; canonical skills/ over mirrors, near-identical
- `edit-premiere-project`: keep `video/editing/Adobe_Premiere_Pro_MCP/plugins/premiere-pro-mcp/skills/edit-premiere-project/SKILL.md`; fuller (35 vs 12 lines), covers install and verify too
- `eval-harness`: keep `repos/ECC/skills/eval-harness/SKILL.md`; canonical and fuller (305 vs 236 lines) than .agents
- `exa-search`: keep `repos/ECC/skills/exa-search/SKILL.md`; canonical skills/ copy beats mirror folders
- `explainer-video`: different skills; `video/editing/baocut/skills/baocut/built-in-skills/explainer-video/SKILL.md` = Chinese craft page for knowledge explainer videos in baocut; `video/editing/OpenChatCut/src/agent/skills/explainer-video/SKILL.md` = English workflow to turn topic/script into finished explainer video in OpenChatCut
- `fal-ai-media`: keep `repos/ECC/skills/fal-ai-media/SKILL.md`; canonical skills/ copy beats mirror folders
- `fastapi-patterns`: keep `repos/ECC/skills/fastapi-patterns/SKILL.md`; canonical copy is longer and more complete than the kiro mirror
- `ffmpeg`: keep `video/frameworks-toolkits/agent-video-toolkit/.claude/skills/ffmpeg/SKILL.md`; original toolkit; copies differ only in one repo URL
- `figma`: keep `repos/hyperframes/skills/figma/SKILL.md`; original hyperframes repo copy over reelmimic fork
- `frontend-design`: different skills; `video/frameworks-toolkits/openmotion/library/design/skills/frontend-design/SKILL.md` = production-grade frontend UI with triggers, openmotion; `video/stories-animation/reelmimic/.claude/skills/frontend-design/SKILL.md` = distinctive visual-design guidance, aesthetic direction and typography, reelmimic
- `frontend-patterns`: keep `repos/ECC/skills/frontend-patterns/SKILL.md`; canonical skills/ copy beats mirror folders
- `frontend-slides`: different skills; `repos/ECC/skills/frontend-slides/SKILL.md` = ECC HTML slides from scratch or PPT conversion (.agents/.cursor are mirrors); `video/frameworks-toolkits/openmotion/library/design/skills/frontend-slides/SKILL.md` = short openmotion animated HTML slide skill with style previews; `video/frameworks-toolkits/openmotion/library/design/templates/frontend-slides/SKILL.md` = openmotion template: AI-workflow 101 example deck
- `full-page-screenshot`: keep `repos/claude-skills/engineering/skills/full-page-screenshot/SKILL.md`; far more complete than the 42-line openmotion stub
- `golang-patterns`: keep `repos/ECC/skills/golang-patterns/SKILL.md`; canonical copy is 681 lines vs 227 in kiro mirror
- `golang-testing`: keep `repos/ECC/skills/golang-testing/SKILL.md`; canonical copy is 721 lines vs 332 in kiro mirror
- `gsap-core`: keep `video/frameworks-toolkits/openmotion/library/design/skills/gsap-core/SKILL.md`; repo copy (a locally merged variant may differ; the repo copy is the supported one)
- `gsap-frameworks`: keep `video/frameworks-toolkits/openmotion/library/design/skills/gsap-frameworks/SKILL.md`; repo copy (a locally merged variant may differ; the repo copy is the supported one)
- `gsap-performance`: keep `video/frameworks-toolkits/openmotion/library/design/skills/gsap-performance/SKILL.md`; repo copy (a locally merged variant may differ; the repo copy is the supported one)
- `gsap-plugins`: keep `video/frameworks-toolkits/openmotion/library/design/skills/gsap-plugins/SKILL.md`; repo copy (a locally merged variant may differ; the repo copy is the supported one)
- `gsap-react`: keep `video/frameworks-toolkits/openmotion/library/design/skills/gsap-react/SKILL.md`; repo copy (a locally merged variant may differ; the repo copy is the supported one)
- `gsap-scrolltrigger`: keep `video/frameworks-toolkits/openmotion/library/design/skills/gsap-scrolltrigger/SKILL.md`; repo copy (a locally merged variant may differ; the repo copy is the supported one)
- `gsap-timeline`: keep `video/frameworks-toolkits/openmotion/library/design/skills/gsap-timeline/SKILL.md`; repo copy (a locally merged variant may differ; the repo copy is the supported one)
- `gsap-utils`: keep `video/frameworks-toolkits/openmotion/library/design/skills/gsap-utils/SKILL.md`; repo copy (a locally merged variant may differ; the repo copy is the supported one)
- `huashu-art-motion`: keep `video/stories-animation/huashu-art-motion/SKILL.md`; standalone repo copy: 158 lines, 36 styles, versus 61-line openmotion stub
- `hyperframes-cli`: keep `repos/hyperframes/skills/hyperframes-cli/SKILL.md`; repo copy (a locally merged variant may differ; the repo copy is the supported one)
- `hyperframes-registry`: keep `repos/hyperframes/skills/hyperframes-registry/SKILL.md`; repo copy (a locally merged variant may differ; the repo copy is the supported one)
- `hyperframes`: keep `repos/hyperframes/skills/hyperframes/SKILL.md`; repo copy (a locally merged variant may differ; the repo copy is the supported one)
- `image-gen`: different skills; `video/editing/OpenChatCut/src/agent/skills/image-gen/SKILL.md` = image generation via submit_image with Fal, gpt-image-2, MiniMax, Grok providers; `video/explainers/Raven/demos/skill_retrieval/skills/image-gen/SKILL.md` = image generation via Nano Banana (Gemini) on OpenRouter
- `img2threejs`: keep `repos/img2threejs/SKILL.md`; upstream v2.0.1 is newer than local v1.2.0
- `investor-materials`: keep `repos/ECC/skills/investor-materials/SKILL.md`; canonical skills/ copy beats mirror folders
- `investor-outreach`: keep `repos/ECC/skills/investor-outreach/SKILL.md`; canonical copy; .cursor mirror is shorter and lacks voice handling
- `java-coding-standards`: keep `repos/ECC/skills/java-coding-standards/SKILL.md`; canonical skills/ copy beats mirror folders
- `jpa-patterns`: keep `repos/ECC/skills/jpa-patterns/SKILL.md`; canonical skills/ copy beats mirror folders
- `knowledge-ops`: different skills; `repos/claude-skills/business-operations/skills/knowledge-ops/SKILL.md` = writing and cleaning SOPs and runbooks; `repos/ECC/skills/knowledge-ops/SKILL.md` = knowledge base ingestion, sync and retrieval across storage layers
- `kotlin-patterns`: keep `repos/ECC/skills/kotlin-patterns/SKILL.md`; canonical skills/ copy beats mirror folders
- `kotlin-testing`: keep `repos/ECC/skills/kotlin-testing/SKILL.md`; canonical skills/ copy beats mirror folders
- `lemo-opuscar`: keep `repos/lemo-opuscar/plugin/skills/lemo-opuscar/SKILL.md`; repo copy (a locally merged variant may differ; the repo copy is the supported one)
- `line-art-animation`: keep `video/frameworks-toolkits/line-art-animation/skills/line-art-animation/SKILL.md`; full 104-line skill; the root SKILL.md is an 8-line stub
- `ll-video-decomposer`: keep `video/scripts-learning/ll-video-decomposer/codex/ll-video-decomposer/SKILL.md`; generic copy; workbuddy variant only adds WorkBuddy Python notes
- `market-research`: different skills; `repos/claude-skills/research-ops/skills/market-research/SKILL.md` = market sizing TAM/SAM/SOM and survey sample sizes; `repos/ECC/skills/market-research/SKILL.md` = competitive analysis, investor due diligence, industry intel (.agents/.cursor mirrors)
- `marketing-ideas`: keep `repos/marketingskills/skills/marketing-ideas/SKILL.md`; original marketingskills repo over claude-skills fork
- `marketing-psychology`: keep `repos/marketingskills/skills/marketing-psychology/SKILL.md`; original repo, 455 lines, most complete; others are forks or stub
- `mcp-dependency-review`: keep `repos/ECC/skills/mcp-dependency-review/SKILL.md`; canonical skills/ copy beats mirror folders
- `mcp-server-patterns`: keep `repos/ECC/skills/mcp-server-patterns/SKILL.md`; canonical skills/ copy beats mirror folders
- `media-use`: keep `repos/hyperframes/skills/media-use/SKILL.md`; repo copy (a locally merged variant may differ; the repo copy is the supported one)
- `merge`: different skills; `repos/claude-skills/engineering/agenthub/skills/merge/SKILL.md` = land winning AgentHub branch, archive others, clean worktrees; `repos/remotion/.agents/skills/merge/SKILL.md` = wait for Remotion PR to be mergeable, handle conflicts, merge
- `mle-workflow`: keep `repos/ECC/skills/mle-workflow/SKILL.md`; canonical skills/ copy beats mirror folders
- `motion-design`: different skills; `video/explainers/mortiflix-oss/pipelines/_shared/skills/motion-design/SKILL.md` = motion design video craft: style frames, layout, type; `video/frameworks-toolkits/openmotion/library/design/skills/motion-design/SKILL.md` = 450-line motion craft for briefs, beat maps, continuity
- `motion-graphics`: different skills; `video/editing/baocut/skills/baocut/built-in-skills/motion-graphics/SKILL.md` = Chinese skill for backgrounds, titles, lower-thirds on video in baocut; `video/stories-animation/reelmimic/.claude/skills/motion-graphics/SKILL.md` = HyperFrames design-led motion graphics: kinetic type, charts, maps, overlays
- `music`: different skills; `video/editing/OpenChatCut/src/agent/skills/music/SKILL.md` = short music generation skill in OpenChatCut; `video/explainers/mortiflix-oss/pipelines/_shared/skills/music/SKILL.md` = Strudel-based music engine for songs and video scores
- `nestjs-patterns`: keep `repos/ECC/skills/nestjs-patterns/SKILL.md`; canonical skills/ copy beats mirror folders
- `nextjs-turbopack`: keep `repos/ECC/skills/nextjs-turbopack/SKILL.md`; canonical copy is newest and most complete
- `painted-animation`: keep `video/music-videos/claude-mv-skill/skills/painted-animation/SKILL.md`; most complete: adds music-video intake; other two near-identical
- `paywall-upgrade-cro`: keep `repos/claude-skills/marketing-skill/skills/paywall-upgrade-cro/SKILL.md`; far more complete than the 43-line openmotion stub
- `pixel2motion`: keep `video/frameworks-toolkits/vibe-motion--skills/pixel2motion/SKILL.md`; source repo copy; both identical except quoting of description
- `plan-canvas`: keep `repos/ECC/skills/plan-canvas/SKILL.md`; canonical skills/ copy beats mirror folders
- `planning-with-files`: keep `repos/planning-with-files/skills/planning-with-files/SKILL.md`; canonical skills/ copy, newest and longest; others are tool mirrors
- `ponytail-audit`: keep `repos/ponytail/skills/ponytail-audit/SKILL.md`; repo copy (a locally merged variant may differ; the repo copy is the supported one)
- `ponytail-debt`: keep `repos/ponytail/skills/ponytail-debt/SKILL.md`; repo copy (a locally merged variant may differ; the repo copy is the supported one)
- `ponytail-gain`: keep `repos/ponytail/skills/ponytail-gain/SKILL.md`; repo copy (a locally merged variant may differ; the repo copy is the supported one)
- `ponytail-help`: keep `repos/ponytail/skills/ponytail-help/SKILL.md`; repo copy (a locally merged variant may differ; the repo copy is the supported one)
- `ponytail-review`: keep `repos/ponytail/skills/ponytail-review/SKILL.md`; repo copy (a locally merged variant may differ; the repo copy is the supported one)
- `ponytail`: keep `repos/ponytail/skills/ponytail/SKILL.md`; repo copy (a locally merged variant may differ; the repo copy is the supported one)
- `postgres-patterns`: keep `repos/ECC/skills/postgres-patterns/SKILL.md`; canonical skills/ copy beats .kiro mirror
- `ppt-keynote`: different skills; `video/frameworks-toolkits/openmotion/library/design/skills/ppt-keynote/SKILL.md` = generic Keynote-style slide skill; `video/frameworks-toolkits/openmotion/library/design/templates/ppt-keynote/SKILL.md` = specific logistics operating-model consulting deck template
- `product-capability`: keep `repos/ECC/skills/product-capability/SKILL.md`; canonical skills/ copy; .agents mirror differs by 3 lines
- `programmatic-seo`: keep `repos/marketingskills/skills/programmatic-seo/SKILL.md`; original repo over claude-skills fork; fork longer but a derivative
- `python-patterns`: keep `repos/ECC/skills/python-patterns/SKILL.md`; canonical copy, far more complete than .kiro (752 vs 429 lines)
- `python-testing`: keep `repos/ECC/skills/python-testing/SKILL.md`; canonical copy, far more complete than .kiro (826 vs 498 lines)
- `pytorch-patterns`: keep `repos/ECC/skills/pytorch-patterns/SKILL.md`; canonical skills/ copy; .kiro mirror differs by 5 lines
- `react-patterns`: keep `repos/ECC/skills/react-patterns/SKILL.md`; canonical skills/ copy; .kiro mirror differs by 5 lines
- `react-testing`: keep `repos/ECC/skills/react-testing/SKILL.md`; canonical skills/ copy; .kiro mirror differs by 3 lines
- `release`: different skills; `repos/remotion/.agents/skills/release/SKILL.md` = Remotion project release procedure; `video/stories-animation/gflow-cli/skills/release/SKILL.md` = gflow-cli release (bump, changelog, tag, back-merge)
- `remotion-best-practices`: keep `repos/remotion/packages/skills/skills/remotion-best-practices/SKILL.md`; repo copy (a locally merged variant may differ; the repo copy is the supported one)
- `remotion-captions`: keep `repos/remotion/packages/skills/skills/remotion-captions/SKILL.md`; original remotion repo over video bundle copy; 2-line diff
- `remotion-create`: keep `repos/remotion/packages/skills/skills/remotion-create/SKILL.md`; original remotion repo over video bundle copy; small diff
- `remotion-docs`: keep `repos/remotion/packages/skills/skills/remotion-docs/SKILL.md`; original remotion repo over video bundle copy; 2-line diff
- `remotion-elements`: keep `repos/remotion/packages/skills/skills/remotion-elements/SKILL.md`; original remotion repo over video bundle copy; small diff
- `remotion-interactivity`: keep `repos/remotion/packages/skills/skills/remotion-interactivity/SKILL.md`; original remotion repo over video bundle copy; small diff
- `remotion-license`: keep `repos/remotion/packages/skills/skills/remotion-license/SKILL.md`; original remotion repo; more complete (37 vs 16 lines)
- `remotion-markup`: keep `repos/remotion/packages/skills/skills/remotion-markup/SKILL.md`; original remotion repo over video bundle copy; small diff
- `remotion-render`: keep `repos/remotion/packages/skills/skills/remotion-render/SKILL.md`; original remotion repo over video bundle copy; 2-line diff
- `remotion-to-hyperframes`: keep `repos/hyperframes/skills/remotion-to-hyperframes/SKILL.md`; repo copy (a locally merged variant may differ; the repo copy is the supported one)
- `remotion-topic-explainer`: keep `video/shorts-social/remotion-cuongit-template/.agents/skills/remotion-topic-explainer/SKILL.md`; English and more complete (251 lines); .claude copy is shorter Vietnamese version
- `remotion`: different skills; `video/frameworks-toolkits/agent-video-toolkit/.claude/skills/remotion/SKILL.md` = toolkit-specific Remotion patterns (transitions, shared components); `video/frameworks-toolkits/openmotion/library/design/skills/remotion/SKILL.md` = short generic Remotion intro stub for openmotion
- `reverse-any-video`: keep `repos/hyperframes/skills/reverse-any-video/SKILL.md`; repo copy (a locally merged variant may differ; the repo copy is the supported one)
- `rust-patterns`: keep `repos/ECC/skills/rust-patterns/SKILL.md`; canonical skills/ copy; .kiro mirror differs by 7 lines
- `rust-testing`: keep `repos/ECC/skills/rust-testing/SKILL.md`; canonical skills/ copy; .kiro mirror differs by 5 lines
- `search-first`: keep `repos/ECC/skills/search-first/SKILL.md`; canonical skills/ copy, newer frontmatter; .kiro mirror older
- `security-review`: keep `repos/ECC/skills/security-review/SKILL.md`; canonical copy; .agents near identical, .kiro shorter
- `sentry-get-started`: keep `repos/sentry-agent-plugin/skills/sentry-get-started/SKILL.md`; repo copy (a locally merged variant may differ; the repo copy is the supported one)
- `seo-audit`: keep `repos/marketingskills/skills/seo-audit/SKILL.md`; original marketingskills over claude-skills fork; claude-seo copy is scored full-site audit
- `seo-image-gen`: keep `repos/claude-seo/skills/seo-image-gen/SKILL.md`; canonical skills/ copy; extensions/banana copy is the add-on variant
- `seo`: keep `repos/claude-seo/skills/seo/SKILL.md`; full SEO suite orchestrator (344 lines); ECC copy is compact 156-line variant
- `site-architecture`: keep `repos/marketingskills/skills/site-architecture/SKILL.md`; original marketingskills over claude-skills fork; similar size
- `skill-host-compat`: keep `repos/ECC/skills/skill-host-compat/SKILL.md`; canonical skills/ copy; .agents mirror differs by few lines
- `slideshow`: keep `repos/hyperframes/skills/slideshow/SKILL.md`; original hyperframes repo; reelmimic copy is bundled older 531-line variant
- `sound-effects`: different skills; `video/avatars/avatar-skills/sound-effects/SKILL.md` = generates SFX audio via Stable Audio on Replicate; `video/editing/motion-graphics/skills/sound-effects/SKILL.md` = measured sound pass for motion-graphics videos
- `springboot-patterns`: keep `repos/ECC/skills/springboot-patterns/SKILL.md`; canonical skills/ copy; .kiro mirror differs by 12 lines
- `springboot-security`: keep `repos/ECC/skills/springboot-security/SKILL.md`; canonical skills/ copy; .kiro mirror differs by 10 lines
- `strategic-compact`: keep `repos/ECC/skills/strategic-compact/SKILL.md`; canonical copy, most complete (159 lines vs 123 and 148)
- `swift-actor-persistence`: keep `repos/ECC/skills/swift-actor-persistence/SKILL.md`; canonical skills/ copy; .kiro mirror differs by 9 lines
- `swift-protocol-di-testing`: keep `repos/ECC/skills/swift-protocol-di-testing/SKILL.md`; canonical skills/ copy; .kiro mirror differs by 6 lines
- `tdd-workflow`: keep `repos/ECC/skills/tdd-workflow/SKILL.md`; canonical copy, most complete (595 lines, 23KB)
- `terraform-patterns`: keep `repos/ECC/skills/terraform-patterns/SKILL.md`; more complete (484 vs 287 lines), adds OpenTofu
- `ui-canvas`: keep `repos/ECC/skills/ui-canvas/SKILL.md`; canonical skills/ copy; .agents mirror differs by 2 lines
- `ui-ux-pro-max`: keep `video/frameworks-toolkits/openmotion/library/design/skills/ui-ux-pro-max/SKILL.md`; repo copy (a locally merged variant may differ; the repo copy is the supported one)
- `unified-memory`: keep `repos/ECC/skills/unified-memory/SKILL.md`; canonical skills/ copy; .agents and .cursor mirrors near identical
- `verification-loop`: keep `repos/ECC/skills/verification-loop/SKILL.md`; canonical copy, newest six-phase version
- `video-editing`: keep `repos/ECC/skills/video-editing/SKILL.md`; repo copy (a locally merged variant may differ; the repo copy is the supported one)
- `video-production`: different skills; `video/editing/baocut/skills/baocut/built-in-skills/video-production/SKILL.md` = Chinese baocut end-to-end video production workflow; `video/stories-animation/gflow-cli/skills/video-production/SKILL.md` = gflow-cli finished-video workflow (plugins/gflow copy is same, 606-line diff vs baocut)
- `video-structure-analyzer`: keep `video/scripts-learning/viral-video-decomposer/skill/SKILL.md`; same description, more complete (198 vs 111 lines)
- `x-api`: keep `repos/ECC/skills/x-api/SKILL.md`; canonical skills/ copy, fuller than .agents (245 vs 231 lines)
