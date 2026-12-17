# What each setup revision changed

*Moved verbatim from [SETUP.md](../SETUP.md) §8 on 2026-12-17, when that file passed 800 lines. A re-run of
setup reads this to learn what a project set up against an older `setup-revision:` is missing; the newest
revision is first. Add each new revision here, not to SETUP.md.*

What each revision changed, so a re-run knows what the project's docs are missing:

- **16 (2026-11-25): release 0.1.15 facts, and the capability page.** GraphCode 0.1.15 supports Unreal
  Engine 5.7 and 5.8 (one download per engine). The trial lasts 21 days; Core, Shape and Integrate are
  free for personal use. Contact is admin@graphcode.dev. New step 2b: tell the person what GraphCode can
  and cannot do, and the workaround for each gap, from `Docs/Guides/CAPABILITY-MAP.md`. Add its route to
  the project's agent guide and the matching checklist line. Activation: a trial needs only an email; the
  first change emails a code that goes in the `code =` line (revision 15's `code = 000000` is gone).
- **15 (2026-10-20): activation is a file Apply checks.** Step 2a fills
  `%USERPROFILE%\.graphcode\activation.txt` for the person (first shipped as `%LOCALAPPDATA%\GraphCode\`,
  superseded the same day; projects never recorded the path) and follows Apply's reply when it refuses.
  Replace any recorded "unsupported — activation unavailable" status; keep email and code out of
  project docs.
- **14 (2026-10-18): customer-access status without collecting credentials.** Add the step 2a
  checklist entry and route to existing project agent docs. Check installed status and capabilities
  before offering trial/purchase activation; keep browser verification with the person and secrets
  out of chat/docs. Record unsupported or deferred access honestly. Follow installed help for later
  sign-out or PC removal without resetting trial history or releasing a fifteen-minute reservation
  early. This guidance does not ship customer activation or native licence enforcement.
- **13 (2026-10-03): game-specific generated UI art and finished water materials.** Apply the
  professional methods distilled in `UI-UX.md` and the step-by-step AI workflow in `UI-TOOLS.md`:
  inspect the game's art, define the screen/layout, generate a complete mockup and palette, refine
  it, then generate its transparent elements, assemble live controls and verify in Unreal. Use ImageGen or authorized online
  generators; do not replace these instructions with a general research assignment. Prefer generated
  artwork over generic hand-crafted approximations; keep text, layout and interaction live and
  verify art fidelity in the running game. This refines revision 8's optional-artwork guidance.
  Route water work to `WATER.md`, especially optical depth, reflections, flowing normals and foam;
  finish one moving section before expansion. Use `TEXTURE-VARIATION.md` for repetition and surface
  imperfections, and `CONTENT.md` for Blendkit generators/materials delivered through Integrate.
  Update existing agent routes without copying these guides or replacing the project's art direction.

- **11 (2026-09-28): exceptional craft, coherent theme and complete inspection across media.** Follow
  `ASSET-QUALITY.md`: go beyond minimum detail with purposeful craft unless simplicity is explicitly
  requested; simple forms and straight edges need an explicit design reason. Plan theme-consistent
  enhancements and render coverage for every seam, connection and detail. Inspect and repair
  throughout production, re-render changes, and judge the whole asset alongside its environment.
  Apply the same quality bar to animation, VFX, UI, audio and other presentation, validating
  phases, states and transitions through actual playback, listening and interaction.
  Carry the rule and canonical guide link into existing project instructions.
- **10 (2026-09-28): resolve each step before production effort.** Strengthen the research rule
  in the project's agent guide: record the decision, evidence and success check for every
  still-ambiguous step before executing it. `ASSET-QUALITY.md` now requires dedicated part
  references where construction or assembly is unclear, and deliberate `add` join selection
  per connection. Do not teach `join=none` as the default for adding geometry. Link to the
  canonical guides instead of copying their decision tables into the project's instructions.
- **9 (2026-09-28): universal research and planning.** Add `RESEARCH-AND-PLAN.md` to the project's
  agent guide with the rule: extensively research any unfamiliar or complex work, check current
  capabilities, and save a detailed implementation plan before building. The generic template
  applies across every subject. Plans cover sources/findings, approach, dependencies, stages,
  integration, risks and acceptance evidence. Continue authorized implementation after planning;
  research-only and plan-only requests remain within their scope.
- **8 (2026-09-28): game-making and UI guidance.** Add task routes to `DESIGNING.md` and
  `GAMEPLAY.md` for the player experience, choices, mechanics and playtests; require `UI-UX.md`
  before game UI work; route outside design/browser work through `UI-TOOLS.md`. Agents should
  design full screen states and navigation, default to HTML/CSS with generated artwork through
  tools or authorized service APIs where useful, preserve an existing suitable workflow, and
  prove the result in the target game. Add `GAME-SLICE-EXAMPLE.md` as an optional worked example.
  Preserve the project's chosen style, engine and existing decisions; this is not a request to redesign them.
- **7 (2026-09-28): the asset quality gate.** Add to the project's routing doc, where it is read every
  session: *before making anything a player will see, read `<plugin>/Docs/Guides/ASSET-QUALITY.md`
  and follow it — references, plan, one representative part at final quality, then the rest.* Add
  routes to `ASSET-QUALITY.md`, and to `GARMENT.md` for clothing and armour and `GROOM.md` for hair.
  If the project's quality bar reads *placeholder*, check with the owner whether that is still meant;
  a placeholder is now a labelled blockout with a replacement task, never finished art.
