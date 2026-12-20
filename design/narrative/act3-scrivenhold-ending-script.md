# Act III script: Scrivenhold and the ending

English script for chapter 12, “At the gates of Scrivenhold”, and chapter 13, “The first page and the last line”. Same format and notation as tabs 14 and 15. The table of choices for all of Act III is in tab 14.

There is one ending, “The open book”. What the player chose earlier changes who is on stage and what the epilogue shows, never whether the ending is reached.

One new name, approved by Valerio: the Author’s true name, **Edmer Reed**.

## Beat sheet

| Chapter | Setup | Tension | Twist | Resolution | Quiet beat |
| --- | --- | --- | --- | --- | --- |
| 12 | A camp outside the capital | The guardians, the sick quarter, the nue | The Redactor has known since the landing at Stillmere | He cuts the first stitch. The second feather | The camp fire, with whoever came |
| 13 | The Author stands up | Three lines, three tales | He was a frightened scribe, and his fear has a page | A name, a reader, a last line | Being read aloud, and holding still |

The usual move here is a final boss who explains himself. The Author cannot explain anything: he can only say his three lines until the player takes them away, and the last enemy is the thing he was afraid of.

## Chapter 12. At the gates of Scrivenhold

### 12.1 The camp

A rise outside the walls of Scrivenhold. Rain coming. Whoever gives the mission depends on F-03: Tessel if Wren backed her, Master Bren otherwise. People from the lands Wren has been through have walked here by themselves. This is the quiet beat of the chapter.

```
~ c12_camp
if Story.gates_giver == "tessel"
	Tessel: Two things at the gate. Stone, with faces. They’ve turned back every one of mine for ten years.
	Tessel: They don’t fight. They just don’t move. I’ve never hated anything so patient.
else
	Master Bren: I walked. Forgive me, I’m slow. They say the first page turns in its sleep.
	Master Bren: The guardians at the gate let me out. I don’t know that they’ll let you in. They look at one so.
if Story.driven_out
	A cart from the Hollow Plains. The woman who came out of the belly is holding a loaf in a cloth.
	if Story.answer_to_saved == "left"
		Swallowed Woman: You went when we told you to go. Nobody does that. We talked about it all winter.
	else
		Swallowed Woman: You said we were alive because of what you are. It took us a winter to say yes.
	Swallowed Woman: It’s bread. It isn’t sorry enough. It’s what we have.
if Story.ilda_choice == "returned"
	Six flat boats on the canal below, each with a serpent painted out and a reed painted in.
	Wren: Wyrmcrest boats. She changed the crest.
- How do I get past the guardians?
	if Story.gates_giver == "tessel"
		Tessel: They let through whoever is no threat to the city. I always was. You might not be.
	else
		Master Bren: Neride used to walk through with a page in her hand. A long one. Before she cut it.
- Is there another way in?
	if Story.munaciello_way
		Wren: There is a small monk in the alleys who leaves me coins. I have told nobody. I will not start now.
	else
		Nobody here knows one. If there is one, it belongs to someone who does not like being talked about.
$> Story.gates_quest = true
$> Story.save_at_rest()
=> END
```

### 12.2 The guardians

The great gate. Two lamassu, one each side: a bull’s body, an eagle’s wings, a bearded human face under a horned cap, taller than two people. From the front they stand still, from the side they seem to walk. They never attack without cause. They pass whoever does not threaten the city, and a whole page is the proof. The other way in is the tunnels of S-CA1, for a player who kept the secret.

