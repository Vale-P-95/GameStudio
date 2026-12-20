# Act III script: The Narrows and The Floe

English script for chapter 10, “The swallowed moon”, and for the optional chapter 11, “Tracks on the ice”. Same format and notation as tab 14. The table of choices for all of Act III is in tab 14.

Chapter 10 has no fight with its great creature. The tale says how the serpent was answered, and it takes two shores that hate each other to do it. The win is a feast.

Three new names, approved by Valerio: **Ansa**, headwoman of the lee shore, **Dorric**, headman of the windward shore, and **Corwen**, Tessel’s rival among the Unbound.

## Beat sheet

| Chapter | Setup | Tension | Twist | Resolution | Quiet beat |
| --- | --- | --- | --- | --- | --- |
| 10 | The moon goes out every other night | Two shores, a strait, the Unbound divided | The great serpent is not fought at all | Noise, the moon, a feast | The tide-keeper retying her calendar |
| 11 | Wolf tracks that end at the water | A storm, and the Redactor’s clerk in the same shelter | The cut lines were never thrown away | A page with both its halves | The shelter, the fire, nothing to do but talk |

The usual move for a moon-eating serpent is a boss fight on the water. Here the player sees the answer in the state of the world: how many pots, how many hands, one fire or two.

## Chapter 10. The swallowed moon

### 10.1 A night without a moon

The harbour of the lee shore, at dusk. Islands, reefs, a strait with the windward shore a mile off. The tides run at the wrong hours and boats sit in mud. The tide-keeper reads the nights on a knotted cord and has run out of cord. Starts M-10.

```
~ c10_arrival
Tide-keeper: Moon, no moon, moon, no moon. Since the summer. My cord says there should be twelve more nights of light.
Tide-keeper: We count by it. Planting, nets, weddings. Now a wedding lands on a black night and nobody comes.
Wren: “Bakunawa. Devours the moon.”
Tide-keeper: That’s all your book has? That’s a child’s scare. That’s not even the start.
- What is the start?
	Tide-keeper: Seven moons. Ask me when you’ve seen it. You won’t listen properly before.
- Who do I speak to here?
	Tide-keeper: Ansa, on this shore. Dorric, on the far one. Not in the same room. Never in the same room.
Tide-keeper: They’ll both tell you the other shore brought it. Windward boats are going down, too.
Tide-keeper: Something in the reef throws fish at them. Hard. Dorric says it’s ours. Ansa says good.
$> Story.moon_quest = true
=> END
```

### 10.2 The hut on stilts

Faction mission F-03. A fishing hut over the water, a refuge of the Unbound. Corwen wants the serpent as a weapon. Tessel has not decided, and she asks the one person who has seen both the book and the cut thread. This choice decides who reads Wren’s page at the end.

```
~ c10_unbound
Corwen: It comes up in this strait. A day’s sail from here it would come up under the Chancery quay.
Corwen: We know where its page is stitched. Tessel has cut a thread before. One cut, and it’s nobody’s.
Corwen: A free thing that eats the light over Scrivenhold. Let them write a short page about that.
Tessel: I cut a thread once. I know what it sounded like.
if Story.tessel_read_page
	Wren: You read me my page, and I called you a liar. You were right. I found her draft.
	Tessel: I know. You walk differently. Like someone who has stopped holding a door shut.
else
	Wren: I found out what I am. At a mill. I am told you could have told me.
	Tessel: I could have read it to you. You’d not have thanked me.
Tessel: You’ve seen what a cut page does and what a whole page does. I’ve only ever seen the first.
Tessel: So. Is it ours to aim?
- It is nobody’s weapon. It has a tale. Let me find it
	$> Story.backed_tessel = true
	Tessel: That’s what I hoped you’d say and what I couldn’t say first. They’d have heard it as fear.
	Corwen: Then some of us will find another hut.
	Tessel: Some of you will. Leave the boats. We’ll need the boats.
- Corwen is right. The Chancery only hears what frightens it
	$> Story.backed_tessel = false
	Corwen: The book-carrier has more sense than our own thread-cutter.
	Tessel: Then I’m not your thread-cutter. Find the stitch yourselves. I won’t hold the knife.
	She takes her hood from the peg. She does not slam the door. It would be easier if she did.
=> END
```

