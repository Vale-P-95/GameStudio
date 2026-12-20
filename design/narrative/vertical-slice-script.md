# Vertical slice script

English script for the first playable: a short prologue in the Archive and Act I at Stillmere. It follows the beat outline (tab 3) and the slice scope (tab 6): three creatures (hodag, kappa, Tarantasio), Pim, the Wild Man, the Redactor in one scene. Lady Ilda appears only as a letter. Master Bren, Calla and the kelpie are left for the full game.

Names are the ones approved on 20 December 2026 and may still change. Every spoken line stays under 120 characters.

## How to read this script

- Each scene has a short stage note and one dialogue block in Dialogue Manager syntax (version 4 of the addon in `addons/dialogue_manager`).
- A line that starts with a name is spoken. A line with no name is narration, shown as a caption.
- `Slice` is a placeholder name for the game state. The variables and calls used are listed at the end, so the mechanics design can rename them.
- Wren is never given a gender. Other people say “the apprentice” or “you”.
- The six clues of the twist are marked in the stage notes as Clue 1 to Clue 6. Nobody on screen comments on them.

## Prologue. The last night

### P1. Waking

The Archive, a copyist’s cell, night. Movement tutorial. Clue 2: Wren has exactly one childhood memory, and it reads like a written sentence.

```
~ p1_waking
A cold cell. A candle burned to the dish. Ink on your fingers, as always.
You remember one thing from when you were small.
A window. Rain on it. A hand guiding yours across a page.
You know it by heart. It never changes.
Wren: The lamp in her study is still lit. She never works this late.
=> END
```

### P2. The desk

The Chronicler’s study. Neride Auvenn sits dead at her desk, pen in hand. In front of her lies a loose page. Reading tutorial: the player uses Read on the page and gets nothing. Clue 1: to Wren the page is blank.

```
~ p2_desk
Wren: Chronicler? The candles are down. You asked me to wake you before dawn.
She does not answer. Her pen has dried in her hand.
Wren: Neride.
A loose page lies under her fingers. The ink on her hand is still wet.
- Read the page
	The page is blank.
	Wren: Wet ink on her fingers. Nothing on the page. That is not possible.
- Close her eyes
	Wren: The Bestiary says nothing about this. I have checked every page.
	A loose page lies under her fingers. It is blank.
set Slice.clue_blank_page = true
Behind you, in the great hall, something tears.
=> END
```

### P3. The unbinding

The great hall. The Bestiary lies open on its lectern and the binding thread has been cut. Pages empty one after another and shapes leave through the windows. A hooded figure runs along the gallery with a red thread in one fist: Tessel, unnamed here. No fight. The player crosses the hall while it comes apart.

```
~ p3_unbinding
The Bestiary is open. Its spine hangs loose, like a cut seam.
Ink runs off the pages and does not fall. It stands up.
Wren: Page forty. Page forty-one. They are leaving in order.
Someone runs along the gallery above. A red thread trails from one fist.
Wren: Stop. That thread belongs to the book.
Figure: It belonged to them first.
The figure is gone. The windows are full of wings, then empty.
=> END
```

### P4. Dawn

The Archive steps. A Chancery messenger hands over the empty book and a sealed order. Preparing ink is taught here in one step.

```
~ p4_dawn
Messenger: You are the Chronicler’s apprentice. The only one, I am told.
Wren: I am.
Messenger: Then this is yours. One Bestiary, empty. One order, sealed.
Messenger: Find what left this book. Read each one back onto its page.
Wren: There were one hundred and four pages.
Messenger: Then you have one hundred and four errands. Start at Stillmere. They have sent three letters.
- Who will bury her?
	Messenger: The Chancery buries its own. It is already arranged.
- Who cut the thread?
	Messenger: That is being looked into. It is not your errand.
Messenger: One more thing. The Redactor will want to see your work. He always does.
do Slice.give_item("bestiary")
=> END
```

