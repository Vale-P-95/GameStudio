# Midpoint and Act III script: Pulpwater Mill and the return to Stillmere

English script for chapter 8, “The rough draft”, and chapter 9, “The first lines”. Same format as tabs 8 and 11 to 13. Chapters 10 and 11 are in tab 15, chapters 12 and 13 in tab 16.

The scripts use the current Dialogue Manager notation: `$>` for a state change or a call, and `if`, `elif`, `else` with no colon at the end. In the Claude document tabs 8 and 11 to 13 still show the older notation, while their copies in the repository have been converted. The older notation is `set`, `do` and a colon: the addon in the repository (version 4.3.0) accepts both, but marks `set` and `do` as deprecated.

State set in the slice (`Slice.*`) is read here as `Story.*`: the game carries it over when Act II begins.

## Choices and payoffs, chapters 8 to 13

Written before the dialogue, as the `gd-narrative-design` skill asks. Every new flag has at least one planned read.

| Moment | Option | What changes in play, at once | What changes in the story, at once | Later payoff |
| --- | --- | --- | --- | --- |
| 8.4 The draft | Carry the draft away | The draft is an item in the satchel | Wren reads it again at every rest | 13.7: Wren hands the draft to the reader |
| 8.4 The draft | Leave it on her desk | Nothing is carried | Master Bren locks the mill behind Wren | 13.7: Master Bren arrives with it, out of breath |
| 9.2 Two tales | Write the boatmen’s telling | Full form of Marsh breath | The knight stays in the tale | 9.4: Lady Ilda keeps her crest with a clear mind. 13.8: the crest in the epilogue |
| 9.2 Two tales | Write Gran’s telling, only after S-AQ1 | Full form of Marsh breath | The knight leaves the tale | 9.4: Lady Ilda loses her family legend. 13.8: the shrine in the epilogue |
| 9.4 The keep | Ask Lady Ilda to give the hodag back | A fight with the redacted hodag, living ink, and the hodag’s page rewritten whole | She breaks her pact with the Redactor | 12.2: her boatmen are at the gates of Scrivenhold |
| 9.4 The keep | Tell her to keep what she paid for | No fight | She stays in the Redactor’s debt | 12.2: the redacted hodag guards the canal for him |
| 10.2 The hut on stilts, F-03 | Back Tessel: the Bakunawa is nobody’s weapon | The Unbound boats help on the night of the eclipse | The Unbound split, most stay with her | 12.1: Tessel gives the last mission. 13.7: Tessel reads Wren’s page |
| 10.2 The hut on stilts, F-03 | Back her rivals | No Unbound boats on the night | Tessel leaves the Unbound | 12.1: Master Bren gives the last mission. 13.7: Master Bren reads the page |
| 10.3 The strait | Pass under the cliff | Six rowers are taken. The cargo of copper arrives | The captain will not look at Wren | 10.5: six pots with nobody to beat them. 12.2: the captain’s line at the ferry |
| 10.3 The strait | Pass by the whirlpool | The cargo of copper goes down. Everybody lives | The captain laughs for an hour | 10.5: one shore beats boat hulls for lack of pots |
| 10.4 The two shores | Get both headmen to agree | One fire, both shores | The feud is paused for a night | 13.4: the tale that breaks “eternal” is told with one voice. 13.8: epilogue |
| 10.4 The two shores | Let the menehune build the drums, S-ST2 | The drums are there at dawn. Each shore plays alone | The feud goes on | 13.4: the tale is told with two voices that interrupt each other |
| 11.3 The storm, optional | Share the fire and the draft with Calla | Calla hands over the cut lines | She has chosen | 12.4: the Redactor doubts. 13.1: he steps aside and gets people out |
| 11.3 The storm, optional | Keep your distance | Nothing | She goes back to her desk | 12.4: no doubt. 13.1: the Author strikes him out |

The structure is the cheapest one that carries each choice: one path, lines that change with the state. Only the reader of the last page and the Redactor’s fate change who is on stage.

## Old choices paid off here

