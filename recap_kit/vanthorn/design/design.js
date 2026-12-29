const el=(cl,content='')=>'<div class="'+cl+'">'+content+'</div>';
function svg(w,h,s,cl=''){return '<svg aria-hidden="true" class="'+cl+'" viewBox="0 0 '+w+' '+h+'" width="'+w+'" height="'+h+'" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'+s+'</svg>'}
const icon={
play:svg(32,32,'<path d="M8 5L27 16L8 27Z" fill="currentColor" stroke="none"/>'),
like:svg(40,40,'<path d="M11 17H4V35H11Z M11 18L17 12L20 5Q21 3 24 5Q27 7 23 16H33Q37 16 36 21L33 32Q32 35 28 35H17L11 33Z" stroke-width="2.6"/>'),
chat:svg(40,40,'<path d="M10 6H30Q36 6 36 12V24Q36 30 30 30H20L10 36V30Q4 30 4 24V12Q4 6 10 6Z" stroke-width="2.6"/><path d="M12 15H28M12 21H23"/>'),
heart:svg(52,41,'<path d="M26 39C20 31 1 22 3 12C4 2 16 -3 26 10C36 -3 49 3 49 13C49 21 40 30 26 39Z"/>'),
arrow:svg(40,40,'<path d="M4 20H34M23 9L34 20L23 31"/>')
}
const branch=svg(440,76,'<path d="M12 39Q68 37 100 39C170 44 171 32 202 37M238 37C269 32 270 44 340 39Q372 37 428 39M202 37L220 16L238 37L220 58ZM213 37L220 20L227 37L220 54Z"/><path d="M41 38Q76 36 103 52Q78 54 41 38M113 38Q138 33 151 19Q126 22 113 38M173 37Q187 27 193 18Q179 21 173 37M399 38Q364 36 337 52Q362 54 399 38M327 38Q302 33 289 19Q314 22 327 38M267 37Q253 27 247 18Q261 21 267 37Z" fill="currentColor"/>');
const ornament=svg(440,58,'<path d="M2 29H160L177 16L190 29L177 42L160 29 M280 29H438 M280 29L263 16L250 29L263 42L280 29M190 29L220 7L250 29L220 51Z"/><path d="M205 29L220 15L235 29L220 43Z" fill="currentColor"/>');
const penline=svg(595,92,'<path d="M8 75C66 37 385 -10 528 17C617 34 362 63 373 49C381 38 516 34 585 37" stroke-width="3.5"/>');
const fold=svg(470,146,'<path d="M8 117L159 66L246 88L375 17L460 41" stroke-dasharray="9 8"/><circle cx="159" cy="66" r="7" fill="currentColor"/><circle cx="246" cy="88" r="7"/><circle cx="375" cy="17" r="13"/><circle cx="375" cy="17" r="5" fill="currentColor"/>');
const beat=svg(430,73,Array.from({length:63},(_,n)=>{let v=4+Math.pow(Math.sin(n*.24),6)*(32-Math.abs(Math.sin(n*2))*21);return '<path d="M'+(n*6.8+3)+' '+(36-v)+'v'+v*2+'" stroke-width="3"/>'}).join(''));
const arcs=svg(910,900,Array.from({length:16},(_,i)=>'<path d="M-30 '+(634+i*26)+'C340 '+(920+i*31)+' 328 '+(213+i*31)+' 553 '+(376+i*34)+'S823 '+(202+i*29)+' 990 '+(260+i*36)+'" stroke-width="1.5"/>').join(''),'waves');
const orbit=svg(900,900,'<g transform="rotate(-32 285 430)" stroke-width="1.6"><ellipse cx="280" cy="435" rx="490" ry="164"/><ellipse cx="280" cy="435" rx="556" ry="214" stroke-dasharray="3 9"/><circle cx="648" cy="327" r="8" fill="currentColor"/><circle cx="280" cy="435" r="358"/></g>','orbit');
const vmark=svg(72,55,'<path d="M2 5H15L35 39L55 5H69L40 53H29Z" fill="currentColor" stroke="none"/><path d="M25 5H45L35 22Z" fill="currentColor" stroke="none"/>');
const seal=el('seal',vmark+'<strong>VANTHORN<span>PICTURES</span></strong>')
const studio=el('studio','<img src="assets/studio.png">')
const grunge='<svg width="0" height="0" style="position:absolute"><filter id="rough"><feTurbulence type="fractalNoise" baseFrequency=".046 .2" numOctaves="3" seed="8" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="6" xChannelSelector="R" yChannelSelector="G"/></filter></svg>'
function logo(g){return g.i<3?'<img class="chlogo" src="assets/logo'+g.i+'.png">':seal}
function scenic(g,cl=''){return '<div class="film '+cl+'" style="background-image:url(assets/set'+Math.floor(g.i/3)+'.png);background-position:center '+[0,50,100][g.i%3]+'%"></div>'}
function texture(g){
const sel=[arcs,'<div class="redgate"></div>',orbit,'<div class="blinds"></div>','<div class="slashes"></div>','<div class="confetti"></div>',branch,arcs,ornament,ornament,'<div class="palace"></div>',arcs][g.i];
return el('texture',sel)+el('grain')
}
function shell(g,s,contents){
return '<section class="frame g'+g.i+' s'+s+'" style="--accent:'+g.accent+';--ink:'+g.dark+';--prime:'+g.colour+';--display:\''+g.font+'\'">'+contents+'</section>'
}
function announce(g){return shell(g,0,scenic(g,'hush')+texture(g)+el('advisory',
seal+el('eyebrow','VIEWER ADVISORY')+el('warn','Spoilers ahead')+el('warning','This recap reveals the plot and ending of <em>'+g.film+'</em>'+(g.film.endsWith('?')?'':'.')+'<br>Our commentary examines the choices that shape the story.')+el('endrule',g.i===0?icon.heart:g.i===6?branch:g.i===2?beat:ornament)))}
function hero(g){
const copy=[
'<span>After</span><em>the Rain</em>'+penline,
'<span>THE RED</span><em>DOOR</em>',
'<span>FAR</span><em>ORBIT</em>',
'<span>THE</span><em>WITNESS</em>',
'<span>BREAK</span><em>AWAY</em>',
'<span>Just</span><em>Married?</em>',
'<i>The</i><span>Golden</span><em>Keep</em>'+branch,
'<span>WHITE</span><em>OUT</em>',
'<span>DUST</span><em>&amp; HONOR</em>'+ornament,
'<span>HOUSE</span><em>EDGE</em>'+ornament,
'<i>The</i><span>Regent</span>'+branch,
'<span>HIGH</span><em>WATER</em>'][g.i];
const tab=['A LOVE STORY','NIGHTFALL','DEEP SPACE','WITNESS STATEMENT','HOT PURSUIT','THE BIG DAY','A TALE OF EXILE','NORTH RIDGE','FRONTIER STORIES','AT THE TABLE','A ROYAL DRAMA','COASTAL CITY'][g.i];
return shell(g,1,scenic(g)+el('wash')+el('motif',g.i===2?orbit:g.i===7||g.i===11?arcs:g.i===10?'<div class="palace"></div>':'')+
el('id',logo(g))+el('feature',el('tag',tab)+el('headline',copy)+el('lower',g.genre+'<b></b>'+'Movie recap'))+el('grain'))
}
function narrative(g){
let sym=[icon.heart,beat,beat,'<div class="tape"></div>',fold,'<b>✳</b>',branch,fold,ornament,ornament,branch,beat][g.i];
const nav=[g.genre,...[genres[0].genre,genres[1].genre,genres[2].genre,genres[4].genre].filter(x=>x!==g.genre).slice(0,2)]
return shell(g,2,scenic(g,'hush')+texture(g)+el('rail',
el('brand',logo(g))+el('kicker',['A love letter','Watch closely','Mission log','Evidence file','The getaway','Second look','Royal archives','Trail notes','The warrant','The tell','At court','First signs'][g.i])+el('subject',g.detail)+el('explain',g.body)+el('symbol',sym))+
el('screen',scenic(g))+el('bar',el('network',g.channel+'<span>'+[g.genre,['Second chances','Haunted places','Time paradoxes','Alibis','Car chases','Wedding mishaps','Lost heirs','Mountaineering','Outlaws','The long con','Royal intrigue','Coastal cities'][g.i],'Commentary'].join('　 /　 ')+'</span>')+el('sub',icon.play+'Subscribe')))}
function social(g){
let like=g.prompt.startsWith('Like');
return shell(g,3,scenic(g)+el('id',logo(g))+el('fade')+el('cta',el('flag',like?icon.like:icon.chat)+el('invite',el('question',g.q)+el('ask',g.prompt)))+el('grain'))
}
function detail(g){
return shell(g,4,scenic(g)+el('id',logo(g))+el('fade')+el('loc',el('pre',g.lead)+el('where',g.chapter))+el('grain'))
}
const design=[announce,hero,narrative,social,detail];