## Act I. Stillmere

### 1.1 The landing

The boatmen’s village, morning fog. Nobody has slept. Something has been bellowing in the cut woods by the marsh for three nights. Pim, a village child, attaches to Wren at once.

```
~ s1_landing
Boatman: You’re the one from the Archive? We wrote for soldiers.
Wren: You wrote about a noise. I was sent for the noise.
Boatman: Three nights of it. Like a bull being skinned. Nobody takes the boats out.
Pim: It stinks, too. I smelled it from the drying racks. Like eggs and wet dog.
Boatman: Pim. Inside.
Pim: I know where the tracks are. He doesn’t.
- Show me the tracks
	Pim: This way. Mind the planks, the third one’s rotten.
	set Slice.pim_guides = true
- Stay inside, as you were told
	Pim: I’ll just follow you, then. That’s not the same as showing.
	set Slice.pim_guides = false
Boatman: If the dragon’s woken, a book won’t help you.
Wren: The page for this one does not mention a dragon.
=> END
```

### 1.2 Tracks

The cut woods at the marsh edge. Study tutorial: three things to find (tracks, the smell, the bellow). Each one writes a line on the hodag’s page. Pim comments as each is found.

```
~ s1_tracks_found
Pim: Horns did that. See? Two gouges, same height, every stump.
Wren: The page says only “Savage”. It does not say horns.
Pim: Then your page is short.
=> END

~ s1_smell_found
Pim: Told you. Eggs and wet dog.
Wren: Noted. “A sickening smell goes before it.”
=> END

~ s1_bellow_heard
Pim: It’s loud, but it never comes into the village. Why shout if you don’t come?
Wren: It hides near cut woods. It keeps away from the people who cut them.
Pim: So it’s scared of us?
Wren: The page does not say. I am only writing what I see.
=> END
```

### 1.3 The hodag

First fight. On the first hit Wren takes, the blood is black. Clue 3. Pim sees it from behind a stump. Nobody explains it.

```
~ s1_first_wound
Pim: You’re bleeding! It’s... why is your blood black? Mine’s red. Look.
Wren: It is ink. I work with ink.
Pim: That’s not how hands work.
=> END
```

### 1.4 The first name on the page

The hodag is down. Catalogue tutorial: Wren speaks the formula and the creature runs back onto its page as ink. The first Passage is granted.

```
~ s1_binding
The hodag is down. Its spines rise and fall. It is watching you.
Wren: What is told takes shape. What is written stays.
Wren: Hodag. Stay.
The beast comes apart into lines. The lines run up your arm and onto the page.
The page is warm. One passage on it glows and stays lit.
do Slice.catalogue("hodag")
do Slice.grant_passage("hodag")
Pim: It went in the book.
Wren: It went back in the book. There is a difference.
Pim: Is it dead?
Wren: It is written.
Pim: That’s not what I asked.
=> END
```

### 1.5 Reading at rest

A fire by the boats, evening. Rest tutorial: reading a page aloud keeps it bound and saves the game. Pim listens.

```
~ s1_rest
if Slice.pim_guides:
	Pim: I showed you the tracks. So I get to stay for this bit.
else:
	Pim: I followed you all day and you never sent me home. So I’m staying.
Wren: A page that is not read comes loose. So each night I read.
Pim: Out loud?
Wren: Out loud. That is the craft.
Wren: “Hodag. Savage. Horned. A sickening smell goes before it. Hides near cut woods.”
Pim: That’s all?
Wren: That is what is written.
Pim: Gran tells things longer than that, and she can’t even read.
do Slice.save_at_rest()
=> END
```

### 2.1 You smell of book

The thick woods of the valley that climbs from the marsh to the high pastures. The Wild Man blocks the path, club on his shoulder, and sniffs. Clue 4. He teaches tracking. Then he leafs through the Bestiary out of curiosity and stops at his own page. Clue 5: he says it is blank. Wren can read one word on it.

