let art=''
const point=([x,y,z])=>[259+x-y,209+.413*(x+y)-z].join(',')
function face(p,c){art+='<polygon points="'+p.map(point).join(' ')+'" fill="'+c+'"/>'}
function line(a,b,w=.55,d=''){art+='<line x1="'+point(a).replace(',','" y1="')+'" x2="'+point(b).replace(',','" y2="')+'" stroke-width="'+w+'" stroke-dasharray="'+d+'"/>'}
function box(x,y,z,l,b,h,t='#f6f6f4',f='#e2e3df',s='#c5c7c3'){
let X=x+l,Y=y+b,Z=z+h
face([[x,Y,z],[X,Y,z],[X,Y,Z],[x,Y,Z]],f)
face([[X,y,z],[X,Y,z],[X,Y,Z],[X,y,Z]],s)
face([[x,y,Z],[X,y,Z],[X,Y,Z],[x,Y,Z]],t)}
for(let x of [-8,308])for(let y of [-8,198]){
line([x,-40,0],[x,242,0],.45,'6 3 1 3');line([-50,y,0],[352,y,0],.45,'6 3 1 3')
line([x,y,-14],[x,y,208],.55,'4 4')}
box(-8,-8,0,316,206,7)
box(0,0,7,300,190,4)
for(let i=0;i<3;i++)box(184,190+i*10,0,77,10,10-i*3)
for(let i=0;i<=300;i+=6)line([i,151,11],[i,190,11],.38)
box(16,12,11,270,5,88)
box(16,17,11,5,141,88)
box(106,17,11,5,87,88)
box(21,101,11,52,4,88)
box(177,20,11,90,19,26)
for(let i=177;i<267;i+=15)line([i,39,11],[i,39,37])
box(166,57,11,77,22,26)
box(165,56,37,79,24,2)
for(let x of [160,205])for(let y of [98,118])box(x,y,11,2,2,20)
box(155,94,31,58,30,2)
box(16,151,11,98,6,88)
for(let x=18;x<114;x+=3)line([x,157,11],[x,157,99],.58)
for(let x=114;x<284;x+=34){
box(x,152,11,3,5,88)
line([x,155,22],[x+34,155,22])
line([x,155,89],[x+34,155,89])}
box(284,12,11,5,72,88)
for(let y=14;y<84;y+=3)line([289,y,11],[289,y,99])
for(let y of [84,120,154])box(284,y,11,5,3,88)
box(16,151,95,273,6,5)
box(284,12,95,5,139,5)
box(16,17,95,5,134,5)
for(let x of [16,289])for(let y of [12,157])line([x,y,100],[x,y,181],.5,'4 4')
box(-8,-8,176,316,206,8,'#e9eae7','#fafaf8','#dedfdb')
for(let i=-5;i<308;i+=7)line([i,-8,184],[i,198,184],.39)
box(86,40,184,54,46,6)
face([[90,44,190],[136,44,190],[136,82,190],[90,82,190]],'#bfc1be')
for(let x of [105,121])line([x,44,190],[x,82,190],1)
line([-8,198,184],[-8,198,90],.55,'4 4')
line([308,198,176],[308,198,7],.55,'4 4')
document.querySelector('#drawing').innerHTML=art
