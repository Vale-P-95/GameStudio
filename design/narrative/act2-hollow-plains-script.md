# Act II script: The Hollow Plains

English script for chapter 6, “The belly of the plain”. Same format as tabs 8 and 11. The scenes that belong to no single land (the refuge, the storm, Tessel reading) are in tab 11 and are not repeated here.

This land is Wren’s mirror: the one who saves is feared by the saved. There is no pact with this Warden. Khodumodumo cannot be reasoned with, because it is never full.

## Chapter 6. The belly of the plain

### 6.1 The empty village

A village on the high grass. Doors open, pots on cold hearths, no bodies. A haetae sits in the road: lion-shaped, scaled, one horn, a small bell at its neck. It judges. It looks at Wren and cannot decide.

```
~ c6_empty_village
Bread on a table, gone hard. A loom with the shuttle halfway through. Nobody.
A bell rings, once. A scaled beast with one horn is sitting in the road, looking at you.
Wren: “Haetae. Horned.” The rest of the page was cut.
It lowers its horn at you. It holds it there. Then it raises it again, slowly.
It lowers it. It raises it. The bell rings each time.
Wren: You are choosing something. I do not know what the choices are.
The haetae lies down in the road and goes on watching you.
do Story.add_note("haetae", "hesitates")
=> END
```

### 6.2 The heads of households

The one village still lived in. A council of household heads. They want the thing on the plain stopped. They are less sure they want the swallowed back: they have been farming the empty fields.

```
~ c6_council
First Head: It came out of the east like weather. No shape to it. It covers the sky’s edge.
Second Head: Nine villages gone. People, goats, dogs, fences. It doesn’t choose.
Wren: “Khodumodumo. Immense. Swallows everything.”
First Head: You needed a book for that?
- Are the swallowed dead?
	Second Head: Gone is gone.
	First Head: We have sown their fields. Somebody had to. It would be a waste otherwise.
- Whose fields are you sowing?
	First Head: Ours, now. There is nobody to say different.
Second Head: Kill it and go. And keep off the east road. We have a guard there for the curious.
Wren: A guard that sings, I am told. Like a flute and a trumpet at once.
First Head: The Redactor was kind enough to lend it.
set Story.council_quest = true
=> END
```

### 6.3 On the road: do not chase it

Open grassland. A bonnacon grazes: a bull with a horse’s mane and horns curled back on themselves, harmless. Two hunters want it. This is a short lesson in reading before acting.

```
~ c6_bonnacon
Hunter: Easy meat. Look at those horns, curled right over. It couldn’t gore a cushion.
Wren: “Bonnacon. Burns.” The page does not say how.
Hunter: Burns? It’s a cow.
- Let it graze
	The bonnacon lifts its head, looks at you both, and goes back to the grass.
	Wren: It does not attack first. I will write that. The burning, I do not need to see.
	do Story.add_note("bonnacon", "never_first")
- Help them drive it
	The bonnacon does not lower its horns. It runs. What it leaves behind it is on fire.
	Hunter: My legs! My legs!
	Wren: “Flees. Leaves a burning trail a long way behind it.” Noted. At some cost.
	do Story.add_note("bonnacon", "burning_trail")
=> END
```

### 6.4 The woman who hid

A cellar under a ruined granary. A very old woman, the only one in the land who tells the whole tale. First she makes Wren say what the page says.

```
~ c6_old_woman
Old Woman: Read me yours first. I like to know how short they’ve made it.
Wren: “Immense. Swallows everything.”
Old Woman: Three words for a thing that ate the world. Sit. Mine has a middle.
Old Woman: It swallowed people and beasts until one woman was left. With child. Hidden, like me.
do Story.add_note("khodumodumo", "one_woman_hid")
Old Woman: Her son was born and stood up a grown man the same day. He went out and killed it.
Old Woman: Then he cut the belly open. And they all walked out. Alive. Every one.
do Story.add_note("khodumodumo", "belly_holds_them_alive")
Wren: Alive. Then the nine villages are not dead. They are inside.
Old Woman: That’s the middle. Do you want the end?
- Tell me the end
	Old Woman: The people he saved were afraid of him. A man born grown, who cut open the sky.
	Old Woman: They tried to kill him. More than once. He got away each time by changing his shape.
	do Story.add_note("khodumodumo", "the_saved_feared_him")
	Old Woman: Nobody tells that part. It doesn’t make anybody look well.
- I have enough
	Old Woman: You’ll get the end anyway. Everybody does who does the middle.
=> END
```

### 6.5 The singing guard

The east road. The council’s guard is a redacted manticore: lion’s body, a human face, three rows of teeth, a scorpion tail, black bars across its flank. Its tale says it hunts travellers. Redacted, it hunts only those walking east, toward the truth. Fight. If this is the player’s second Act II land, it gives Clue 8.

```
~ c6_manticore_after
The manticore lies on its side. Its face is a tired man’s face. The bars lift off under your hand.
do Story.unredact("manticore")
do Story.gain_ink(3)
Manticore: Ah. There is the rest of me. I had a taste for travellers. Any travellers. Not only eastward ones.
if Story.lands_done >= 1:
	Manticore: I would have eaten you, little brother. But you smell of the same shelf as I do.
	set Story.clue_brother = true
else:
	Manticore: I would have eaten you. You smell wrong. Like a meal someone wrote down.
Wren: What is told takes shape. What is written stays.
Wren: Manticore. Stay.
do Story.catalogue("manticore")
=> END
```

### 6.6 The edge of the sky

Khodumodumo: no clear shape, wide as the horizon, moving like a tide over the grass. Two ways. Fight it in the open. Or do what nobody in the tale did, and walk in.