| Flag | Set in | Paid off in |
| --- | --- | --- |
| `clue_blank_page`, `clue_wild_man_page`, `clue_not_in_register`, `clue_storm`, `clue_brother` | Prologue, Acts I and II | 8.5: the character sheet lists only the clues the player saw |
| `tessel_read_page` | Tab 11 | 8.4: Wren admits she told the truth |
| `heard_gran` | Slice, 4.1 | 9.2: Pim reminds Wren of the evening at the drying racks |
| `wild_man_choice` | Slice, 4.4 | 9.5: he welcomes Wren, or has to be rewritten out of one word |
| `humbaba_path`, `humbaba_bound` | Tab 11 | Tab 16, 13.3 |
| `driven_out` | Tab 12 | Tab 16, 12.1 |

## Beat sheet

| Chapter | Setup | Tension | Twist | Resolution | Quiet beat |
| --- | --- | --- | --- | --- | --- |
| 8 | The memory comes back, word for word | The keys, the locked mill | Wren is the last page, and she died writing it | Wren learns to rewrite | Reading her long drafts by the window |
| 9 | Stillmere again, with new eyes | Two tellings, one page | The dragon comes out whole and nobody has to kill it | The land gets its Warden back | Cheese with the Wild Man |

The genre’s usual twist here would be “the mentor lied”. This one is shown in the game state instead: the character sheet that was empty for eight chapters writes itself.

## Chapter 8. The rough draft

### 8.1 The same words

Any rest point, after two of the three Act II lands. Night. Clue 9: the caption is the prologue’s caption, to the letter.

```
~ c8_rest
A fire. The book closed beside you. You are tired enough to remember.
You remember one thing from when you were small.
A window. Rain on it. A hand guiding yours across a page.
You know it by heart. It never changes.
Wren: It never changes. Not a word. Not the order of the words.
Wren: Pim tells one tale three ways before breakfast. I have told myself this one the same way for a year.
if Story.clue_storm
	Wren: Rain on a window. And rain is the one thing that makes me ill.
if Story.tessel_read_page
	Wren: Tessel said my page was in the book. I said she was lying.
Three feathers in the satchel, the colour of copper. “Burn one when you have a question you can bear.”
- Burn the first feather
	=> c8_feather
- Not yet
	The fire burns down. The words do not change. You can come back to this.
	=> END

~ c8_feather
The feather takes the flame without smoke. The sky above the fire goes dark, then bright.
Wings wide enough to carry an ox. A dog’s head, a lion’s claws, feathers like beaten copper.
Simurgh: Who taught you that memory?
Wren: Nobody taught it to me. It is mine.
Simurgh: Is a thing yours because nobody remembers giving it to you?
Simurgh: Who made her paper? Who kept her keys?
Wren: Master Bren kept the keys. At the Archive.
The Simurgh lowers one wing to the ground, like a ramp.
$> Story.feather_burned(1)
$> Story.travel("archive")
=> END
```

### 8.2 The keys

The Archive, the register room. Master Bren, forty years beside the Chronicler. He believes Wren is the child he and Neride never spoke of. He is wrong, and he is about to find out.

```
~ c8_bren
Master Bren: You came on a… No. Don’t tell me. I keep registers, I don’t keep secrets. Badly, both.
Wren: She had a place where she made her paper. You have the keys.
Master Bren: Pulpwater Mill. Yes. She went there to think. I went there to copy.
Master Bren: Her rough drafts. Common ink. She wrote them long and I copied them fair, and then she cut them.
Master Bren: I knew she cut them. Forgive me. I said nothing for forty years. It was a long nothing.
- Why did you never open the mill after she died?
	Master Bren: Because of what I thought I’d find. A cradle. Small clothes. I’m a foolish old man.
	Master Bren: You have her way of looking. I counted the years. They nearly fit.
- You think I am your child
	Master Bren: I have thought it every morning since you could carry a ledger. Forgive me.
	Master Bren: I never asked her. One doesn’t, with Neride. One copies.
Master Bren: Here. The big one is the door. The small one is her desk. I never used the small one.
$> Story.give_item("mill_keys")
Master Bren: I loved her, you see. I’m telling you because I never told her, and the keys are the same thing.
=> END
```

### 8.3 Pulpwater Mill