```
~ s2_wild_man
Wild Man: Stop there. Don’t talk yet.
He leans in and smells your hair, your collar, your hands.
Wild Man: You smell of book. That’s no insult. It’s a smell.
Wren: I am the apprentice of the Archive. I am looking for what left the Bestiary.
Wild Man: I left it. I’m wild by nature. Wrong me, and I’ll give you a fright.
- I have not wronged you
	Wild Man: Not yet. You walked loud, though. Everything from here to the lake heard you.
- The order says to bring back every page
	Wild Man: Orders. Sit down. You can’t even follow a goat yet.
Wild Man: First watch where it drinks. Then decide if it’s wicked.
Wild Man: Look low, look for water, look for what’s been eaten. Go on. Try the deer.
do Slice.teach("tracking")
=> END

~ s2_wild_man_book
Wild Man: Give it here. I want to see where they kept me.
He turns the pages with one thick finger, very gently.
Wild Man: That’s me? There’s nothing on it. White as milk.
You look. On his page there is one word: “Wild.”
- Tell him what it says
	Wren: It says “Wild”. One word.
	set Slice.told_wild_man = true
	Wild Man: Forty winters teaching herders to make cheese, and they kept one word.
- Say nothing
	Wren: You cannot see it?
	set Slice.told_wild_man = false
	Wild Man: White as milk, I said. Maybe a page doesn’t show itself to its owner.
set Slice.clue_wild_man_page = true
Wild Man: Something’s drowning cattle at the ford. Small. Green. Proud. Go and be polite to it.
=> END
```

### 2.2 The ford

The cattle ford below the woods. A drover has lost two oxen. The Bestiary page says one word. The drover knows the rest, as a rule everyone was taught as a child.

```
~ s2_ford
Drover: Two oxen in four days. Pulled under by the legs, in water I can stand in.
Wren: The page says “Drowns”.
Drover: Well, it does. But you don’t fight a river child. You bow to it.
Wren: Bow.
Drover: Low. It’s proud, it has to bow back. Then the water tips out of its head, and it’s weak as a kitten.
Drover: My mother put cucumbers in the stream every spring. We stopped. That’s on us.
do Slice.add_line("kappa", "bow")
do Slice.add_line("kappa", "cucumbers")
Wren: None of this is on the page.
Drover: Then who wrote your page never crossed a ford.
=> END
```

### 2.3 The river child

The ford at dusk. The kappa stands in the shallows. Two ways through: bow as the tale says, or wrestle, which the kappa loves and which is a real fight. Either way it returns to the page. The bow is the first creature brought back without a blow.

```
~ s2_kappa
A green child stands in the ford. A beak. A shell. A dish of water on its head.
It looks at you. It rolls its shoulders, like a wrestler.
- Bow, low
	You bow. The kappa stiffens. Then, because it must, it bows back.
	The water runs out of the dish and down its beak.
	It sits down in the ford, very small.
	set Slice.kappa_bowed = true
- Step into the water
	The kappa claps its hands, delighted. It has been waiting for someone to try.
	set Slice.kappa_bowed = false
	=> END
Wren: What is told takes shape. What is written stays.
Wren: Kappa. Stay.
do Slice.catalogue("kappa")
do Slice.grant_passage("kappa")
The drover puts a cucumber in the stream anyway.
=> END

~ s2_kappa_after_fight
The kappa lies on its shell, laughing. It taps the ground twice.
Wren: What is told takes shape. What is written stays.
Wren: Kappa. Stay.
do Slice.catalogue("kappa")
do Slice.grant_passage("kappa")
Drover: You could have just bowed.
=> END
```

### 3. The letter

In the slice the keep is not built. Lady Ilda’s request arrives as a sealed letter, handed over by the boatman at the landing.