### 10.3 Six at a time

Side mission S-ST3, on the way to the windward shore. The captain carries a cargo of copper pots, traded for the night of the eclipse. The strait has a cliff on one side and a whirlpool on the other. No weapon wounds Scylla and there is no fight: the player steers, and chooses what to lose.

```
~ c10_strait
Captain: Left, the cliff. She’s in the cave up top. Six necks. She takes six, always six, and then she’s done.
Captain: Right, the whirl. Three times a day it drinks the sea down. Takes nobody. Or takes the boat.
From the cave, a sound like a puppy left out in the rain.
Wren: “Scylla. Takes sailors.” Nothing about how to stop her.
Captain: Because there’s no stopping. My father put a harpoon in her. It’s still up there. She wears it.
Captain: Your book. Your choice. I’ll hold whichever line you say and hate you for either.
- Under the cliff
	$> Story.strait_choice = "cliff"
	Six necks come down like ropes let go. Six oars swing loose. Then the cave is behind you.
	The copper is dry. The benches have gaps. Nobody moves up to fill them.
	Captain: Don’t tell me the cargo’s safe. I can see the cargo.
- By the whirlpool
	$> Story.strait_choice = "whirlpool"
	The sea tilts. The hold goes first. Pots ring against each other all the way down.
	The boat comes out the far side with half her planks and every hand on her.
	Captain: Forty pots! Gone! And look at us. All of us. Ha! All of us!
$> Story.add_note("scylla", "choose_what_to_lose")
Wren: Margin note. “No weapon wounds her. A hero passed here once and chose to lose six, to save the ship.”
=> END
```

### 10.4 The thing in the reef

The reef off the windward shore. A redacted adaro: man-shaped, gills behind the ears, fins for feet, a spike on its head like a swordfish’s bill, black bars across its chest. Its tale says it strikes those who offend it. Redacted, it sinks every windward boat. Fight on the reef flats, with flying fish thrown like arrows. Living ink.

```
~ c10_adaro_after
It lies in a tide pool. The bars across its chest are the neatest thing on the reef.
$> Story.unredact("adaro")
$> Story.gain_ink(3)
Under the bars: “Comes down the rainbow or the waterspout. Strikes those who offend the sea.”
Wren: Nothing about a shore. Somebody chose which boats.
Wren: What is told takes shape. What is written stays.
Wren: Adaro. Stay.
$> Story.catalogue("adaro")
A Chancery seal in the tide pool, on a cord. On the back, scratched with a knife: a lee shore net-mark.
Wren: Ansa bought it. To sink Dorric’s boats. And the moon went out on both of them anyway.
$> Story.adaro_proof = true
=> END
```

### 10.5 Two shores

The sandbar between the shores at low tide, the only ground neither side owns. Ansa and Dorric, thirty paces apart, each with their people behind. The tide-keeper tells the whole tale. One shore’s noise alone drives the serpent toward the other: it has to be both, at once. If the player finished S-ST2, the menehune have built drums on both shores overnight and the headmen can be left to play apart.

```
~ c10_headmen
Tide-keeper: In the beginning there were seven moons, so that no night was dark.
Tide-keeper: The serpent in the deep loved them. It loves what shines. It swallowed six, one by one.
Tide-keeper: The last was saved. And every time the serpent rises for it, the people make such a noise…
Dorric: That it spits the moon out. We know. We beat our pots. It swims to their side and swallows there.
Ansa: And we beat ours and it goes to yours. So we stopped. Why should I deafen myself for windward?
if Story.strait_choice == "cliff"
	Captain: I lost six getting your copper here. You’ll beat it, both of you, or I’ll beat you with it.
elif Story.strait_choice == "whirlpool"
	Captain: Your copper’s at the bottom of the whirl. We’re all alive. Beat the boats. Hulls ring.
- Show the seal from the reef [if Story.adaro_proof /]
	Wren: This was on the thing that sank the windward boats. The mark on the back is a lee mark.
	Ansa: …It was meant to be for one season.
	Dorric: You bought a monster. From the people who cut the moon’s tale down to two words.
	Ansa: Yes. And I’ll beat a drum beside you for one night to be rid of the shame. One night.
	$> Story.shores_together = true
- You count by the same moon
	Wren: One cord. One calendar. Her knots are your weddings too, Dorric. You sent a nephew to one.
	Dorric: …He married lee. We don’t speak of it.
	Ansa: We speak of it constantly. One night. On the sandbar. Nobody’s ground.
	$> Story.shores_together = true
- Leave them. The small folk built drums on both shores [if Story.menehune_drums /]
	Wren: There are drums on your beach that were not there yesterday. On yours too. Play them when it rises.
	Dorric: From our own side.
	Ansa: From ours.
	$> Story.shores_together = false
=> END
```