An old paper mill on a slow stream. Vats, drying lofts, a wheel that still turns. Two ways in: the door with the big key, or the millrace under the wheel for a player who came without seeing Master Bren. Inside, the drafts hang on lines like washing. This is the quiet beat: no enemies, and the player can read as many drafts as they like.

```
~ c8_mill
Paper everywhere. On lines, in stacks, pressed under stones. Brown ink, the plain kind.
You can read every word. None of it moves.
Wren: “Hodag. Hides near the cut woods and frightens the woodcutters without ever coming close.”
Wren: “A timber merchant swore he had caught one, and showed it at a fair, behind a curtain.”
Wren: That is a whole page. The book has three words.
Wren: Kappa. Kelpie. Tarantasio. Every one of them longer than the book.
In the margin of each, the same small hand: “Cut to here. Forgive me.”
- Read the draft of Ḫumbaba
	Wren: “Set over the cedars by the god of the wind. Killed doing what he was set to do.”
	Wren: She knew. She wrote it down and then she cut it down.
- Read the last sheet on the line
	Wren: “To whoever reads after me: do not trust my short pages.”
	Wren: She wrote that in the book too. In the margin. I thought it was modesty.
- Go up to the desk
	=> c8_desk
=> c8_mill
```

### 8.4 The last draft

The loft. Her desk under the only window. It is raining on the glass. The small key opens the drawer. Inside, one sheet in common ink, and Wren can read it.

```
~ c8_desk
A desk under a window. Rain on it.
You have never been in this room. You know where the inkwell is without looking.
$> Story.use_item("mill_keys")
One sheet in the drawer. Plain ink. Her hand, slower than usual.
Wren: “Wren. A small name, so that it can be said quickly when there is danger.”
Wren: “Remembers one thing from childhood. A window. Rain on it. A hand guiding a hand across a page.”
The words on the sheet and the words in your head are the same words.
Wren: Not like them. Them.
Wren: “Bleeds black and will think nothing of it. Sickens in the rain. Is not in any register.”
Wren: “Reads aloud what the rest of us have agreed to forget.”
if Story.tessel_read_page
	Wren: Tessel read me this. In a hut that smelled of fish glue. I told her she was a liar.
A line struck through, once, with care. You can still read it.
Wren: “Goes out to find the creatures, and bring them back into the book.”
Wren: And over it: “and bring them home.”
The last line is ruled and empty. In the margin: “Not mine to write.”
Wren: She was writing a person. It costs the writer’s voice. Everyone knows that. It is the first rule.
Wren: She sat down at her desk at the Archive to copy this in living ink. And she got to the last line.
Wren: I found her. I picked up the page in front of her. It was blank to me.
Wren: Nobody can read their own page.
- Take the draft with you
	$> Story.draft_kept = "carried"
	$> Story.give_item("wren_draft")
	It folds in four. It weighs nothing. You put it next to the feathers.
- Leave it where she left it
	$> Story.draft_kept = "left"
	You close the drawer. Some things belong to a desk.
=> c8_sheet
```

### 8.5 The character sheet

No dialogue box. The menu opens by itself on the character sheet, which has been empty since the prologue, and it writes itself line by line in the Chronicler’s hand. Only the clues the player actually saw are listed. The others stay as blank ruled lines.

```
~ c8_sheet
$> Story.open_menu("character_sheet")
Wren. Page the last. In the hand of Neride Auvenn, the Chronicler.
if Story.clue_blank_page
	Could not read the page on her desk. It was this one.
if Story.clue_wild_man_page
	The Wild Man turned to a page and found it white as milk. He had found you.
if Story.clue_not_in_register
	Not in the Redactor’s list. Not in Master Bren’s registers. Pages are not people, to a register.
if Story.clue_storm
	Sickens in the rain. Ink runs.
if Story.clue_brother
	A Warden said “brother”. It was being exact.
Last line: empty.
$> Story.reveal_sheet()
=> c8_plain
```

### 8.6 Plain words

The mill yard. The rain has stopped. The Simurgh is waiting on the wheel, and for the first time it does not ask questions. Wren learns the third gesture.

