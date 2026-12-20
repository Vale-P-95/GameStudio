# Act II script: The Eight Vales

English script for chapter 7, “Eight gates, eight vats”. Same format as tabs 8, 11 and 12. The scenes that belong to no single land are in tab 11.

Here the whole tale is a battle plan. The page says “invincible”. The people know exactly how it was beaten, and nobody has dared to try it again, because it needs all eight vales to work together and they have hated each other for generations.

Two new names are proposed: the last daughter is **Maren**, and her parents are **Old Tam** and **Old Edda**.

## Chapter 7. Eight gates, eight vats

### 7.1 Two old people weeping

A farmhouse in the lowest vale. Seven empty beds made up as if for guests. The eighth daughter sits between her parents and is the calmest person in the room.

```
~ c7_elders
Old Tam: Seven. One a year. We made the beds again each time. I don’t know why.
Old Edda: This year the lot fell on our vale again. On this house again. On Maren.
Maren: It always falls on the lowest vale. The other seven draw the lots. Funny, that.
Wren: “Yamata no Orochi. Eight heads. Eight tails. Invincible.”
Old Tam: There. Invincible. Even the book says to give her up.
- The book has been wrong before
	Maren: Has it? Out loud? In front of people?
	Wren: In a timber yard. And on a lake. It is becoming a habit.
- What does the tale say, the one you tell?
	Old Edda: We don’t tell it. It gives the young ones ideas.
Maren: I tell it. I’ve had seven years to learn it. Come to the bridge tonight.
set Story.elders_quest = true
=> END
```

### 7.2 The poisoned path

The pass out of the vales. The elders of the eight vales keep a redacted tatzelwurm there: a short cat-headed serpent with black bars along its back. Its tale says it hides and strikes only when disturbed. Redacted, it poisons the paths of anyone who tries to leave. Fight. Living ink.

```
~ c7_tatzelwurm_warning
Goatherd: Not that way. Three families tried the pass last year, before the lot. They’re still up there.
Goatherd: You hear a hiss, then a whistle. Then your chest shuts.
Wren: Who keeps it on the pass?
Goatherd: The elders say it keeps itself. The elders say a lot at lot-drawing time.
=> END

~ c7_tatzelwurm_after
A small thing, after all. A cat’s head on a lizard. It was sent to be bigger than it is.
do Story.unredact("tatzelwurm")
do Story.gain_ink(3)
Under the bars: “Lives hidden. Seldom seen. Strikes when disturbed.” Nothing about passes.
Wren: What is told takes shape. What is written stays.
Wren: Tatzelwurm. Stay.
do Story.catalogue("tatzelwurm")
Wren: The pass is open. Nobody has to stay for the lot. They will have to choose to.
=> END
```

### 7.3 The test on the mountain

A pine ridge. A tengu in a mountain hermit’s clothes, red-faced, long-nosed, with a feather fan. It tests the proud with tricks. Three pranks: it steals the Bestiary and hangs it in a tree, it answers every question with the question, it trips Wren on a flat path. Losing your temper fails the test and it can be retried. Passing teaches the blade.

```
~ c7_tengu
Tengu: A book that walks! Carrying a book! Which one of you reads the other?
Wren: Return the Bestiary, please. It is in the pine. I can see it.
Tengu: “Return the Bestiary, please.” So polite. Are you never angry, little page-turner?
- I am asking you a third time
	Tengu: Three times, and the voice has not gone up. Hm. Hm! Not proud, then. Only stubborn.
	set Story.tengu_passed = true
- Give it back or I will take it
	The fan moves. You are sitting in a stream you were not standing near.
	Tengu: Proud. Come back when you have dried.
	set Story.tengu_passed = false
	=> END
Tengu: I taught a prince once, an exile, with nothing. He left a legend. You have even less than he did.
Tengu: Good. Empty hands learn the sword fastest. You will want one. I hear something is drinking soon.
if Story.lands_done >= 1:
	Tengu: And you smell of my cousins, the kept ones. We are kin of a kind, little brother. Do not tell them I said so.
	set Story.clue_brother = true
do Story.teach("blade")
=> END
```

### 7.4 The tale at the bridge

Night, the bridge where the eight vales meet. Maren tells the tale. Each part she tells becomes a margin note, and the margin notes are the plan.

```
~ c7_bridge
Maren: Every year it wants a girl. Everyone knows that part. That’s the part they kept.
Maren: It’s greedy. It loves strong drink. And when it drinks too much, it sleeps like the dead.
do Story.add_note("orochi", "loves_strong_drink")
Maren: A stranger came once. Thrown out of the sky, they say, for bad behaviour. He met two old people crying.
Maren: Seven daughters gone. One left. He said: build a fence with eight gates. Behind each gate, a vat.
do Story.add_note("orochi", "eight_gates_eight_vats")
Maren: Eight heads, eight vats. It drank. It slept. He cut it apart, and in one tail there was a sword.
do Story.add_note("orochi", "sword_in_the_tail")
Wren: Then the tale is not a tale. It is a set of instructions.
Maren: I’ve been saying so for seven years.
- Why has nobody done it?
	Maren: Eight vats is one from each vale. The other seven would have to help the one they picked.
	Maren: Cheaper to send a girl.
- Where was the daughter, in the tale, while he fought?
	Maren: Hidden. He turned her into a comb and wore her in his hair. I’m not doing that part.
	Maren: I’ll hold a gate.
=> END
```

### 7.5 Eight vales, one fence

The bridge, next morning. Wren cannot command the vales. Wren reads. For each vale the player has helped on the way (the open pass counts for all of them), a vat is promised. With all eight vats, every head sleeps. With fewer, the heads without a vat stay awake.