```
~ s3_letter
Boatman: From the keep. Her own seal, the serpent one.
“To the Archive’s apprentice. The boatmen say the lake is breathing again.”
“My house killed that dragon once. It will do it twice, and you will hold the book.”
“Bring Tarantasio to the page and Wyrmcrest will remember it. Fail, and I never wrote to you.”
“Ilda of Wyrmcrest.”
Boatman: She never comes down here. Her grandfather’s grandfather killed it, they say. So they’re lords.
Pim: Gran says it wasn’t a lord at all.
Boatman: Your gran says a lot.
=> END
```

### 4.1 Gran’s version

The drying racks, evening. Tarantasio’s page says three things. Pim tells what Gran tells. Wren can listen but cannot write it yet: in the slice the only gesture is Catalogue.

```
~ s4_gran
Wren: “Tarantasio. Devours. Fouls the air. Kill.”
Pim: That’s the short one. Want Gran’s?
- Tell me
	Pim: It had the lake before anybody had boats. Hundreds of years.
	Pim: It hides in the shallows, in the reeds. Its breath gives you the fever.
	Pim: And it’s scared of one thing. People who drain marshes.
	Pim: Then a holy man came down to help the boatmen. Not a knight. Gran’s sure.
	Pim: After, the lake went down into the ground. They kept the bones in a shrine.
	Wren: The keep says it was their ancestor.
	Pim: Gran tells it different. There’s no knight in hers.
	set Slice.heard_gran = true
- Not now
	Pim: It’ll still be longer than yours tomorrow.
Wren: I can read a page. I do not know how to add to one.
Pim: Somebody wrote the first one. Just do what they did.
=> END
```

### 4.2 Before the lake

Optional. If the player returns to the Wild Man before the fight.

```
~ s4_wild_man_advice
Wild Man: The lake thing. I can smell it from here. Fever smell.
Wild Man: Don’t breathe where the reeds go yellow. Fight it where the water’s deep, or pull it where it’s thin.
Wild Man: And when it’s over, look at what’s left of your page. Then come and tell me it’s enough.
=> END
```

### 4.3 The dragon of the lake

The big fight: open lake, or lured into the shallows. Fever breath, reeds, low water. No dialogue during the fight except Pim’s shout from the bank.

```
~ s4_pim_shout
Pim: The yellow reeds! Don’t breathe by the yellow reeds!
=> END

~ s4_binding
The lake is still. Tarantasio lies half in the reeds, sides heaving.
It is very old. It looks at the water, not at you.
Wren: What is told takes shape. What is written stays.
Wren: Tarantasio. Stay.
The dragon goes onto the page a coil at a time. It takes a long while.
do Slice.catalogue("tarantasio")
do Slice.grant_passage("tarantasio")
if Slice.heard_gran:
	Three words on the page. You have heard at least ten more.
else:
	Three words on the page, for something that held a lake for centuries.
Pim: It didn’t look at you once. Did you see?
=> END
```

### 4.4 The Redactor

The landing, the same evening. A Chancery barge. Ostrand steps down with two clerks. He is courteous. He checks a list, and Wren is not on it. Clue 6. He leafs through the Bestiary and rests a long time on one page that Wren sees as blank. Then he redacts the hodag’s page on the spot. The hodag comes back out: same beast, black bars across its body, parts of it white as paper. It obeys him.

