# Act II script: Cedar Deep

English script for chapter 5, “The keeper of the cedars”, in the same format as the vertical slice script (tab 8). Act II has three lands that can be played in any order. This tab holds Cedar Deep, plus the Act II scenes that do not belong to one land and play in whichever land comes first or second.

New in Act II: the second verb, **Annotate**. Wren writes margin notes beside a page after watching and listening. A note costs living ink, and living ink is only won back by undoing a redaction.

One new name is proposed here: the lord of the wood is **Lord Halvard Fell**. State hooks use the placeholder `Story`, listed at the end.

## Scenes for any land

### A1. The refuge

Plays in the first Act II land the player enters. A hut of the Unbound. Tessel, met properly for the first time: the hooded figure from the prologue. She teaches nothing on purpose, but she is the one who points at the margin.

```
~ a1_refuge
Tessel: The Archive’s apprentice. Sit. Nobody here will hurt you, we only cut thread.
Wren: You were on the gallery. You had the binding thread in your hand.
Tessel: I did. One cut. A hundred and four doors open. Best thing I ever did.
Wren: A child lost a sister to still water. Cattle drowned. Was that the best thing?
Tessel: And how many did your short pages kill, by making them only teeth?
- You put them out. I put them back.
	Tessel: You put them back in cages. I open cages. One of us is wrong.
- The pages were short before I ever read them.
	Tessel: Good. So you’ve looked. Keep looking.
Tessel: Your teacher wrote in the margins, near the end. Small, slanted, like she was ashamed.
Tessel: If she could add to a page, so can you. Or are you only for reading?
set Story.met_tessel = true
do Story.teach("annotate")
=> END
```

### A2. The storm

Plays in the first Act II land, on the road, once. Clue 7: heavy rain weakens Wren. A traveller offers the simpler explanation.

```
~ a2_storm
The rain comes down all at once. Your hands go grey. The lines on them blur.
Your legs will not hold you. You sit down in the road.
Carter: Up, up. Under the cart. You’re soaked to nothing.
Carter: Book people. Never been rained on in your life, have you?
Wren: It has rained on me before. I think. I remember rain on a window.
Carter: That’s not being rained on. That’s watching.
set Story.clue_storm = true
=> END
```

### A3. Tessel reads

Plays at the refuge of the second Act II land. Tessel is a trained reader. She leafs through the Bestiary and stops at the page Wren has always seen blank. She tells the truth. Wren does not believe her.

```
~ a3_tessel_reads
Tessel: Give me the book. I want to see what you’ve been adding.
She reads fast, lips moving. Then she stops, and goes back, and reads one page twice.
Tessel: Who is “the Binder”?
Wren: That page is blank. It has always been blank.
Tessel: It isn’t blank. It’s long. It’s her hand, the late hand. It’s about an apprentice.
- You are lying to turn me
	Tessel: I lie about plenty. Not about what’s written. That’s the one thing I don’t.
- Read it to me, then
	Tessel: No. Not like this. Not from me, not angry.
Tessel: There’s a page you can’t read. Ask yourself why.
Wren: I have a memory. A window. Rain. A hand guiding mine. Pages do not have memories.
Tessel: Say it again.
Wren: A window. Rain on it. A hand guiding mine across a page.
Tessel: Same words. Hm.
set Story.tessel_read_page = true
=> END
```

## Chapter 5. The keeper of the cedars

### 5.1 The lord of the wood

The timber yard at the forest’s edge. Cedar trunks as wide as houses. Lord Halvard Fell pays well and counts everything. Eleven woodcutters are dead and he has a word for why.

```
~ c5_lord_fell
Lord Fell: You’re the one with the book. Good. I have a monster and you have a page for it.
Wren: “Ḫumbaba. Terrible. Kills those who enter the forest.”
Lord Fell: There. Even the Chancery agrees with me. Eleven men, since spring.
Wren: Where did they die?
Lord Fell: In the forest. Where else?
- Where in the forest. At the edge, or at the great cedars?
	Lord Fell: At the great cedars. That’s where the money is. That’s where I send them.
- Did any die who was not cutting?
	Lord Fell: Nobody goes in who isn’t cutting. What a question.
Lord Fell: Put it in your book and I’ll roof the Archive in cedar. I’m a generous man with other people’s trees.
Lord Fell: And keep to the path. I have a watchman in the high branches. He doesn’t know you.
set Story.fell_quest = true
=> END
```

### 5.2 On the road: walking in circles

The lower forest. Three woodcutters have been walking the same loop for two days. A woodcutter’s wife knows what her mother would have done. The leshy is never fought.