```
~ c6_khodumodumo_approach
The horizon is closer than it was. It has no face. It is not angry. It is only arriving.
- Stand and fight it in the open
	set Story.khodumodumo_path = "open"
- Let it swallow you
	Wren: The villages are inside, alive. Then inside is where the work is.
	set Story.khodumodumo_path = "inside"
=> END

~ c6_inside
Dark. Warm. A sound like a slow drum. Then, far off, cooking fires.
There are streets in here. Fences. A goat. People sitting very still, to use less air.
Child: Are you swallowed too?
Wren: I came in on purpose.
Child: That’s stupid. Is it still daytime, outside? We lost count.
Wren: It is daytime. I am going to open a door. Stand back from the wall.
=> END
```

### 6.7 The door in the belly

Khodumodumo is down. Wren opens the belly, as in the tale. The nine villages walk out into daylight. Then they look at who saved them.

```
~ c6_belly_opened
It lies across the plain like a fallen hill. You cut where the tale says to cut.
Light goes in. For a moment nothing comes out. Then a goat. Then a child. Then all of them.
if Story.khodumodumo_path == "inside":
	Child: That’s the one! Came in on purpose. I told you!
Wren: What is told takes shape. What is written stays.
Wren: Khodumodumo. Stay.
do Story.catalogue("khodumodumo")
do Story.grant_passage("khodumodumo")
It goes into the book all at once, like water into sand. The page is heavy afterwards.
Swallowed Man: Its hands. Look at its hands. They’re black to the wrist.
Swallowed Woman: It cut the thing open and it isn’t even out of breath. What is it?
Wren: I am the apprentice of the Archive. You are free. Your fields are waiting.
First Head: Their fields are sown. By us. And this one brought them back to quarrel over it.
Swallowed Man: It bleeds ink. I saw. It isn’t one of us.
A stone lands near your feet. Then another, closer.
- I will go
	Wren: I will go. The page stays with me. It will not come out again.
	set Story.answer_to_saved = "left"
- You are alive because of what I am
	Swallowed Woman: That’s what frightens us.
	set Story.answer_to_saved = "stood"
The haetae is sitting at the edge of the crowd. It lowers its horn. Raises it. Rings.
set Story.driven_out = true
=> END
```

### 6.8 The bitter evening

The refuge, night. The first evening in the game that feels bad after a victory. Reading at rest. If Tessel is present (first or second land), she does not gloat.

```
~ c6_rest
if Story.has_note("khodumodumo", "the_saved_feared_him"):
	Wren: The old woman told me the end. I wrote it in the margin. I did not think it was about me.
else:
	Wren: Nine villages. Not one of them said a word I can write down.
Tessel: They threw stones at the one who cut the belly. They always do. It’s in the tale.
if Story.answer_to_saved == "stood":
	Tessel: I heard you answered them back. Good. Somebody should say it once.
Wren: In the tale he got away by changing his shape.
Tessel: And what shape are you going to change into, apprentice?
Wren: I do not know that I have another.
Tessel: Where I’m from we say: the river remembers the road. You’ll come back to that one.
You read the pages aloud, in order. Khodumodumo’s takes a long time. It pulls.
do Story.save_at_rest()
=> END
```

## Bestiary pages

### Khodumodumo

| State | Text |
| --- | --- |
| As found | Immense. Swallows everything. |
| Note: one woman hid | It swallowed until one woman was left, with child, hidden. |
| Note: alive inside | In its belly whole villages stay alive. Cut it open and they walk out. |
| Note: the saved feared him | The one who freed them was feared by them. They tried to kill him. He escaped by changing shape. |
| The whole tale | So vast it covers the horizon, with no clear form. It devours people and animals and is never full, and it does not tell small prey from large. It ate until only one woman was left alive, with child, in hiding. She bore a son who became a grown man at once. He fought the monster, killed it and opened its belly, and everyone it had swallowed came out. But the people he had saved were afraid of him and tried more than once to kill him. Each time he saved himself by changing his shape. |

Khodumodumo stays bound for the rest of the game. It is one of the pages Wren will always have to read.

### Haetae

| State | Text |
| --- | --- |
| As found | Horned. |
| Note: hesitates | It lowers its horn at the guilty and spares the innocent. Before me it could not decide. |
| The whole tale | Lion-shaped, covered in sharp scales, with a single horn and a bell at its neck. It is brought before judges: when two people quarrel, it points its horn at the one who lies. It does not attack the honest. Judges wear its likeness on their robes, and its statues keep a house from fire. |

### Bonnacon

| State | Text |
| --- | --- |
| As found | Burns. |
| Note: never first | Grazes in peace and does not attack first. Its horns curl back and wound no one. |
| Note: burning trail | Chased, it flees, and leaves a burning trail a long way behind it. |
| The whole tale | A bull’s head and body with a horse’s mane. Hunters ringed one with spears and dogs, sure of the kill. It did not lower its horns. It ran, and what it left behind it burned them. They went home scorched and ashamed, and the beast went on grazing. |

### Manticore

| State | Text |
| --- | --- |
| Redacted, as met | Devours those who go east. \[black bars\] |
| After undoing the redaction | A red lion’s body and a human face. Three rows of teeth. A scorpion’s tail that throws its spines from far off. Its voice is like a flute and a trumpet together. It loves human flesh above all other prey. |

## New state hooks in this tab

| Hook | Kind | Meaning |
| --- | --- | --- |
| `Story.council_quest` | flag | The council has asked for the monster |
| `Story.khodumodumo_path` | text | “open” or “inside” |
| `Story.driven_out` | flag | The saved have driven Wren away |
