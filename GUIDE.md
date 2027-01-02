# Blocky shorts studio (FunRun)
Vertical 1080x1920, 30 fps, 16-26 s, English speech + captions, original blocky characters. Never use Roblox characters, logos or the word Roblox in titles: these are not made in Roblox.

## Audience and tone
General audience, aimed at 13+: suspense, dry humour, real stakes. Uploaded with made_for_kids=false, so write it for teens: no nursery tone, no toy-ad feel. Scary is fine; no gore, no suicide or self-harm, no sexual content, no real people, no brands, no known characters.

## What makes one work
- Frame 1 already shows the problem, and a line is spoken before 0.3 s.
- A new turn every 2-3 s. 6-8 scenes. Vary shots: close, wide, over the shoulder.
- Last 3 s: a NEW question, not an answer. Next episode opens on that exact moment and pays it off within 5 s.
- Each episode must make sense alone. No two episodes with the same structure: YouTube limits repetitive mass-produced uploads.

## Dialogue (user asked for better talk and a more gripping story, Jan 1 2027; mainly Bonk & Pip, good for all)
- Characters talk TO each other: question, answer, comeback. Never just say what the picture already shows.
- Bonk: loud, sure of himself, always wrong. Pip: small, dry, the smart one. Baby: few words, sweet and creepy. It wants Pip's place on Bonk's head.
- One joke in the first 4 s ("Do something!" "I am! I'm screaming!").
- One promise, want or fear between them, broken before the end ("I never lose anything!" -> "You lost me!").
- Last line changes what we thought we knew ("Good. Now it's my turn.") and opens the next episode.
- 14-16 short lines in 24-26 s, one caption color per speaker: Bonk yellow, Pip teal, baby purple. Run the speech check on each line; reword what it mishears.
Best example: eps/bonk-pip-004.*