```
~ c8_plain
Simurgh: She asked me to watch you. I have watched you since the cell with the candle.
Wren: You speak plainly now.
Simurgh: You can bear it now. That was the only rule.
Wren: I am a page.
Simurgh: You are the last page. You are also standing in a yard with wet boots. Both are true.
Simurgh: She cut every tale she wrote, because she was told to. Then she wrote one she would not cut.
Simurgh: She gave you one true memory. Hers. The day she was taught to write.
- Why leave the last line empty?
	Simurgh: Because a page with a last line is finished. She wanted you to be able to go on.
- Who wrote the first page?
	Simurgh: A frightened man. You will meet him. Not yet.
Simurgh: You have catalogued. You have written in margins. Margins can be cut off.
Simurgh: Now do what she did here and never dared do there. Put the whole tale in the page.
Simurgh: Rewrite. Aloud, in front of someone who knows the tale. The ink will hold what is agreed.
$> Story.teach("rewrite")
Simurgh: Start where you started. There is a lake with three words on it.
Simurgh: Two feathers. Do not burn one to ask what you already know.
=> END
```

## Chapter 9. The first lines

### 9.1 Stillmere, again

The landing at Stillmere. Same mist, same reeds. The player opens the Bestiary and the Act I pages now show their cut edges: a visual change in the book, where the margins look trimmed. Pim gives mission M-09.

```
~ c9_landing
Pim: You’re back! You look different. Did you get taller? No. You look like you slept.
Wren: I found out why my pages are short.
Pim: Because whoever wrote them never asked Gran.
Wren: She asked. She wrote it all down, and then she was made to cut it.
if Story.pim_guides
	Pim: I showed you where the hodag drinks. You wrote three words. I counted.
else
	Pim: I followed you for a week and you wrote three words a beast. I counted.
Pim: The lake’s wrong since you put the dragon in the book. No fever, fine. No fish either.
Pim: The reeds don’t know which way to grow. Gran says a lake wants its owner.
- I can write it whole now
	Pim: Whole like Gran’s, or whole like the boatmen’s? They’re not the same whole.
- What do the boatmen say?
	Pim: Ask at the ferry. They’ll tell you for free. You can’t stop them.
$> Story.first_lines_quest = true
=> END
```

### 9.2 Two tellings

The ferry shed, evening. The old ferryman tells the boatmen’s version. Gran’s version can be written only if the player finished S-AQ1, “Pim’s sister”, and heard it from Gran herself. Without it the option is not there and the boatmen’s telling is written. Both are whole tales: the only thing that changes is who stopped the dragon.

```
~ c9_two_tales
Ferryman: The dragon had the lake hundreds of years. Hid in the shallows. Breathed fever on us.
Ferryman: Then a knight rode down for the glory of it and killed the thing. First lord of Wyrmcrest.
Ferryman: That’s why there’s a serpent on the gate. And the lake sank after, and the bones are in the shrine.
if Story.heard_gran
	Pim: That’s not how I told you at the drying racks. There’s no knight in Gran’s.
if Story.gran_told
	Wren: Gran says a holy man came down to help the boatmen. No horse. No glory.
	Ferryman: Gran’s people say that. Gran’s people never had a crest to polish.
Wren: Both tellings agree on the lake, the reeds, the fever, the fear of drained marshes, the bones.
Wren: They disagree on one line. I have to write one line.
- Write the boatmen’s telling: a knight, for glory
	$> Story.tarantasio_version = "boatmen"
	Ferryman: Write it big. He’d have liked that.
- Write Gran’s telling: a holy man, to help [if Story.gran_told /]
	$> Story.tarantasio_version = "gran"
	Pim: She’ll pretend she doesn’t care. Then she’ll ask you to read it twice.
Wren: Then I read it at the lake. Aloud. Come and tell me if I get it wrong.
=> END
```

### 9.3 The whole page

The lake shore at dusk. Pim, the ferryman and half the village stand well back. No fight. The player holds the Rewrite gesture while the lines appear, and the people on the shore join in on the lines they know. Rewrites in the main story do not use up the stock of living ink.