```
~ c12_gates
Left Lamassu: What do you carry?
Wren: A book.
Right Lamassu: The city has books.
Wren: This one has a whole page in it.
Left Lamassu: Read.
Wren: For centuries the dragon held the lake and the land around it. It lies in the shallows…
You read all of it. They do not blink. Rain starts on the stone wings.
Right Lamassu: Nothing is left out.
Left Lamassu: A page with nothing left out threatens no city. We have waited for one.
Right Lamassu: What is inside the walls now is made of pages with holes. It threatens the city. Pass.
$> Story.entered_city = true
=> c12_canal

~ c12_tunnels
A grating behind a tannery. A coin on the top step, still warm. You say nothing. You go down.
You come up in a cellar inside the walls with one more coin than you had.
$> Story.entered_city = true
=> c12_canal

~ c12_canal
The inner canal, the only way up to the high quarters.
if Story.ilda_choice == "kept"
	At the lock, four black bars and a row of spines. “Savage. Guards what it is set to guard.”
	Wren: My first page. He set it at his door.
	A fight on the lock gates. You win. The bars stay. You have no time to undo them tonight.
else
	A Wyrmcrest boatman poles you through the lock. He does not ask for a coin. He asks for the dragon.
	Boatman: Is it true it’s got colours now?
if Story.strait_choice == "cliff"
	The captain from the Narrows is at the upper quay, with a crew six short. He nods. That is all.
elif Story.strait_choice == "whirlpool"
	The captain from the Narrows is at the upper quay in half a boat. He waves with his whole arm.
=> END
```

### 12.3 The cry on the roofs

The high quarters, a moonless night. Shutters closed, a physician’s lamp in every third window. The nue: a monkey’s head, a raccoon dog’s body, a tiger’s legs, a snake for a tail, moving inside a black cloud. Its cry is like a thrush singing sadly, and whoever hears it sickens. It is the Redactor’s own redacted creature, and it has stopped obeying. Fight across the rooftops: the player has to strike into the cloud, as the tale says. Living ink.

```
~ c12_nue_warning
Physician: Fever, then a kind of sadness, then they stop getting up. Prayer does nothing. I have tried medicine.
Physician: It began with people who signed a petition. Then their neighbours. Then the clerks who took the petition.
A bird sings somewhere overhead. A sweet, sad song. The physician covers her ears before she thinks.
Wren: “Nue. Sickens the enemies of the Chancery.” And four bars.
Physician: Everyone is somebody’s enemy if you leave the page that short.
=> END

~ c12_nue_after
It has fallen on the roof of the Chancery itself. The cloud is thinning. The snake tail is still angry.
$> Story.unredact("nue")
$> Story.gain_ink(4)
Under the bars: “Comes on moonless nights, in a black cloud, over great houses. Its cry brings sickness.”
Wren: Great houses. Not enemies. It sat on the greatest house it could find. This one.
Wren: What is told takes shape. What is written stays.
Wren: Nue. Stay.
$> Story.catalogue("nue")
$> Story.grant_passage("nue")
Below you, through a skylight: a long hall, one lamp, one desk, one very old book on a stand.
=> END
```

### 12.4 The Redactor

The hall of the first page, under a glass roof. The Chancery’s own copy of the Bestiary’s first leaf is stitched to a stand with red thread. Ostrand is alone, with a paper knife. He is courteous. He does not raise his voice. If the player has Calla’s cut lines, one of them is in his own hand, and it is the only thing that makes him doubt.

```
~ c12_redactor
Redactor: The apprentice. Do come down. Mind the glass.
Redactor: You have undone eleven of my corrections. I kept count. One likes to have something written.
Wren: You knew what I was. At the landing. You stopped at a page.
Redactor: I stopped at a page that was looking back at me. Yes. I have known since then.
Redactor: I let you walk. A page that fills other pages is a useful instrument. For a while.
- Why not redact me?
	Redactor: One cannot correct a page that has no last line. There is nothing to rule the bars against.
	Redactor: She was cleverer than I allowed. I do allow it now.
- What do you want with the first page?
	Redactor: The book wants a Voice. She made one out of paper, in secret, and it has opinions.
	Redactor: I should prefer the Voice to be a man who can be held to account. I am very accountable.
Redactor: A world in which nobody need fear a creature. That is all I have ever cut toward.
- Show him the strip in his own hand [if Story.calla_lines /]
	The oldest strip in Calla’s bundle. A young, careful hand. A blot where the pen stopped.
	Wren: “It keeps away from the children.” You cut this. Your first. You blotted it.
	Redactor: …The kelpie. Thirty years ago. A boy had drowned and the town wanted one word. I gave them one.
	Redactor: She kept them. Calla. I told her to burn them.
	Redactor: I did not sleep that night. I had forgotten that I did not sleep.
	$> Story.redactor_doubts = true
- Read him a whole page
	Wren: In the beginning there were seven moons. It loved them, and swallowed six…
	Redactor: Charming. And at the end of it the thing still rises. I offer a world where it does not.
	$> Story.redactor_doubts = false
- There is nothing to say to you
	$> Story.redactor_doubts = false
if Story.redactor_doubts
	Redactor: I am no longer certain. That is not a condition I know how to work in.
	Redactor: Then let the first page judge. It is without error. It says so.
else
	Redactor: You free them. Your friend with the knife frees them. I merely free the one that matters.
He cuts the red thread on the stand. One stroke. It is the same gesture as Tessel’s. It makes the same sound.
$> Story.first_stitch_cut = true
=> c12_rain

~ c12_rain
The first page lifts off the stand by itself. The glass roof goes, all of it, at once.
Rain. A great deal of it. You are cut in a dozen places, and the cuts run black, and the black runs thin.
Wren: Sickens in the rain. Ink runs. She wrote that. She might have written “carries an umbrella”.
You cannot get up. The feathers are in the satchel. Your hands remember where.
$> Story.feather_burned(2)
Copper wings over the broken roof. The rain stops falling on you. It still falls everywhere else.
Simurgh: I can mend ink. I have done it for a boy with white hair, and for his son. Hold still.
Simurgh: I cannot keep you dry for ever, and I cannot read you your page. Someone else must do that.
Simurgh: One feather. Do not burn it for yourself. Get up. He is standing.
$> Story.heal_full()
=> END
```