```
~ s4_redactor
Redactor: The apprentice. Three pages in six days. Excellent work.
if Slice.kappa_bowed:
	Redactor: And the kappa taken with a bow, I hear. How very old-fashioned.
else:
	Redactor: And the kappa wrestled down in a ford, I hear. Vigorous.
Wren: Redactor.
Redactor: A formality first. Clerk, the register of Archive staff.
Clerk: Auvenn, Neride, Chronicler. Bren, keeper of stacks. Eleven copyists. No apprentice, sir.
Redactor: No apprentice. How untidy of someone.
- I have worked there all my life
	Redactor: I do not doubt it for a moment. I only note what is written.
- Then the register is wrong
	Redactor: Registers are sometimes short. That is rather my field.
set Slice.clue_not_in_register = true
Redactor: May I? Thank you.
He turns the pages quickly. Then he stops, and reads one page for a long time.
You can see the page from where you stand. It is blank.
Redactor: Your teacher had a fine hand. You are a well-made instrument.
Redactor: Now. The hodag. Allow me one small correction.
He draws four black lines across the page. He does not hurry.
The hodag climbs back out of the book. Black bars cross its flank. Where words were, it is white as paper.
It does not bellow. It does not hide. It stands at his heel.
do Slice.redact("hodag")
Pim: What did you do to it?
Redactor: I don’t hate the creature, child. I simplify it.
Redactor: “Savage” was enough for it to guard a keep. The rest was only noise.
=> END
```

### 4.5 The one in the woods

Same scene, continued. The Redactor has smelled, or been told, that something lives above the marsh. This is the slice’s one choice. Its consequence belongs to chapter 9 and is not shown.

```
~ s4_choice
Redactor: One last errand here. There is a page loose in the woods. “Wild”, I believe.
Redactor: Catalogue it before you leave. One word is a very easy page to keep.
Pim: He taught Gran’s father the cheese. You can’t.
- I will bring him in
	Redactor: Of course you will. That is what you are for.
	set Slice.wild_man_choice = "catalogue"
	=> s4_wild_man_catalogue
- There is nothing in those woods but goats
	Redactor: Goats. I shall write “goats”. I do like to have something written.
	set Slice.wild_man_choice = "spare"
	=> s4_wild_man_spare

~ s4_wild_man_catalogue
The Wild Man is waiting on the path. He has put the club down.
Wild Man: I heard the boat. I smelled him. He smells of nothing at all.
if Slice.told_wild_man:
	Wild Man: One word, you said it was. Read it kindly, at least.
else:
	Wild Man: You never told me what it says. Don’t tell me now. Just read it kindly.
Wren: What is told takes shape. What is written stays.
Wren: Wild Man. Stay.
do Slice.catalogue("wild_man")
The page takes him. It still says one word.
=> s4_end

~ s4_wild_man_spare
The Wild Man is waiting on the path, club across his knees.
Wild Man: You lied to a man with a pen. For me.
Wren: I told him what was written. Nothing is written about you. Not enough.
Wild Man: Hm. You smell a little less of book today.
=> s4_end
```

### 4.6 What is missing

Night, the fire by the boats. End of the slice. Wren opens the hodag’s page: four black bars, and under them the lines the player wrote in chapter 1 can still be made out.

```
~ s4_end
The barge is gone. The fire is low. You open the book to read, as the craft requires.
The hodag’s page: four black bars. Under them you can still make out your own hand.
Wren: “Horned. A sickening smell goes before it. Hides near cut woods.”
Wren: I wrote that. He crossed it out. So a page can be changed.
Wren: Then the question is not what the page says.
Wren: The question is what is missing.
Pim: Read me the dragon one. This time I’ll say Gran’s bits, and you say yours.
do Slice.save_at_rest()
=> END
```

## Bestiary pages

Each page has three states. “As found” is the redacted text left by the Chancery, and what the creature is when it first walks out. “Lines the player can add” fill in during the slice through study, and appear in Wren’s hand. “The whole tale” is the reference text for the full game: it is what the page will say once it can be rewritten, in Act III.

The binding formula, spoken by Wren each time: “What is told takes shape. What is written stays. \[Name\]. Stay.”

### Hodag

| State | Text |
| --- | --- |
| As found | Savage. |
| Line: tracks | Horned, with a row of spines down its back. |
| Line: smell | A sickening smell goes before it. |
| Line: bellow | Hides in marsh and cut woods. Bellows, but keeps away from those who fell the trees. |
| After the Redactor | Savage. \[four black bars\] Guards what it is set to guard. |
| The whole tale | A beast of the wooded marsh, horned and spined, foul-smelling and loud. It hides near the cut woods and frightens the woodcutters without ever coming close. A timber merchant swore he had caught one and showed it at a fair, behind a curtain, where it moved and bellowed and many paid to look. Later he owned that it was a trick. By then nobody cared. The hodag had been told too many times to stop being true. |

