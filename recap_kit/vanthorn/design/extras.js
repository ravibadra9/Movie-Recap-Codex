const roles=[
['Clara & James','Old friends','They meet again after years of unanswered letters.'],
['Mara','The new tenant','She hears footsteps from a room that should be empty.'],
['Eli Park','Flight engineer','He can repair the radio. He can’t explain the reply.'],
['Daniel Reed','The witness','He is the last person known to have seen the missing driver.'],
['Cole Hayes','Getaway driver','He knows where every road ends.'],
['Ben & Walter','The best men','They promised to deliver the cake in one piece.'],
['Elara','The returning exile','She grew up hearing stories about the keep.'],
['Arjun Rao','The climber','His team is somewhere beyond the north ridge.'],
['Rosa Vega','The marshal','She recognizes the rider before she sees his face.'],
['Nia Blake','The inside player','The crew is waiting for her signal.'],
['Meera','The regent','She must rule a court that still answers to her father.'],
['Port Azure','The waterfront','The streets are busy. The harbor has gone quiet.']
]
const lastQs=['Would you give him another chance?','When would you have turned back?','Would you answer the signal?','Which clue broke his alibi?','Which route would you take?','Who should break the news?','Would you claim the crown?','What gave the loop away?','Did she make the right call?','Who really ran the heist?','Whose decision was it?','Which scene stayed with you?'];
const categories=['Romance','Horror','Sci-Fi','Comedy'];
function presents(g){return shell(g,6,el('bloom')+el('grain')+el('bigstudio','<div class="peak"><img src="assets/studio.png"></div><div class="vanthorn">Vanthorn Pictures</div>'+el('presents','PRESENTS')))}
function channel(g){
const menu=[g.genre,...categories.filter(a=>a!=g.genre)].slice(0,4)
return shell(g,7,scenic(g,'hush')+texture(g)+el('menu',logo(g)+el('menutitle','EXPLORE')+menu.map((s,i)=>el('choice c'+i,(i===0?icon.play:'')+s)).join('')+el('sub',icon.play+'Subscribe'))+el('movie',scenic(g))+el('ticketbar',el('paper',el('cut','ADMIT ONE')+el('papername',g.film+'<small>'+g.genre+' &nbsp; / &nbsp; MOVIE RECAP</small>')+el('barcode'))+el('signature','<small>NOW SHOWING ON</small>'+g.channel)))}
function portrait(g){
let p=roles[g.i];return shell(g,8,scenic(g)+el('id',logo(g))+el('fade')+el('role',el('pre',p[1])+el('cast',p[0])+el('bio',p[2])))
}
function ending(g){return shell(g,9,scenic(g,'hush')+texture(g)+el('inviteEnd',logo(g)+el('questionEnd',lastQs[g.i])+el('join',icon.chat+'Join the discussion in the comments.'))+el('next',el('nextimage',scenic(g)+el('replay',icon.play)) +el('nexttext','Replay the recap'+icon.arrow))+el('close',el('network',g.channel+'<span>A VANTHORN PICTURES PRESENTATION</span>')+el('sub',icon.play+'Subscribe')))}
stages.push('Studio reveal','Genre menu','Character card','End screen')
mode.push('A short pause before the hook','A cinema ticket and the channel menu','A first introduction in context','A closing question after the final shot')
design.push(presents,channel,portrait,ending)
const order=[0,6,1,7,4,8,2,5,3,9];
const lengths=['5–6 sec','2 sec','3–4 sec','5–6 sec','2–3 sec','4–5 sec','5–7 sec','6–8 sec','4 sec','8–12 sec'];
function direction(g,j){
return [
'Give the spoiler warning a clean read. Keep the ending itself out of the advisory.',
'Use the mountain emblem once, with a short fade into the hook.',
g.move,
'Open the menu during a quiet beat. Let the picture expand to full screen before the next line of dialogue.',
'Show the chapter only when the location, time or objective changes.',
'Introduce the name on the first clear shot. Leave the face and subtitles visible.',
g.edit,
'Return to the earlier detail after the reveal. '+clues[g.i][2],
g.timing+'. '+g.prompt,
'Hold the closing question after the last reaction. The replay and subscribe elements are mockups.'
][j]
}