## Chapter 13. The first page and the last line

### 13.1 The Author

The hall, roofless, in the rain. The Author has come out of the first page: very tall, in a judge’s robes, with a face like a seal pressed in wax. He speaks only the three lines of his own page. He does not know the Redactor, because the Redactor is not written anywhere.

```
~ c13_author
Author: Just. Eternal. Without error.
Redactor: Author. I am Ostrand, Redactor of your Chancery. I have kept your book for thirty years.
Author: Just. Eternal. Without error.
Redactor: I cut the stitch. I am to be your Voice.
The Author looks at him the way one looks at a word one does not remember writing.
if Story.redactor_doubts
	Redactor: …He has three lines. I have spent my life shortening things for a man with three lines.
	Redactor: There are four thousand people asleep in this quarter. I can at least do what a clerk does.
	He puts the paper knife on the desk and goes, quickly, to wake the streets.
	$> Story.redactor_fate = "aside"
else
	The Author raises one hand and rules a line in the air. Four black bars close across Ostrand’s chest.
	He stands very straight with his mouth a little open. He has been simplified.
	$> Story.redactor_fate = "struck"
Author: Just. Eternal. Without error.
=> c13_just
```

### 13.2 The fight, and how the lines fall

Three phases, one for each line of the Author’s page. In each phase the Author fights in the manner of his line: as a judge who sentences, as a thing that will not wear down, as a hand that never misses. He cannot be worn down by blows. At the end of each phase the player opens the Bestiary and reads him a whole tale. The right tale breaks the line. A wrong one costs nothing: the Author answers with his line and the player chooses again. The wrong options shown are pages the player has. The three right ones can never be missing: the moon belongs to chapter 10, which is required, the Chronicler’s margins are in the book from the prologue, and Ḫumbaba’s tale is among the drafts at Pulpwater Mill even for a player who skipped Cedar Deep.

### 13.3 “Just”

```
~ c13_just
Author: Just.
The word hangs over the hall like a lintel. Choose a page and read it to him.
- Ḫumbaba, set over the cedars
	=> c13_just_falls
- Tarantasio, who held the lake
	Author: Just. It fouled the air. It was sentenced.
	=> c13_just
- The Bakunawa, who swallowed six moons
	Author: Just. It stole. It was sentenced.
	=> c13_just

~ c13_just_falls
Wren: Set over the cedars by the god of the wind, to keep them. His voice is the flood. His breath is fire.
Wren: Two came for the timber and for a name. He did what he was set to do. They killed him for it.
Wren: Your book says “Terrible. Slain.” Whose justice was that?
if Story.humbaba_bound
	Wren: I put him on that page by force. Seven fires. An old man will not look at me. I was just, too.
	Wren: I change the first word now. “Guardian.” It should have been the first word.
elif Story.humbaba_path == "pact"
	Wren: He would not go in while the page said “Terrible” first. I change the first word now. “Guardian.”
	Far to the west, seven lights rise over the cedars, and go quiet. He has gone in. By himself.
else
	Wren: I never walked his forest. I read her draft of him at the mill. It was enough to know this page lies.
	Wren: I change the first word now. “Guardian.” Someone should go and tell him.
$> Story.rewrite("humbaba")
The word “Just” comes off the Author like a seal lifting off wax.
Author: …Was he doing his duty? I never asked. Nobody was to ask.
$> Story.author_line_falls(1)
=> c13_eternal
```