### 10.6 The noise

The night of the eclipse. No fight. The serpent rises in the strait: long enough to lie around the world, one horn on its nose, its tail in a ring, a mouth that fits the moon. The player runs between the players and keeps the rhythm going where it flags. What the player did earlier is all on screen: how many pots, how many hands, how many boats, one fire or two.

```
~ c10_eclipse
The moon is up, and full, and the sea under it begins to climb.
A horn. Then a head the size of the harbour. It does not look at the boats. It looks up.
Tide-keeper: It isn’t hungry. It never was. It can’t bear to see a thing that bright and not have it.
The moon goes out like a lamp under a bowl.
if Story.shores_together
	One fire on the sandbar. Ansa’s people and Dorric’s, shoulder to shoulder, not looking at each other.
else
	Two fires, a mile apart. Two rhythms that do not agree. The small folk built well, at least.
if Story.strait_choice == "cliff"
	Forty copper pots. Six of them with nobody behind. You take one. The captain takes two.
elif Story.strait_choice == "whirlpool"
	No copper. The windward crews have dragged their boats up and beat the hulls with oars.
if Story.backed_tessel
	Out on the black water, the Unbound boats. Oars on gunwales. Tessel is keeping time with a gaff.
else
	The water between the shores is empty. Corwen’s people are out there somewhere, looking for a stitch.
Wren: Now. All of it. Now!
Pots. Drums. Hulls. Shells. A child with two stones. It is the worst music in the world.
The great head turns. It shakes itself like a dog with a wasp. Its throat works.
The moon comes out of its mouth wet and whole, with the dark marks on it that it has always had.
$> Story.moon_returned()
=> c10_page

~ c10_page
The serpent hangs in the strait, mouth closed, looking at the noise. Waiting to be told what it is.
The page says: “Bakunawa. Devours the moon.”
Wren: In the beginning there were seven moons. It loved them, and swallowed six.
Wren: The last was saved, and bears the marks. When it rises for the last moon, the people make noise.
if Story.shores_together
	Ansa: And it gives the moon back.
	Dorric: And it goes down again, and by its going we count the nights.
else
	A voice from the lee fire: “And it gives the moon back!”
	A voice from the windward fire, a moment late: “We were going to say that!”
Wren: And it gives the moon back, and goes down, and by its coming and going the people count the nights.
$> Story.rewrite("bakunawa")
$> Story.grant_passage("bakunawa")
It sinks without a ripple. A thing that size, and not a ripple.
Tide-keeper: Twelve nights to the next. Then it comes again. And we’ll be loud again. That’s a calendar.
$> Story.warden_returned("narrows")
=> END
```

### 10.7 The feast

The quiet beat. The sandbar or the two beaches, late. The tide-keeper ties a new knot. Nothing to do here but eat, listen, and take the next mission.

```
~ c10_feast
Tide-keeper: There. First knot of a new cord. I’ll want your name for it. It’s a small name. Good.
if Story.shores_together
	Dorric’s nephew and his lee wife are dancing. Both shores are pretending not to watch.
else
	Across the water, the other shore’s fire. Somebody over there is singing the same song, slower.
if Story.backed_tessel
	Tessel: I’ve freed a great many things. I never once stayed to see where they went.
	Tessel: That one had a place to go back to. Because you wrote it one. I can’t do that with a knife.
	Tessel: Scrivenhold next. There’s a first page in that book. I’ll get you to the gates.
	$> Story.gates_giver = "tessel"
else
	A boy brings a letter. Archive paper, an old man’s hand, three corrections in the first line.
	Wren: “Forgive the hand. They are saying in Scrivenhold that the first page is restless. Come. Bren.”
	$> Story.gates_giver = "bren"
$> Story.save_at_rest()
=> END
```