Passage granted: **Bellow**. A roar that staggers what is near and sends small creatures running.

### Kappa

| State | Text |
| --- | --- |
| As found | Drowns. |
| Line: seen | The size of a child. Green, beaked, web-handed, with a shell on its back and a dish of water on its head. |
| Line: bow | Bow to it and it must bow back. The dish empties and its strength goes. |
| Line: cucumbers | Fond of cucumbers, and of wrestling. |
| The whole tale | A spirit of rivers, ponds and fords. Once it was a killer: it drowned people and dragged horses and oxen under. Now it is more mischief than malice. A farmer saw one hauling his horse into the river. The horse hauled the kappa to the stable instead, and the farmer tore off its arm. The kappa wept and begged for it. In return it swore to do no more harm and gave him the recipe for a medicine. People still leave cucumbers in the stream. |

Passage granted: **River grip**. Pull a foe off balance, or yourself across a short stretch of water.

### Tarantasio

| State | Text |
| --- | --- |
| As found | Devours. Fouls the air. Kill. |
| Line: seen | A great water serpent. It lies in the shallows, among the reeds. |
| Line: breath | Its breath brings fever. The reeds yellow where it has breathed. |
| Heard, not yet written | It fears those who drain the marsh. Someone stopped it once, and afterwards the lake sank into the ground. |
| The whole tale, boatmen’s telling | For centuries the dragon held the lake and the land around it. A knight came for glory and killed it, and his house has carried a serpent on its crest ever since. After, the lake sank away, and great bones are still shown in a shrine. |
| The whole tale, Gran’s telling | For centuries the dragon held the lake and the land around it. A holy man came down to help the boatmen and stopped it. After, the lake sank away, and great bones are still shown in a shrine. |

Passage granted, not usable in the slice: **Marsh breath**. Shown on the page as a reward and a promise.

### The Wild Man

| State | Text |
| --- | --- |
| As found | Wild. |
| What he sees | Nothing. To him the page is blank. |
| The whole tale | A man of the high woods, huge, hairy from head to foot, with a club. He lives alone and keeps from villages. He knows the secrets of plants, beasts and weather, and he taught the herders to work milk. On an old house wall there is a painting of him with words beside it: “I am a wild man by nature. Who wrongs me, I frighten.” Respect him and you learn the wood. Wrong him and you run. |

## State hooks used in this script

Placeholders for the mechanics design. Names can change. What matters is what each one records.

| Hook | Kind | Meaning |
| --- | --- | --- |
| `Slice.clue_blank_page` | flag | Wren tried to read the Chronicler’s last page |
| `Slice.clue_wild_man_page` | flag | The Wild Man looked at his own page |
| `Slice.clue_not_in_register` | flag | The register scene has played |
| `Slice.pim_guides` | flag | Pim leads to the tracks, or trails behind |
| `Slice.kappa_bowed` | flag | The kappa was won by the bow, not by wrestling |
| `Slice.heard_gran` | flag | The player heard Gran’s telling of the dragon |
| `Slice.wild_man_choice` | text | “catalogue” or “spare”. Read again in chapter 9 |
| `Slice.give_item(id)` | call | Hands over an item |
| `Slice.teach(id)` | call | Unlocks a skill, here tracking |
| `Slice.add_line(creature, line)` | call | Writes one study line on a page |
| `Slice.catalogue(creature)` | call | Returns a creature to its page |
| `Slice.grant_passage(creature)` | call | Grants the Passage of that page |
| `Slice.redact(creature)` | call | Marks a page as redacted by the Chancery |
| `Slice.save_at_rest()` | call | Reading at rest: saves the game |