### 13.4 “Eternal”

```
~ c13_eternal
Author: Eternal.
- The moon that comes back
	=> c13_eternal_falls
- The hodag, told too many times to stop being true
	Author: Eternal. As I am.
	=> c13_eternal
- Yamata no Orochi, the invincible
	Author: Eternal. It was not. I am.
	=> c13_eternal

~ c13_eternal_falls
Wren: In the beginning there were seven moons. Six are gone. Nothing stopped that.
Wren: The last one is not eternal either. It is swallowed every time. It comes back because people are loud.
if Story.shores_together
	Wren: Two shores that hate each other, on one sandbar, with forty pots. That is what “always” is made of.
else
	Wren: Two shores that would not stand together, each beating its own drum. Even so. It came back.
Wren: Nothing here lasts by being written once. It lasts by being told again.
The word “Eternal” runs down him in the rain.
Author: How long have I been standing here?
$> Story.author_line_falls(2)
=> c13_error
```

### 13.5 “Without error”

```
~ c13_error
Author: Without error.
- The Chronicler’s margins
	=> c13_error_falls
- The nue, that sat on the greatest house
	Author: Without error. It was corrected.
	=> c13_error
- The kappa, taken with a bow
	Author: Without error.
	=> c13_error

~ c13_error_falls
Wren: “To whoever reads after me: do not trust my short pages.” Neride Auvenn. In the margin of your book.
Wren: “Cut to here. Forgive me.” On every draft she made. She knew each cut was a mistake and made it.
Wren: And once she struck a line of her own, because it was wrong, and wrote a better one over it.
if Story.draft_kept == "carried"
	You hold up the draft. The struck line shows through the rain.
Wren: The book has errors. The best thing in it is a correction. You are its first page. Read it.
The last line of his page does not fall. It tears. Behind it there is nothing written at all.
Author: I think… I think I made a mistake.
$> Story.author_line_falls(3)
=> c13_feather
```

### 13.6 The third feather

The Author’s page is empty and he is still standing. A page cannot be left empty. Wren does not know what was there before the three lines. The third feather is for this.

```
~ c13_feather
A tall man in a robe that no longer says anything. He is looking at his hands.
Wren: I can take lines away. I cannot give back what he cut himself. I never heard it. Nobody alive has.
$> Story.feather_burned(3)
No wings this time. Only a scatter of seeds on the wet floor, and among them strips of very old paper.
Simurgh: I was there. I am always there. These are the lines he took out of his own page.
Simurgh: Read them to him. Then stand back. They are not gentle.
Wren: “A scribe, in a city by the sea, in the house of a king.”
Wren: “In that house lived a small cat. It grew. It ate the hens, then the herds, then the people.”
Wren: “He wrote down the name of each one it took. When the city was empty he had the only full list.”
Wren: “He was afraid.”
The Author makes a sound. It is the first sound of his that is not a word.
Author: It is behind me. Is it behind me? I wrote that I was not afraid. I wrote it first.
The second page of the book turns by itself. Something small and striped steps out of it, mewing.
It is the size of a kitten for exactly one breath.
$> Story.release("nunda")
=> END
```

### 13.7 The nunda

The last fight. The nunda: a cat larger than any animal known, never full, the thing that emptied a city. It hunts through the roofless hall and out into the square. The lamassu hold the gate shut behind it so that it has only the square. If the Redactor stepped aside, the square is empty of people. If he was struck out, the player must also keep the nunda off the houses. It never dies: beaten, it goes back to its page, and this time the page is whole.