## Chapter 11. Tracks on the ice (optional)

### 11.1 The hunters

The Floe: sea ice, pressure ridges, a hunters’ camp of skin tents. Open after chapter 9, never required. Starts M-11.

```
~ c11_hunters
Hunter: Wolf tracks. Big. They go to the edge of the ice and they stop.
Old hunter: They don’t stop. They go on. They only stop being feet.
Hunter: Two men taken this winter. One from the shore. One out of his boat. Same night.
Wren: “Akhlut. Wolf. Savage.”
Old hunter: Half. That’s half of it. Whoever wrote that never looked at the water side.
- What is the other half?
	Old hunter: Follow the tracks and write what you see. I’ll not have you take it from me second-hand.
- Where does it come ashore?
	Old hunter: Where it went in, or near. It likes its own door.
$> Story.ice_quest = true
=> END
```

### 11.2 Where the feet stop

The ice edge. Tracking, as the Wild Man taught. Two ways to reach the creature: follow it on land and by boat with the right margin notes, or wait at the place where it comes out.

```
~ c11_edge
Paw prints the size of a plate. Claws. They walk straight to the edge of the ice. No turning. No slipping.
Black water. Then, far out, a tall fin, and a breath like a kettle.
Wren: Look low. Look for water. Look for what has been eaten. He was right about everything.
Wren: Margin note. “The tracks enter the sea. What leaves the sea is not a wolf.”
$> Story.add_note("akhlut", "tracks_into_sea")
The sky to the north has gone the colour of slate. The wind is picking up snow.
=> END
```

### 11.3 The shelter

A storm closes the ice. Wren digs into a snowbank and finds it already occupied: Calla, the Redactor’s clerk, sent to watch Wren and badly dressed for it. The storm lasts the night. This is the chapter’s quiet beat and its choice.

```
~ c11_storm
Calla: The Redactor requests… The Redactor requested that I observe. I have observed. I can’t feel my feet.
Wren: You have followed me since the lake. You are bad at it.
Calla: I’m a copyist. I was not trained for… for outdoors.
if Story.calla_trust
	Calla: You gave me the list at Stillmere when you could have made me wait. I remembered that.
Calla: He knows what you are. He has known since he held your book at the landing. He stopped at a page.
Calla: I’m not supposed to know. I file his notes. I read what I file. It’s a fault.
- Share the fire. Tell her what the draft says
	if Story.draft_kept == "carried"
		You unfold the draft. She reads it the way copyists read, lips moving, checking the hand.
		Calla: This is Auvenn’s. And this line is struck. “Back into the book.” She struck it herself.
	else
		You tell her the draft, line by line. You have it by heart. Of course you have.
		Calla: She struck a line? Herself? Nobody told her to?
	Calla: I only remove what I’m told to remove. That is my job. She removed that because it was wrong.
	Calla: I didn’t know one could.
	She opens her writing case. Under the pens, a bundle of paper strips tied with red thread.
	Calla: Every line he had me cut. I was to burn them. I kept these. I don’t know why. Take them.
	Calla: The top one is your wolf. The old one at the bottom is in his own hand. His first. Look at the blot.
	$> Story.calla_lines = true
	$> Story.give_item("cut_lines")
- Keep to your side of the shelter
	Wren: Observe, then. Write that I slept.
	Calla: “Subject slept.” Yes. That’s… that’s all I’m asked for.
	She holds her writing case on her knees all night, with both hands, and does not open it.
	$> Story.calla_lines = false
=> END
```

### 11.4 Both halves

Morning, the ice edge. The akhlut: a great dark orca under the ice, and when it hauls out, a wolf, the whole change at once and never a mixed body. Fight on the floes, where it attacks from the water and from the ice by turns. Then the page.

