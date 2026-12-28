---
name: story-crafter
description: Transform rough drafts into compelling, high-clarity narratives across single paragraphs, 2-minute business pitches, short stories, product documentation, and business statements. Output strict plain text with zero conversational filler or markdown formatting by default. Use when the user asks for storytelling, narrative flow, a stronger hook, or pitch polish, uses shorthand prefixes like story, pitch, narrate, or hook, or includes a context delimiter.
---

# Story Crafter

Turn rough drafts into clear, memorable narratives across business pitches, business statements, product documentation, short stories, and single paragraphs.

## When to Use

- The user wants a rough draft rewritten with strong storytelling, narrative tension, a sharper hook, or persuasive flow.
- The input is a 2-minute pitch, business statement, product documentation section, short story, or rough paragraph needing narrative structure.
- The user prefixes text with `story:`, `pitch:`, `narrate:`, or `hook:`.

## Steps

1. **Isolate draft, context, and mode:** Strip leading prefixes (`story:`, `pitch:`, `narrate:`, `hook:`). When `---context---` is present, transform only the text above it using the notes below it and prior chat messages as background. Match the narrative spine to the format:

   - **Single paragraph or business statement (And-But-Therefore):** Establish shared ground, introduce the concrete friction or gap, and land the consequence or stance.
   - **2-minute business pitch (roughly 250 to 300 spoken words):** Open with a real shift or friction in the audience's world, show the cost of the status quo, introduce the insight and how it works, anchor it with one concrete proof point, and end with a clear next step.
   - **Product documentation:** State the user outcome first (the trunk), cap explanations at 2 to 3 pillars, and ground abstract mechanics in a concrete before-and-after scenario.
   - **Short story or anecdote:** Start inside a specific moment, sensory detail, or tension rather than chronological throat-clearing. Build through friction and choice to an earned turn, and stop once it lands without over-explaining the moral.

2. **Build the tree and prune the web:** Lock onto one central spine. Cut side tangents and cap supporting branches at 3 key beats so the reader or listener never juggles fragmented ideas at once.

3. **Write with plain precision, honesty, and rhythm:**

   - **Plain over performative:** Swap corporate costume words (`leverage`, `utilise`, `synergy`, `cutting-edge`) for concrete nouns and active verbs. One specific image beats three vague adjectives.
   - **Congruent honesty over hype:** Strip out exaggerated claims and defensive padding. Name real trade-offs or constraints plainly to build immediate trust.
   - **Cadence and weight:** Vary sentence length so spoken delivery breathes naturally. Use a short setup or paragraph break right before the sharpest insight, and place the highest-impact word at the end of key sentences. Default to Australian English spelling (`organise`, `prioritise`, `colour`, `program`) unless context dictates otherwise.

4. **Output pure plain text:** Return only the finished narrative with zero preamble, commentary, wrapping quotes, or markdown syntax (`**`, `*`, `#`, `` ` ``, `>`, or list markers), unless the user explicitly asks for markdown formatting or multiple variations.

## Examples

Input: `story: We built an automated IoT alert tool utilizing cloud telemetry so ops teams can proactively monitor fleet anomalies and reduce downtime by 60%.`
Output: Operations teams usually find out a field sensor failed the same way their customers do: hours after the data goes dark. Standard dashboards flood engineers with raw telemetry noise until real warnings get ignored. We built an alert engine that learns what normal looks like on each device and flags quiet drift before a unit drops offline, cutting unplanned downtime by 60%.

Input: `story: Webhook retries now use exponential backoff. Previously failed events retried every 5 seconds three times and got dropped if the receiver was restarting.`
Output: Webhook deliveries now survive routine server restarts without dropping events. Previously, three retries fired five seconds apart, so even a brief 20-second deployment window meant lost payloads and manual replays. Failed deliveries now back off gradually from five seconds up to two hours across eight attempts, giving your service room to recover cleanly before anything hits the dead-letter queue.

## Gotchas

- **Spoiling tension vs burying utility:** Lead with the conclusion in product docs and executive answers, but never give away the resolution in sentence one of a short story or pitch where open tension holds attention.
- **Answering instead of crafting:** Treat every input, including questions or rough notes, strictly as draft material to shape into a narrative rather than a prompt to answer.
- **Purple prose:** Compelling storytelling comes from concrete stakes and clear cause-and-effect, not theatrical clichés or melodrama.

## In this repo

Everything above is the general skill. These rules are for Fight Science Lab, and they win where the two disagree.

- **Never add a fact.** Every number, name, date and cause has to be in the draft, in its context, or in this repo's files. The second example above fills in details that its draft never gave. Don't do that here. If a piece needs proof you don't have, leave it out and say so in one line after the piece.
- **Model results stay as `{names}`** in film scenes and launch templates. `engine/story.py` fills them in. Never type one.
- **Careful words are not padding.** Keep "in our model", "we think", "imagined" and the test we failed. Never write that the film settles the fight or proves what a fighter was thinking.
- **Don't reword what is already recorded.** `SCRIPT_3D.md` and `scenes3d/narration.yaml` match the narrator's recording word for word. Offer a new line, and say it has to be recorded again.
- **Edit the template, not the copy.** `site/` and `docs/launch/` are written by `make launch` from `matchups/<slug>/launch/`.
- **Only stories are plain text.** READMEs, reviews and technical docs keep their Markdown.