```
~ c5_leshy_wife
Wife: Two days. I can hear them calling. I walk toward them and come out where I went in.
Wren: “Leshy. Misleads.” That is the whole page.
Wife: My mother left bread and salt on a stump before she ever picked a mushroom.
Wife: And if you got turned round anyway, you put your coat on inside out. Then the path came back.
do Story.add_note("leshy", "offering")
do Story.add_note("leshy", "inside_out")
=> END

~ c5_leshy
A man stands among the trunks. Moss for a beard. His coat is on backwards. He casts no shadow.
- Leave bread and salt on the stump
	He looks at the bread a long time. Then he steps aside, and there is a path where he stood.
	Three woodcutters stumble out of it, hoarse and ashamed.
	set Story.leshy_offered = true
- Turn your coat inside out
	He laughs, soundlessly, like wind in a hedge. The path comes back. He is gone.
	set Story.leshy_offered = false
Wren: He protects those who leave something. That was never written.
do Story.offer_catalogue("leshy")
=> END
```

### 5.3 On the road: tears in the sack

Dusk, under the firs. A hunter has trailed a line of tears and bagged the squonk. This is the lesson that some pages stay almost empty, and that it is fine.

```
~ c5_squonk
Hunter: Got it. Ugliest thing I ever saw. Skin like a borrowed coat. It cried the whole way.
Hunter: Chancery pays for anything that walked out of that book. Open your page.
The sack sags. It drips. The hunter unties it.
Hunter: It was in here. It was heavy. I felt it move.
There is nothing in the sack but water and a few bubbles.
Wren: “Squonk.” The page has the name and nothing else.
- Write: “Cannot be caught. Dissolves into tears.”
	do Story.add_note("squonk", "tears")
	Wren: One line. It is true, and it is all there is.
- Write nothing
	Wren: It did not want to be looked at. I will not make the page look.
	set Story.squonk_left_blank = true
Hunter: So nobody gets paid.
Wren: Nobody gets hurt either. Some pages are short because the creature wishes it.
=> END
```

### 5.4 The old cutters

A hut of retired woodcutters, all missing fingers. They tell the long version. First use of Annotate on a Warden: each thing they say becomes a margin note on Ḫumbaba’s page.

```
~ c5_old_cutters
Old Cutter: Terrible, is he? He is. He’s meant to be. That’s the job.
Wren: The page says he kills those who enter the forest.
Old Cutter: I’ve entered that forest sixty years. I’ve got eight fingers and my life.
Old Cutter: He was set there. To keep the trees and to frighten people. Both. In that order.
do Story.add_note("humbaba", "set_to_guard")
Second Cutter: Fell a great cedar and he knows. That’s what calls him. Not walking. Cutting.
do Story.add_note("humbaba", "felling_calls_him")
Old Cutter: Seven splendours on him, like seven coats of armour. And seven sons, somewhere in the dark.
do Story.add_note("humbaba", "seven_splendours")
- How does the tale end?
	Second Cutter: A king came with his friend, for fame and for timber. They killed him. And the sons.
	Old Cutter: And the friend died of it, after. Those who set the keeper there saw to that.
	do Story.add_note("humbaba", "king_and_companion")
- Why does Lord Fell not know this?
	Old Cutter: He knows. He sends the young ones, who weren’t told.
Wren: Eleven men died at the great cedars. All of them cutting.
Second Cutter: Now you’re reading.
=> END
```

### 5.5 The watchman in the branches

The path to the great cedars. Lord Fell’s “watchman” is a redacted sasabonsam: black bars across its long legs, patches white as paper. It does not take lone hunters, as its tale says. It takes whoever stands between an axe and a tree. Fight. Undoing the redaction gives living ink.

```
~ c5_sasabonsam_warning
Young Cutter: Don’t stand there. Not under the tall ones. Look up. Always look up.
Young Cutter: Old Marn stood in front of a cedar and said no. Two legs came down and he went up.
Wren: The watchman takes those who refuse to cut.
Young Cutter: I didn’t say that. I’ve a family. You said that.
=> END

~ c5_sasabonsam_after
The sasabonsam hangs by its hooks, spent. Black bars cross it like a struck-out sentence.
You put your hand on the bars. They are not part of it. They lift, like wet ink off glass.
do Story.unredact("sasabonsam")
do Story.gain_ink(3)
Under the bars the page is longer: lone hunters, high branches, iron teeth. Its own tale.
Wren: What is told takes shape. What is written stays.
Wren: Sasabonsam. Stay.
do Story.catalogue("sasabonsam")
Wren: Someone at the Chancery gave him this. A guard for a man who cuts trees.
=> END
```

### 5.6 Before the keeper

The heart of the forest, where the light hardly reaches. Ḫumbaba: a mountain of a man, a face like knotted cords, seven splendours burning around him. This is a trial, not a hunt. He speaks. He asks one thing.