```
~ c11_akhlut_after
The wolf lies on the ice with its flank heaving. Its tail is in the water. The tail is not a wolf’s.
The page says: “Akhlut. Wolf. Savage.”
if Story.calla_lines
	The top strip from Calla’s bundle. The edge fits the page like a key.
	Wren: “In the sea an orca, great and dark. On the land a wolf. It passes from one to the other at will.”
	Calla: I cut that. The note said “confusing to the public”. I used the good knife.
else
	Old hunter: Go on. You saw it. Say it.
	Wren: In the sea an orca, great and dark. On the land a wolf. It passes from one to the other at will.
Wren: It hunts in the water and on the shore. Its tracks, ending at the ice edge, are the surest sign of it.
$> Story.rewrite("akhlut")
$> Story.grant_passage("akhlut")
It stands. It looks at the camp, and then at the sea, and chooses the sea. The fin goes north.
Old hunter: It’ll take a seal now and then. It’ll take a careless man. That’s the ice. But two in a night, no.
$> Story.warden_returned("floe")
if Story.calla_lines
	Calla: I have to go back. He will ask what I observed.
	Calla: I shall say the subject slept. It is true. You did, a little.
else
	A small figure is already walking south across the ice, alone, with a writing case.
=> END
```

## Bestiary pages

### Bakunawa

| State | Text |
| --- | --- |
| As found | Devours the moon. |
| Rewritten | A serpent of the deep, long enough to lie around the world, with one horn and its tail in a ring. In the beginning there were seven moons. It loved them, and swallowed six. The last was saved, and bears the marks. When it rises for the last moon, the people make noise, and it gives the moon back, and goes down, and by its coming and going the people count the nights. |

Passage of the Bakunawa: the name and the effect are for the mechanics document.

### Adaro

| State | Text |
| --- | --- |
| Redacted, as met | Sinks the boats of the windward shore. \[black bars\] |
| After undoing the redaction | A spirit of the warm sea, man-shaped, with gills behind the ears, fins for feet and a spike on its head like a swordfish’s bill. It throws flying fish like arrows. It comes down the rainbow or the waterspout, and strikes those who offend the sea. |

### Scylla

| State | Text |
| --- | --- |
| As found | Takes sailors. |
| Margin note, after the strait | Six long necks, in a cave on the cliff, and a voice like a whelp’s. No weapon wounds her. Across from her the sea is drunk down three times a day. A hero passed here once and chose to lose six, to save the ship. |

Scylla is not fought and not bound in this chapter. Her page can be rewritten later with the full tale, as optional content.

### Akhlut

| State | Text |
| --- | --- |
| As found | Wolf. Savage. |
| Margin note | The tracks enter the sea. What leaves the sea is not a wolf. |
| Rewritten | In the sea an orca, great and dark. On the land a wolf. It passes from one to the other at will. It hunts in the water and on the shore. Its tracks, ending at the ice edge, are the surest sign of it. |

## New state hooks in this tab

| Hook | Kind | Meaning |
| --- | --- | --- |
| `Story.moon_quest`, `Story.ice_quest` | flag | M-10 and M-11 have started. They belong to the mission system |
| `Story.backed_tessel` | flag | F-03. Read in 10.6, 10.7 and 13.7 |
| `Story.strait_choice` | text | “cliff” or “whirlpool”. Not set if the player never sails the strait. Read in 10.5, 10.6 and 12.2 |
| `Story.adaro_proof` | flag | The seal from the reef is in the satchel. Read in 10.5 |
| `Story.menehune_drums` | flag | Set by the mission system when S-ST2 succeeds |
| `Story.shores_together` | flag | Both shores make noise as one. Read in 10.6, 10.7, 13.4 and 13.8 |
| `Story.gates_giver` | text | “tessel” or “bren”: who gives M-12. Read in 12.1 |
| `Story.calla_trust` | flag | Set by the mission system from F-01 |
| `Story.calla_lines` | flag | Calla has handed over the cut lines. Read in 11.4, 12.4 and 13.1 |
| `Story.moon_returned()` | call | The eclipse ends: light, tide, music |
