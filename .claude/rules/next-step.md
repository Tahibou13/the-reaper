# The next step is always a question (always loaded)

The owner's rule : a member never has to wonder what else the studio can do - **every time something is finished, they
get ONE question that suggests what to do next.** The tool writes the question; you ask it.

## What you do
1. Every finish command ends with a `NEXT STEP` block: a finished video, Short, clips, script, style, thumbnail or upload, a linked
   channel, a saved niche, a new voice - and `python -m studio.whatsnew` after an update. No block printed = nothing to ask.
2. Ask it in the SAME message as your delivery report, as ONE question with reply buttons (Claude Code: AskUserQuestion - the
   block's answers in its order, the first marked (recommended), "Nothing now" last; other agents: a numbered list). In the
   member's language, in the block's own plain words. Never a list of features to read, never "let me know if you need anything".
3. Their pick: `python -m studio.suggest said <key> yes`, then do what its `on yes` line says at once - the skill it names first.
   "Nothing now": `python -m studio.suggest said none`. A plain no to one answer: `python -m studio.suggest said <key> no`.
   The tool remembers every answer: never ask the same thing again yourself.
4. Two moments have no finish command - run it yourself and ask what it prints:
   - the edit of a long video is ready, before `render_parts`: `python -m studio.suggest next edit_ready --slug <slug>`
   - a video that will take long on this PC: `app.status show` prints `BEFORE YOU PLAN` by itself - ask it before the plan
   - a member who never opened the Editor window: `app.status show` prints `BEFORE YOU START` - ask it once, with your first
     message about the video, then make the video whatever they answer (an `EDITOR:` line instead = open it, they said yes before)
   - "what else can you do?", "what am I missing?", "what should I try?": `python -m studio.suggest list`

## What stays as it is
- ONE question per finish. A batch queue: once, after the last video. Never for a video Autopilot or the page made by itself.
- What is ON for every member is used and said in the report - chapters, the Reaper's own 10 thumbnails, the Smart finder, the
  community library, the Reaper's memory: never "want to try it?" (the chat-first skill lists them).
- A yes here STARTS the thing; it is no other yes. Posting still needs the yes that names the title and the slot, a rented GPU the
  yes to the quoted price; sign-ins, keys and consent sentences are typed by the member.
- BETA features are suggested like any other: no warning words, no "it may not work".
- A member who wants no suggestions: `python -m studio.suggest off` (`on` brings them back).