```
~ c5_humbaba
Something stands up among the cedars. It was not hiding. You had taken it for the hill.
Ḫumbaba: I hear an axe on you. Not in your hand. On you. You have stood where they cut.
Wren: I am the apprentice of the Archive. I carry the Bestiary.
if Story.has_note("humbaba", "set_to_guard"):
	Wren: Your page says “Terrible”. In the margin I have written that you were set here to keep the trees.
	Ḫumbaba: A margin. Someone has written in the margin. That is new.
else:
	Wren: Your page says “Terrible. Kills those who enter the forest.”
	Ḫumbaba: That is the part about them. Where is the part about the trees?
Ḫumbaba: Eleven I have killed since the thread was cut. Each one had a cedar open to the heart.
Ḫumbaba: I do not sleep. I do not leave. I was not made with a way to stop.
if Story.lands_done >= 1:
	Ḫumbaba: You carry others in you. I smell them. You are kin to what is kept, little brother.
	set Story.clue_brother = true
- What would make you stop?
	Ḫumbaba: Silence. No axe at the great cedars. Then there is nothing to answer.
	set Story.humbaba_path = "pact"
	=> END
- I was sent to put you on the page
	Ḫumbaba: Then come through seven fires and do it. Others did. Ask what it cost the second one.
	set Story.humbaba_path = "force"
	=> END
```

### 5.7 The reason for his anger

Pact path. Back at the timber yard. Wren cannot order a lord. What Wren can do is read aloud. The yard hears the page, margins included.

```
~ c5_yard_reading
Lord Fell: Well? Is it in the book?
Wren: I will read you what is in the book. All of it. That is my craft.
Wren: “Ḫumbaba. Terrible. Kills those who enter the forest.”
Lord Fell: There you are.
Wren: In the margin: “Set there to keep the trees. It is felling a great cedar that calls him.”
Wren: “Eleven dead since spring. Each one at a great cedar, each one sent.”
The saws stop, one by one. It is very quiet in the yard.
Young Cutter: You knew. You said it was the forest. It was the cutting.
Lord Fell: It is a margin! Scribbles! The page says terrible!
Old Cutter: The page is short, my lord. We’ve all just heard how short.
- The edge of the forest is yours. The great cedars are his.
	Lord Fell: And who enforces that? You?
	Wren: No. He does. He always has. I have only written it down.
- Your watchman is in my book now. Under his own name.
	Lord Fell: That was a gift from the Redactor himself.
	Wren: Then the Redactor will find the page longer than he left it.
The cutters pick up their coats. Nobody picks up an axe.
set Story.felling_stopped = true
=> END
```

### 5.8 The pact

Pact path, the heart of the forest again. No axes sound. The first of the seven splendours has gone dark by itself. He may go into the book of his own will or stay on guard: that is settled in Act III. Here the page keeps its notes, and a Passage is granted.

```
~ c5_pact
Ḫumbaba: It is quiet. I had forgotten the forest made other sounds.
Wren: The cutting has stopped at the great cedars. It continues at the edge.
if Story.leshy_offered:
	Ḫumbaba: You left bread for the small lord of the low woods. The trees told me. Good.
Ḫumbaba: The edge was never mine. Read me what you have written. Aloud.
Wren: “Set there to keep the trees and to frighten people. He watches without rest.”
Wren: “Seven splendours. Seven sons. A king and his companion killed them for fame and timber.”
Ḫumbaba: You wrote the sons.
Wren: The old cutters told me. I write what I am told, now, as well as what I see.
Ḫumbaba: Then keep the page open. I will not go in while it says “Terrible” first.
Ḫumbaba: When you can change the first word, come back. I will be here. I do not leave.
do Story.grant_passage("humbaba")
set Story.humbaba_bound = false
=> END
```

### 5.9 Seven fires

Force path. A long fight: seven splendours put out one by one. Ḫumbaba does not beg. Afterwards the forest is open, and the old cutters will not meet Wren’s eyes. The cost returns in the ending.

```
~ c5_force_binding
The seventh splendour goes out. Without them he is an old man the size of a hill.
Ḫumbaba: The second one, in the tale, struck last. He died of it. Did they tell you?
Wren: What is told takes shape. What is written stays.
Wren: Ḫumbaba. Stay.
do Story.catalogue("humbaba")
do Story.grant_passage("humbaba")
set Story.humbaba_bound = true
By morning there are axes at the great cedars. Lord Fell sends a cask of wine to the refuge.
Old Cutter: Sixty years he let me walk in there. Don’t read me your page. I know what it says.
=> END
```

### 5.10 Evening at the refuge

Closes the chapter. Reading at rest. If this is the first Act II land, the chapter ends here. If it is the second, scene A3 plays first.