```
~ c9_rewrite
The page says: “Tarantasio. Devours. Fouls the air. Kill.”
You do not strike the words out. You write around them until they are small.
Wren: For centuries the dragon held the lake and the land around it.
Wren: It lies in the shallows, among the reeds. Its breath brings the fever.
Ferryman: And it’s feared of them that drain marshes. Put that.
Wren: It fears those who drain the marsh.
if Story.tarantasio_version == "gran"
	Wren: A holy man came down to help the boatmen, and stopped it.
else
	Wren: A knight came down for glory, and killed it, and his house wears a serpent still.
Wren: After, the lake sank into the ground, and great bones are shown in a shrine.
$> Story.rewrite("tarantasio")
The ink lifts off the page like mist off water. The page stays written. Both things happen.
The lake swells. Something long turns over in the shallows, green and gold and the brown of old reeds.
Pim: It’s got colours. It never had colours.
It looks at the shore. The shore holds its breath. It breathes out, away from the houses.
The reeds nearest it turn yellow. The rest of the lake goes very still, the way it used to.
Wren: It is still dangerous. Nobody should swim there. Nobody ever should have.
Pim: It’s a dragon. It’s meant to be dangerous. It’s just meant to be dangerous there.
$> Story.upgrade_passage("tarantasio")
$> Story.warden_returned("stillmere")
=> END
```

### 9.4 The keep

The hall of Wyrmcrest. Lady Ilda. A serpent on every shield. Wren undid the redaction on her kelpie in chapter 3. Since then the Redactor has lent her another guard: the hodag he redacted at the landing, which now stands at her gate. She has heard the reading from the walls.

```
~ c9_ilda
Lady Ilda: I asked you to bring the dragon to the page. You have brought it back to my lake.
Wren: To its lake. The page is whole. It has a place again, and the place is not your villages.
if Story.tarantasio_version == "gran"
	Lady Ilda: And my ancestor is gone from the tale. A holy man. On foot.
	Lady Ilda: Four hundred years of shields, and the first one was painted by a liar.
else
	Lady Ilda: And my ancestor killed it. You wrote that. Yet there it swims.
	Wren: Tales take shape. He killed it in the tale. The tale is whole, so the dragon is too.
	Lady Ilda: Then my house is founded on a death that did not hold.
Lady Ilda: I bought a guard from the Redactor so that I would owe nothing to a legend.
Lady Ilda: You took the bars off my kelpie. He was gracious. He sent me your hodag in its place.
Lady Ilda: It gores poachers. In spring it gored a boy who was not a poacher.
- Give it back. You have a Warden now
	$> Story.ilda_choice = "returned"
	Lady Ilda: And owe my safety to a dragon. My grandfather would choke.
	Lady Ilda: Take the bars off it, then. I will write to Ostrand that Wyrmcrest keeps its own marsh.
	=> c9_hodag
- Keep what you paid for. He will come to collect
	$> Story.ilda_choice = "kept"
	Lady Ilda: He always does. Politely.
	Lady Ilda: I will keep it. A lady who can choose between two monsters is still choosing.
	=> END

~ c9_hodag
After the fight at the gate. The hodag lies on its side, spines flat, four black bars across its page.
$> Story.unredact("hodag")
$> Story.gain_ink(3)
Under the bars, your own first lines. “Horned, with a row of spines down its back.”
Wren: “Bellows, but keeps away from those who fell the trees.” It never came close to anyone.
Wren: What is told takes shape. What is written stays.
Wren: Hodag. Three lines were mine. Here is the rest, from her draft.
$> Story.rewrite("hodag")
It gets up, shakes itself, bellows once at nobody, and walks off toward the cut woods.
Lady Ilda: It never even looked at the gate.
=> END
```

### 9.5 Cheese

The woods of the valley above the marsh. The scene pays off the choice at the end of Act I. If Wren spared the Wild Man, he comes down by himself. If Wren catalogued him, the player finds his page, which says one word, and rewrites it from what he taught in Act I. Either way the scene ends with the same meal.