## Making an episode
`./setup.sh` once. Files: `eps/<id>.js` (picture) and `eps/<id>.json` (voices, lines, sound). Best example: `eps/floor13-001.*`.
1. `python3 make.py <id> frames` -> LOOK at `out/<id>.sheet.jpg`. Fix faces hidden, limbs through props, dark faces, caption over the key thing. Printed line timings must not overlap.
2. `python3 make.py <id> render` (about 3 min) -> look at the final sheet, read HEARD: key lines must be recognisable. Slow a line down (speed 0.7-0.9) if not.
A series' set lives in its first episode file; move shared code to `sets/<series>.js` and import it.
lib.js: `caveman()` (key B), `dino(big,col,dark)` (P / M), `guy({...})`, `mkEgg`, `canyon()`, `campfire()`, `box`, `grp`, `sign`, `arms`, `onHead`, `runPose`, `dust`, `run`. Faces: happy hungry hm shock soft panic. Set `o.key` to the letter used in the JSON; mouths follow the voice. Everything must be a pure function of time.
Characters face +z, camera default at z=10, visible width there is about 5.5. Characters are about 5.3 tall. Keep the top 300 px and bottom 400 px free of key things.
Sound names: boom pop crack crackle roar drone riser steps drums ding buzz rumble slide zap heart sting whoosh thud (arguments in audio.py). Voices: [kokoro voice, pitch]. Bonk am_fenrir .94, Pip af_bella 1.42, dino mother af_sarah .72, egg thing am_onyx .68, Milo am_puck 1.0, his double am_puck .86, elevator af_sarah .92, Cabin 6: Theo am_michael, Maya af_heart 1.05, Jonah am_eric, Ivy af_nova, Sam am_puck .95, sixth guest am_onyx .9. **American English only (user's rule): use only am_* and af_* voices, never bf_* or bm_*, and write American spelling and phrasing.**
Bonk & Pip 1-2 were made before lib.js: scene code for the cliff, licking and egg scenes is in reference/.

Sets: `sets/bonkpip.js` (`valley()` = canyon, fire, shadow wall `w.wall`, Bonk, Pip; `silhouette(o)` = living shadow, move/scale the wrapper) and `sets/cabin6.js` (`cabin()`: five friends `w.p`, `w.sit`, `w.chair`, `w.plate`, `w.door`, `w.light(k,t)`, `w.front` = face light for close-ups).
Traps: anything a scene hides must be shown again in reset(). Single short words are often misheard ("Rude." -> "How rude."): test the punchline first. Keep loud effects off the key word. A face leaning over a table goes black without `w.front`.
`sets/floor13.js` (`world()`: lift, `w.open(k)`, `w.light`, `w.red`, hallway; `milo(key)`, `pizza(parent)`, `flick`). Sound `TICK a b rate`. Openable pizza box and label close-up: eps/floor13-002.js.
Cabin 6 ep 2 ended with the empty seat answering "I did." in Sam's voice (it can copy voices). Floor 13 ep 2 ended with a countdown on Milo's own name tag, 0:11: "It's me?!" (box ordered in 1986 in his name).
State of the story: Bonk & Pip 3 ended with the shadow opening its jaws, "Hungry for what?". Cabin 6 ep 1 ended with an unseen voice from the empty sixth seat: "Pass the salt, please."
Bonk & Pip ep 4: Bonk promised Pip "I never lose anything!". It ended with Pip as a shadow in the wall, "Bonk! You lost me!", and the black baby with its arms up: "Good. Now it's my turn." Ep 5 opens there: the missing baby is Pip, the black one wants his place, and Bonk must win him back. Floor 13 ep 3 ended with the guest of 1313, a pale old ghost in a grey 1986 suit, white mustache and napkin, who ate Milo's slice: "More, please." Figure code for him is in eps/floor13-003.js; torch, night light (`mood`) and eyes in the dark in eps/bonk-pip-004.js.
Pip's high voice is often misheard: use full sentences at speed 0.8 and no loud sound under it. Never make a figure pitch black with a face: use clear ghost colors instead.

Bonk & Pip ep 5: Bonk peeled Pip off the wall, flat as paper; both babies now share Bonk's head. It ended with no shadow for Bonk on the wall, and the black baby: "Sorry. I ate it." Ep 6 opens there: Bonk has no shadow, and his lost shadow's footprints lead to the cave. Flat figure you can turn edge-on (`held`) and wall shadows with eyes (`flat`): eps/bonk-pip-005.js.
Gus & Dot ep 2: the duck became 100 small ducks who obey Gus word for word ("Nobody move!" -> they stop swimming). He told them to do what he would do; it ended with all 100 jumping on the Button. Ep 3 opens on what 100 presses did: the exit door that says PULL. 100 instanced ducks (`put`, `all`, `raft`, `tower`) and a talking small duck (`spoke`, key K): eps/gusdot-002.js.
Test words the story hangs on with a speech check of out/<id>.wav before the long render ("shadow", "head" and "too high" were misheard at first; a full sentence around them fixed it).

## Series (30 episodes in all, shared)
User's wish, Jan 1 2027: 3 figure videos a day, funny, and some scary. Aim each day for 2 funny (Gus & Dot, Bonk & Pip) and 1 scary (Floor 13 or Cabin 6, in turn); scary ones also need one good joke. With four series, each gets fewer than 10 episodes: bring every story to an end within the 30.
**Gus & Dot** - extra square figures (`cube()` in lib.js, world in `sets/gusdot.js`: island, talking button `w.btn`, lava `w.lava(y,t)`, giant duck `w.duck` with button). Gus presses everything and is proud of it. Dot is the sensible one and always right. The Button (key U) is bored and offended. The duck (key Q) is sinister. Ideas built on well-known play like floor is lava, obstacle runs and escape rooms, but own figures, never Roblox names or looks. Each episode: one rule, Gus breaks it, it gets worse three times, and the last shot can run straight into the first. Ep 1 ended with the duck saying "Press me, Gus." and Gus reaching for the button on its head. 2: the press splits the duck into 100 small ducks who all obey Gus, badly. 3: an exit door that says PULL; Gus pushes. 4: the Button takes a day off and Dot has to press. Voices: Gus am_liam 1.06, Dot af_kore 1.1, Button am_echo .88, duck am_fenrir .82 (am_onyx is misheard). Near arm when facing right is arm[0], facing left arm[1]. Keep glow low or Dot's skin turns orange.
**Bonk & Pip** - caveman Bonk babysits dinos. Ep 2 ended with red eyes in the black egg saying "Mama". 3: it hatches, tiny and cute, but its shadow is huge and moves by itself. 4: the shadow eats the campfire; dark. 5: one baby is missing. 6: tracks lead to a cave with drawings of Bonk, drawn long ago. 7: the drawings show tomorrow. 8: Bonk tries to break the prophecy and causes it. 9: the mother returns and bows to the black one. 10: the egg shell was a door; a hand from our time reaches out.
**Floor 13** - pizza courier Milo stuck in a lift. Ep 1 ended with his own double saying "Don't deliver it" as doors shut. 2: the box is ticking; the order name is Milo. 3: every floor is 13. 4: he meets the guest in 1313, who has been waiting 40 years. 5: rule two: never let it hold the door. 6: the mirror Milo steps out. 7: which one is real, both know the answer. 8: the voice in the lift is a prisoner. 9: down button appears. 10: he gets out, it is yesterday, and he is handed the same pizza.
**Cabin 6** - five friends snowed in; the table is set for six. 1: "There are five of us. Who set six plates?" 2: roll call gives six voices. 3: the photo from today has six people and one has no face. 4: footprints lead out, none lead in. 5: someone remembers a different trip. 6: lights out, everyone holds hands, too many hands. 7: they vote on who does not belong. 8: wrong one. 9: the sixth was protecting them from what is outside. 10: spring, rescuers find a table for seven.
Plots may change if view counts say so: make more of what gets watched.

## Publishing
Copy the mp4 to branch `videos` (one commit), then upload from https://raw.githubusercontent.com/Krismyre-sudo/funrun-videos/videos/<id>.mp4 . Never force-push. Record the YouTube id in state.json on branch `studio`.