```
~ c5_rest
Tessel: I heard you read a lord his own forest. Out loud, in his own yard.
if Story.humbaba_path == "pact":
	Tessel: And you left the big one walking free. I’d almost think you were one of mine.
	Wren: He is not free. He is where he was set. I did not cage him and I did not cut him loose.
	Tessel: A third thing. Huh. I didn’t know there was a third thing.
else:
	Tessel: And then you caged him anyway. Seven fires, they said. Was it worth the page?
	Wren: The order said every page.
	Tessel: Orders. You sound like the man with the pen.
do Story.save_at_rest()
=> END
```

## Bestiary pages

Same three states as in the slice. From Act II on, “margin notes” are written by the player with Annotate, cost living ink, and stay in Wren’s slanted hand beside the page.

### Ḫumbaba

| State | Text |
| --- | --- |
| As found | Terrible. Kills those who enter the forest. |
| Note: set to guard | Set there to keep the trees and to frighten people. He watches without rest. |
| Note: felling calls him | It is felling a great cedar that calls him. Not walking. Cutting. |
| Note: seven splendours | Seven splendours wrap him like armour. He lives with his seven sons. |
| Note: king and companion | A king and his companion came for fame and timber. They killed him and his sons. The companion was doomed to die for it. |
| The whole tale | The keeper of the great cedar forest, a man of the mountain with a strange and dreadful face. “His voice is the flood, his word is fire, his breath is death.” He was set there to guard the trees and to frighten people, and he watches without rest. Seven splendours wrap him like armour, and he lives with his seven sons. A king and his companion entered the forest for fame and for the wood. They overcame him: the king struck his neck, the companion finished him, and they killed the sons. Those who had set the keeper there were angry, and the companion was doomed to die. |

Passage granted: a guardian’s ward. On the pact path it protects. On the force path it frightens. Name and numbers are for the mechanics design.

### Leshy

| State | Text |
| --- | --- |
| As found | Misleads. |
| Note: offering | Protects hunters and herders who leave him an offering. |
| Note: inside out | If he turns you round, wear your coat inside out and the path returns. |
| The whole tale | Lord of the forest, keeper of trees and wild animals. Man-shaped, pale or greenish, bearded with grass and moss, tall as the trees or small as a blade of grass. He wears his clothes the wrong way round and casts no shadow. He makes travellers walk in circles. In autumn he goes under the ground until spring. A hunter who left no offering walked in circles all day, until he remembered old advice, turned his clothes inside out, and saw the path again. |

### Squonk

| State | Text |
| --- | --- |
| As found | \[name only\] |
| Note: tears | Cannot be caught. Dissolves into tears. |
| The whole tale | A small shy animal of the cold fir woods, always unhappy. Its skin fits badly and hangs loose, covered in warts. It goes out only at dusk so as not to be seen, and leaves a trail of tears. A hunter followed the trail, shut it in a sack and set off home. The sack grew light. Inside were only tears and bubbles. |

The squonk never enters the book. Its page is complete with one line.

### Sasabonsam

| State | Text |
| --- | --- |
| Redacted, as met | Takes those who stand in the way. \[black bars\] |
| After undoing the redaction | Tall, thin, hairy, with very long legs and hooked feet. Sits in the high branches and lets its legs hang. Takes lone hunters who pass beneath. |
| The whole tale | It waits without moving on the highest branches of the deep forest. When a man passes below, two hairy legs come down and seize him with their hooks, and he is lifted into the leaves and not seen again. Some say it has iron teeth and red eyes. So whoever enters the deep forest looks up, and nobody walks the thickest paths alone. |

## State hooks used in this script

| Hook | Kind | Meaning |
| --- | --- | --- |
| `Story.lands_done` | number | How many Act II lands are finished. Decides where A2 and A3 play, and whether a Warden says “brother” |
| `Story.met_tessel` | flag | The refuge scene has played |
| `Story.clue_storm`, `Story.clue_brother` | flags | Clues 7 and 8 have been shown |
| `Story.tessel_read_page` | flag | Tessel has read Wren’s page and said so |
| `Story.fell_quest` | flag | Lord Fell has asked for the monster |
| `Story.leshy_offered` | flag | The leshy was given bread and salt, not just outwitted |
| `Story.humbaba_path` | text | “pact” or “force” |
| `Story.felling_stopped` | flag | The yard has heard the whole page |
| `Story.humbaba_bound` | flag | Whether Ḫumbaba is in the book at the end of the chapter |
| `Story.has_note(creature, note)` | check | Whether a margin note has been written |
| `Story.add_note(creature, note)` | call | Writes a margin note. Costs living ink |
| `Story.teach(id)` | call | Unlocks a verb, here Annotate |
| `Story.unredact(creature)` | call | Lifts the black bars from a redacted page |
| `Story.gain_ink(n)` | call | Adds living ink. The number is a placeholder |
| `Story.offer_catalogue(creature)` | call | Lets the player choose to bind a creature that did not need fighting |
| `Story.catalogue(creature)`, `Story.grant_passage(creature)`, `Story.save_at_rest()` | calls | As in the slice |