```
~ c13_nunda_after
It lies across the Chancery steps, as long as the steps. Its sides go in and out. It is still hungry.
if Story.redactor_fate == "aside"
	The square is empty. Every door on it was knocked on by a man who never raises his voice.
else
	There are people at the windows. You kept it off them. You are not sure how.
The second page says: “Nunda. Devours.”
Wren: It was a small cat once, in the house of a king. Somebody fed it. Nobody asked how much.
Wren: It grew, and ate, and was never full, and emptied a city. The king’s youngest went out to end it.
Wren: And a scribe who was afraid wrote “Devours”, and shut the book on it, and on himself.
$> Story.rewrite("nunda")
It shrinks as you read. Not to a kitten. To the size of a thing that could, one day, be full.
=> c13_name

~ c13_name
The first page is empty. The old strips lie on it, wet, not yet written in.
Wren: He took his name out. It was the first thing he cut. The strip is here.
Wren: “Edmer Reed. Scribe, of the emptied city. He was afraid, and he kept the list.”
$> Story.rewrite("author")
The robes are a scribe’s gown, worn at the elbows. He is old. He was always old.
Edmer: Is it gone?
Wren: It is on its page. A whole one.
Edmer: Did anyone keep the list? The names? I had all the names.
Wren: They are on yours. I wrote them in.
Edmer: Then I can stop holding them. I should like to sit down. I have been standing since the city.
=> c13_reader
```

### 13.8 The last page

The steps of the Chancery. The rain has stopped. Nobody can read their own page, so somebody has to read Wren’s. Tessel reads it if Wren backed her at the Narrows. Otherwise Master Bren does, from the fair copy he made and never understood. The draft arrives in Wren’s satchel or in Master Bren’s hands. Then Wren writes the last line, which is the player’s last input in the game.

```
~ c13_reader
if Story.backed_tessel
	Tessel: Give me the book. I read this to you once in a hut, and you called me a liar. Sit down.
	if Story.draft_kept == "carried"
		You give her the draft as well. She lays it on the open book, so the struck line shows.
	else
		Master Bren comes up the steps with a folded sheet, out of breath. “You left this. One doesn’t.”
	Tessel: “Wren. A small name, so that it can be said quickly when there is danger.”
else
	Master Bren: I copied it fair for her. I know it by heart. Forgive me, I never knew who it was.
	if Story.draft_kept == "carried"
		You give him the draft. He holds it at arm’s length. He has not got his lenses.
	else
		He has the draft in his sleeve. He went back to the mill for it. He used the small key.
	Master Bren: “Wren. A small name, so that it can be said quickly when there is danger.”
You have read ten thousand lines aloud. Nobody has ever read one to you.
“Remembers one thing from childhood. A window. Rain on it. A hand guiding a hand across a page.”
“Bleeds black and will think nothing of it. Sickens in the rain. Is not in any register.”
“Reads aloud what the rest of us have agreed to forget.”
“Goes out to find the creatures, and bring them back into the book.” Struck out. In her own hand.
“And bring them home.”
It tickles. He said it would. You hold still.
“The last line is empty. In the margin: Not mine to write.”
The pen is in your hand. The ink is your own.
- Write the last line
	Wren: “And read aloud, so that the tales would go on.”
	$> Story.write_last_line()
The red thread is in two pieces. You sew the book again. Loosely. So that a page can be lifted and put back.
$> Story.resew_book()
You try to walk down the steps without it. Three steps. Your hands go cold and thin, like wet paper.
Wren: I am the Voice of it now. I cannot go far from it. And I cannot read the one page that is mine.
Wren: So I shall need someone who can.
=> c13_epilogue
```

### 13.9 Epilogue: the open book

A sequence of still images with one caption each. Only the captions for lands the player finished are shown. The last image is always the same.