```
~ c7_reading_at_bridge
Elder of the Vales: You have no standing here. The lot is drawn. The page says invincible.
Wren: I will read you the page. All of it. That is my craft.
Wren: “Eight heads. Eight tails. Invincible.” In the margin: “Loves strong drink. Sleeps when it has drunk.”
Wren: “Eight gates. Eight vats. It was cut apart asleep. There was a sword in the tail.”
Elder of the Vales: Old wives’ nonsense.
Maren: Your own mother told it to you. I was there. I was six.
Goatherd: The pass is open. I could leave tonight. I’d rather bring a vat.
if Story.vats_promised >= 8:
	One by one, eight carts come down to the bridge. Nobody from different vales stands together. But they come.
else:
	Some carts come down to the bridge. Not eight. You count them twice.
set Story.fence_built = true
=> END
```

### 7.6 The serpent drinks

The fence at dusk. Yamata no Orochi comes down: eight heads moving each by itself, moss and cypress growing on its back, long as eight vales. Each head with a vat drinks and sleeps, and that is one phase fewer. Without the fence the fight is against all eight, awake, and is close to impossible by design.

```
~ c7_orochi_drinks
The hills move. Then you see they are not hills. Trees grow on its back. Its eyes are winter cherries.
Each head finds a gate. Each head finds a vat. It is in no hurry. It has done this every year.
if Story.vats_promised >= 8:
	One by one the heads go down, and stay down. The eighth snores.
	Maren: Now. Before I think about it.
else:
	Some heads go down. The others lift, and look for the girl they were promised.
	Maren: I’m here! Over here, you greedy old thing! Wren, the waking ones first!
=> END

~ c7_orochi_binding
It lies undone across eight gates, as in the tale. Even undone, it is very large.
In the fourth tail your blade strikes something that rings. A sword, older than the vales.
do Story.give_item("tail_blade")
Wren: What is told takes shape. What is written stays.
Wren: Yamata no Orochi. Stay.
do Story.catalogue("orochi")
do Story.grant_passage("orochi")
Old Edda: Eight beds. I’ll have to unmake seven. I don’t know how.
Maren: I held a gate. Write that. Not “a daughter was saved”. Write that I held a gate.
- Write it
	do Story.add_note("orochi", "maren_held_a_gate")
	Wren: “The eighth daughter held a gate.” It is in the margin, in my hand.
- The page is about the serpent
	Maren: Every page is about the serpent. That’s what’s wrong with them.
=> END
```

### 7.7 The nest, far off

The highest ridge, dawn. Nothing to fight. Far above, on a peak nobody has climbed, something the colour of copper turns once in the light. Reading at rest closes the chapter.

```
~ c7_summit
From here you can see all eight vales, and the smoke of eight separate fires, and one bridge.
Higher still, on the last peak, something large moves. Copper, when the sun catches it.
Wren: That is not on any page I carry.
if Story.tengu_passed:
	Below, on the pine ridge, a red face watches you go. It bows, very slightly. It would deny it.
It does not come closer. The three feathers in your coat are warm.
You read the pages aloud, in order. There are more of them now. The margins are filling.
do Story.save_at_rest()
=> END
```

## Bestiary pages

### Yamata no Orochi

| State | Text |
| --- | --- |
| As found | Eight heads. Eight tails. Invincible. |
| Note: strong drink | Greedy, and fond of strong drink. When it has drunk too much it falls into a deep sleep. |
| Note: eight gates, eight vats | A fence with eight gates, a vat behind each. It was cut apart while it slept. |
| Note: sword in the tail | In one tail there was a sword. |
| Note: Maren | The eighth daughter held a gate. |
| The whole tale | Its eyes are red as winter cherries. Its eight heads and eight tails each move alone, moss and cypress and cedar grow on its body, and it is long enough to cover eight valleys and eight hills. Each year it demands a young woman. A stranger cast out of the sky met two old people weeping: the serpent had taken seven of their eight daughters. He promised to kill it for the hand of the last, whom he hid as a comb in his hair. He had eight vats of strong wine set behind eight gates. The serpent drank, slept, and he cut it apart. In its tail he found a sword. |

Yamata no Orochi stays bound for the rest of the game. The sword from the tail is Wren’s weapon from here on.

### Tengu

| State | Text |
| --- | --- |
| As found | Deceives. |
| Note, if the test is passed | Tests the proud with tricks. Teaches the sword to those who are worthy. |
| The whole tale | The oldest are like kites that take human form. The great ones have red faces and very long noses, dress as mountain hermits and carry a feather fan that raises the wind. They guard forests and mountains from those who offend them. Their king lived on a holy mountain and there taught the sword to a young prince in exile, who became a legend. |

The tengu is not catalogued in this chapter. It decides for itself when to go back on the page.

### Tatzelwurm

| State | Text |
| --- | --- |
| Redacted, as met | Poisons the paths of those who leave. \[black bars\] |
| After undoing the redaction | Short, serpent-bodied, with two or four small legs and a head like a cat’s. Hisses or whistles. Lives hidden and is seldom seen. Strikes when disturbed. Its breath or venom can kill. |

## New state hooks in this tab

| Hook | Kind | Meaning |
| --- | --- | --- |
| `Story.elders_quest` | flag | Tam and Edda have asked for help |
| `Story.tengu_passed` | flag | The tengu’s test was passed |
| `Story.vats_promised` | number | How many vales bring a vat, from 0 to 8. How the player earns each one is for the mechanics and quest design |
| `Story.fence_built` | flag | The reading at the bridge has played |
| `Story.give_item(id)` | call | Hands over an item, here the blade from the tail |