```
~ c9_wild_man
if Story.wild_man_choice == "spare"
	Wild Man: Lake smells right again. Fever smell, where it should be. I came down to say so.
	Wild Man: You left me out of your book. I didn’t forget. Wild folk don’t.
	Wren: I would write you whole now, if you wanted. I know how.
	Wild Man: Don’t want. Sit. Eat.
else
	The page says: “Wild.” One word, and a great deal of white.
	Wren: Covered in hair, a club on his shoulder. Kind, unless wronged.
	Wren: He taught the herders to make butter and cheese, forty winters, and kept his last secret.
	Wren: He is glad in the rain and sorrowful in the sun, for he knows the weather will turn.
	$> Story.rewrite("wild_man")
	The woods smell of smoke and sour milk. He is sitting on the log as if he never left it.
	Wild Man: One word. You kept me a whole season on one word.
	Wren: I was told one word was safer.
	Wild Man: Safer for who? Did you put the cheese in?
	Wren: I put the cheese in.
	Wild Man: Then sit. Eat.
He cuts the cheese with his thumb. It is very good. Nobody speaks for a while.
Wild Man: You still smell of book. That’s no insult. I know what kind of book now.
Wild Man: Somebody will have to read you one day. Sit still when they do. It tickles.
$> Story.save_at_rest()
=> END
```

## Bestiary pages

### Wren, the rough draft

Common ink, found at Pulpwater Mill. The page in the Bestiary itself stays blank to Wren until the ending.

| Line | Text |
| --- | --- |
| 1 | Wren. A small name, so that it can be said quickly when there is danger. |
| 2 | Remembers one thing from childhood. A window. Rain on it. A hand guiding a hand across a page. |
| 3 | Bleeds black and will think nothing of it. Sickens in the rain. Is not in any register. |
| 4 | Reads aloud what the rest of us have agreed to forget. |
| 5 | Goes out to find the creatures, and ~~bring them back into the book~~ bring them home. |
| 6 | \[ruled, empty\] Margin: Not mine to write. |

### Tarantasio, rewritten

| State | Text |
| --- | --- |
| As found | Devours. Fouls the air. Kill. |
| Rewritten, boatmen’s telling | For centuries the dragon held the lake and the land around it. It lies in the shallows, among the reeds. Its breath brings the fever. It fears those who drain the marsh. A knight came down for glory, and killed it, and his house wears a serpent still. After, the lake sank into the ground, and great bones are shown in a shrine. |
| Rewritten, Gran’s telling | The same, with one line changed: A holy man came down to help the boatmen, and stopped it. |

Passage, full form: **Marsh breath**. The numbers are for the mechanics document.

### The Wild Man, rewritten

| State | Text |
| --- | --- |
| As catalogued | Wild. |
| Rewritten | Covered in hair, a club on his shoulder. Kind, unless wronged. He taught the herders to make butter and cheese, and kept his last secret. He is glad in the rain and sorrowful in the sun, for he knows the weather will turn. |

### Hodag, rewritten

| State | Text |
| --- | --- |
| After the Redactor | Savage. \[four black bars\] Guards what it is set to guard. |
| After undoing the redaction | The three lines the player added in Act I come back. |
| Rewritten | A beast of the wooded marsh, horned and spined, foul-smelling and loud. It hides near the cut woods and frightens the woodcutters without ever coming close. A timber merchant swore he had caught one and showed it at a fair, behind a curtain, where it moved and bellowed and many paid to look. Later he owned that it was a trick. By then nobody cared. The hodag had been told too many times to stop being true. |

## New state hooks in this tab

| Hook | Kind | Meaning |
| --- | --- | --- |
| `Story.draft_kept` | text | “carried” or “left”. Read in 13.7 |
| `Story.first_lines_quest` | flag | M-09 has started |
| `Story.gran_told` | flag | Set by the mission system when S-AQ1 ends: Gran has told her version to Wren |
| `Story.tarantasio_version` | text | “boatmen” or “gran”. Read in 9.3, 9.4 and 13.8 |
| `Story.ilda_choice` | text | “returned” or “kept”. Read in 12.2 |
| `Story.feather_burned(n)` | call | Uses up a feather and plays the Simurgh’s arrival |
| `Story.travel(place)` | call | The Simurgh carries Wren to a place |
| `Story.use_item(id)`, `Story.open_menu(id)`, `Story.reveal_sheet()` | call | Item use, and the character sheet that writes itself |
| `Story.rewrite(creature)` | call | Replaces a short page with the whole tale. Main story rewrites cost no living ink |
| `Story.upgrade_passage(creature)` | call | Full form of a Passage |
| `Story.warden_returned(land)` | call | The land changes: weather, fish, reeds, what people say |
