
![bald guy with glasses facilitating AI](assets/facilitator-in-the-machine/facilitator-in-the-machine.webp)
(This is what Gemini 3.8 thinks I look like. Not too far off, I guess? We white guys all look alike.)

When I hand work to an AI agent, my first questions are almost never about languages or frameworks.

I want to know:
- What is authoritative here?
- What is allowed to change?
- What evidence will count as done?
- What happens if the agent is wrong?
- Who gets to decide?
- Can this be reversed?

Most people would call these *process* questions. I've come to believe they're the *architecture*.

### I came into software sideways

I didn't arrive in software as a computer scientist who later picked up collaboration skills. I arrived as a producer, a facilitator, a learning-system designer, a privacy-minded operator, someone who spent decades asking how people coordinate, learn, decide, and stay accountable under pressure. Then I learned to make those questions executable.

So I didn't add human factors to software. I brought software into a long-running inquiry about human factors. Facilitation practices became protocols, roles, approval gates, decision records, and validators. The moves are the same ones I used in rooms full of people. The participants just got a little stranger.

So when I say I work from first principles, I don't mean that I re-derive computer science from scratch. I mean my first principles come from somewhere else completely: facilitation, learning, privacy, accountability, documentation, production, performance, directing. Code is one component, sure. The real artifact is a system that can tell you what happened, who decided, whether the claim is true, and how to recover when it isn't.

Short version: **I am not primarily using AI to write code faster. I am using code to make human-AI collaboration more legible, governable, and trustworthy.**

### Start from the failure, not the feature

Conventional development usually starts with the intended behavior. My instinct is to find the unacceptable failure first and design backward from that instead.

Why? Because it's the only way that makes sense to me. Example: for 4 consecutive weeks this summer, my weekly backup job reported success. Exit code zero, every time. Yay! But was also writing barely half the data it should have. Boo! A system that appears to work while quietly failing is actually much more dangerous than a system that fails loudly and immediately, because the loud one gets fixed and the quiet one gets trusted.

My records show that failure as a standing FAIL, dated, four weeks running, until it is actually resolved. Not because I enjoy looking at red marks (I don't), but because the alternative is the *lie* that nearly cost me my backups: a skipped or hollow check reported as a pass. That is something I cannot abide by, because if that stands then everything unravels.

This one principle generates most of my recurring preferences: local-first, plain text, explicit states, deterministic checks, independent recovery paths, a human override. And a test I apply to everything: does this system remain usable by a *tired* operator? Someone who's rushed, distracted, unfamiliar with the internals? That's who I've spent decades designing training and systems for. Because I know from experience that if recovery requires thinking, then the system is too complex to be trusted.

None of that is minimalism for its own sake. It's not an aesthetic, it's reducing the number of unexamined assumptions the system needs in order to function. Because a functional system is the only kind there is. The rest is just a pile of broken ingredients.

### Tests as epistemology

A green test on my laptop can't prove the deployed site is correct, or the published package, or the machine-readable contract an agent reads, or what a provider actually observed. Those are different surfaces, and a claim is only true when it is true on *every* surface where someone can encounter it.

So verification, for me, is not the last phase of building. It is how the system *earns the right to make a claim*. The acceptance check gets stated **before** the work starts. Evidence is mechanical wherever possible: exit codes, hashes, byte parity, live checks with dates on them. **Exit code zero is evidence. Prose approval is not.** An AI telling me it finished is testimony, and testimony is where my trouble usually starts. Ever notice how sometimes AI does what you tell it but other times it likes to lie and say it did when it didn't? That.

One more distinction that sounds pedantic until it saves your ass: unknown, stale, missing, zero, lagged, and blocked are six distinct states. Collapse them into one green light and you have manufactured yourself some false confidence. Please don't.

### The AI is not my assistant. It is my institution.

The default metaphor for AI collaboration is a brilliant assistant at your elbow. Mine is different: a team operating under an agreement.

Different models get routed by the shape of the work. Local models handle anything private, so my twenty-plus-year personal archive is readable by local models only (no cloud model has ever touched it). Cheap models run documented procedures. Frontier models get novel architecture. And when the stakes justify it, the model that helps design the work and the test for it is disqualified from executing it or logging it. Independence by lineage, the same reason that in production coding pipelines you wouldn't let an author review their own pull request.

The part that I didn't get at first is that the rules cannot live in prose that models may (or may not) read. They have to be enforced structurally. My knowledge base runs a write-permission gate at the server level, so every model on every surface hits the same wall regardless of what its prompt said. Documentation carries staleness semantics: the briefing file is labeled as a cache with a build date, and session handoffs are treated as reliable for intent, unreliable for specifics. After all, constitution nobody enforces is merely a suggestion.

Within those walls, autonomy is high. An agent can inspect, implement, test, and iterate without asking me about every small choice, as long as the scope is clear and the actions are reversible. It stops hard at deletion, publication, sending anything externally, or any change of authority. **Disagreement between models gets preserved** rather than averaged away, because non-convergence is important information. The arbiter stays human, because accountability stays human. Agents may transact, but they cannot yet own things.

### Then I turned the tooling on myself

Here's the part I haven't seen many people do, and the part I would defend hardest.

I keep a register of my own documented error patterns. Ten of them, each with evidence from my own records, a trigger signature an agent can recognize live, and a named countermeasure. When a trigger fires mid-session, the agent names the pattern out loud. My notes on the register keep it simple: the system detects system failures and this register makes it detect my failures.

It is empirical, not confessional. Like many of us, I tend to underestimate the amount of time and effort something will take. But I know this measurably, so agents apply a stretch factor to my estimates and tell me they did. I extend deadlines instead of executing kills, so kill-or-commit windows now get pre-registered with kill as the default. I once built ten separate review-discipline systems, and every single one died, which finally taught me the rule: any ritual that requires a future version of me who does not yet exist is a banned pattern. What replaced rituals is a queue of decisions, each with a default action and a date. At the date, the default fires unless I intervene. I design for the me that is observed, not the me I aspire to be. Because while I have big aspirations, I know I also have bad days. And that shouldn't mean big bad decisions.

### The honest downside

The same instinct that produces trustworthy systems can produce way too much system. Ask me how I know. I can write the constitution before the town has any residents. I can generalize a local lesson into a portfolio-wide contract before enough users have proved the problem matters to them. Some of my governance exists to manage complexity that my own architecture introduced, which is a polite way of saying I occasionally build the cage *and* the tiger.

And then there is the legibility tax. Systems derived from first principles are structurally illegible to pattern-matching evaluators, whether that evaluator is a resume parser or a person skimming for familiar keywords. If your center of gravity is under-published, you will be judged by your surface. I know because it happens to me. All the frickin' time.

I try to hold on to this: derive first, then actively search for lineage and prior art, because first-principles reasoning loves to rediscover an existing discipline under a new name. And keep the proportionality question explicit: *what is the smallest durable contract justified by the blast radius?*

### What to call me

**Developer** is true but...incomplete. The method I use is more facilitation, and the subject matter happens to be machines now. I use code to turn intent, authority, dissent, evidence, and recovery into operating properties of a system, the way I once used agendas, roles, and ground rules to turn them into operating properties of a room. I'm not vibecoding, been there done that. Plus I can actually read and write many different coding languages, back from when that was a thing people did. My handcoding skills aren't strong, I pretty much stopped doing that kinda thing every day 20 years ago. But I did learn, and like Spanish I can understand more fluently than I can speak.

Most importantly, I don't write instructions *just* for computers. Never did. I continue to arrange humans and machines so the work can remain trustworthy after any one participant is wrong.

Including me.
Well yeah, especially me.