```
~ c13_epilogue
Stillmere. A lake with a dragon in it, and a village that knows which end to stay away from.
if Story.tarantasio_version == "gran"
	The shrine of the bones has a new painting: a man on foot, with his sleeves rolled.
elif Story.tarantasio_version == "boatmen"
	The serpent is still on the gate of Wyrmcrest. Under it somebody has carved: “It got better.”
if Story.humbaba_path == "pact"
	Cedar Deep. No axes at the great trees. A guardian whose page begins with “Guardian”.
elif Story.humbaba_path == "force"
	Cedar Deep. Stumps, and seedlings between them. An old cutter reading a page aloud to nobody.
if Story.driven_out
	The Hollow Plains. A loaf left on a boundary stone every week, for whoever comes by with a book.
if Story.fence_built
	The Eight Vales. Eight gates standing open. Maren teaching the tale to children who will never need it.
if Story.shores_together
	The Narrows. One fire on the sandbar every twelfth night. Nobody admits to enjoying it.
elif Story.moon_quest
	The Narrows. Two fires every twelfth night, each trying to be louder. The moon does not mind.
if Story.redactor_fate == "aside"
	Scrivenhold. Ostrand and Calla at one desk, pasting cut strips back in. He checks every one twice.
elif Story.redactor_fate == "struck"
	Scrivenhold. Calla lifting four black bars off a tall man, slowly, with the good knife.
The Archive. A cold cell, a candle, a window. It is raining on the window.
Pim is at the desk with the book open. Pim cannot read. Pim is furious about it.
Wren: Not that line. That one is mine. Start with the hodag. You know how it goes.
A hand guiding a hand across a page.
Pim: “A beast of the wooded marsh…” It’s moving. The ink’s moving.
Wren: It does that. Keep going. Aloud.
=> END
```

## Bestiary pages

### The Author

| State | Text |
| --- | --- |
| As found | Just. Eternal. Without error. |
| After the three lines fall | \[empty\] |
| The lines he cut himself | A scribe, in a city by the sea, in the house of a king. In that house lived a small cat. It grew. It ate the hens, then the herds, then the people. He wrote down the name of each one it took. When the city was empty he had the only full list. He was afraid. |
| Rewritten | Edmer Reed. Scribe, of the emptied city. He was afraid, and he kept the list. |

### Nunda

| State | Text |
| --- | --- |
| As found | Devours. |
| Rewritten | It was a small cat once, in the house of a king. It grew, and ate, and was never full, and emptied a city. The king’s youngest went out to end it. A scribe who was afraid wrote “Devours”, and shut the book on it, and on himself. |

### Lamassu

| State | Text |
| --- | --- |
| As found | Guards the gate. |
| The whole tale | A winged bull with a bearded human face and a horned cap, taller than two people. From the front it stands, from the side it walks. Always one of a pair. It watches who goes in and who comes out, holds up the gate, and never attacks without cause. Kings who wanted gates that could not be forced asked their carvers for guardians in stone. |

The lamassu are not fought and not bound. Their page is short only because nobody thought there was more to say.

### Nue

| State | Text |
| --- | --- |
| Redacted, as met | Sickens the enemies of the Chancery. \[black bars\] |
| After undoing the redaction | A monkey’s head, a raccoon dog’s body, a tiger’s legs, a snake for a tail. It comes on moonless nights, in a black cloud, over great houses. Its cry is like a thrush singing sadly, and brings sickness that prayer and medicine do not cure. An archer on watch once shot into the cloud and brought it down. |

### Wren, the last page

| Line | Text |
| --- | --- |
| 1 to 4 | As in the draft, tab 14 |
| 5 | Goes out to find the creatures, and bring them home. |
| 6 | And read aloud, so that the tales would go on. |

## New state hooks in this tab

| Hook | Kind | Meaning |
| --- | --- | --- |
| `Story.gates_quest` | flag | M-12 has started |
| `Story.munaciello_way` | flag | Set by the mission system when S-CA1 succeeds: the tunnels are open, and `c12_tunnels` can be used |
| `Story.entered_city` | flag | Wren is inside the walls. For the mission system |
| `Story.redactor_doubts` | flag | Read in 12.4 and 13.1 |
| `Story.first_stitch_cut` | flag | The first page is loose. For the mission system |
| `Story.redactor_fate` | text | “aside” or “struck”. Read in 13.7 and 13.9 |
| `Story.heal_full()` | call | The Simurgh heals Wren |
| `Story.author_line_falls(n)` | call | Ends a phase of the last fight |
| `Story.release(creature)` | call | A creature leaves its page |
| `Story.write_last_line()`, `Story.resew_book()` | call | The two last gestures of the game |
