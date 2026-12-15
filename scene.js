/* Guachimán: la escena. Todo se dibuja punto por punto en 240×126, sin imágenes.
   escena(ctx, s): s = segundo dentro de un ciclo de CICLO segundos. El mismo s siempre da el mismo dibujo. */
const W=240,H=126,CICLO=14,SUELO=104;
const escena=(()=>{
const rgb=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)),mix=(a,b,p)=>a.map((v,i)=>v+(b[i]-v)*p),css=c=>`rgb(${c.map(Math.round)})`;
const cl=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),ease=p=>{p=cl(p);return p*p*(3-2*p)};
const TINTA='#141110',PAPEL='#F4F2EB',BLANCO='#FFFFFF',MANT='#F4E1A1',CIELO='#CFE4F2',LAV='#D8C8F0',ROSA='#F7C6D2',FUCSIA='#FF65C5',SALVIA='#C8D9C0',ROJO='#C8432B',VERDE='#169C81';
/* Tarde y noche: mezclas de los colores de la marca con la tinta */
const TARDE=['#8E86C9','#D8A0CF','#F7B6BE','#F8CFA6','#F4E1A1'].map(rgb),NOCHE=['#17142B','#262047','#3D3268','#5E4A86','#8A6BA0'].map(rgb);
const BAYER=[0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5].map(v=>(v+.5)/16);
const azar=n=>{const x=Math.sin(n*127.1+311.7)*43758.5453;return x-Math.floor(x)};
const cresta=(x,a,f,d)=>Math.round(a*(.55+.25*Math.sin(x*f+d)+.14*Math.sin(x*f*2.7+d*2)+.06*Math.sin(x*f*7.1+d)));
const CERRO=[...Array(W)].map((_,x)=>cresta(x,46,.021,.6)),LOMA=[...Array(W)].map((_,x)=>cresta(x,22,.034,3.1));
const ESTRELLAS=[...Array(46)].map((_,i)=>[Math.floor(azar(i)*W),Math.floor(azar(i+90)*46),azar(i+200)*6]);
const TORRES=[];for(let x=2,i=0;x<W;i++){const w=6+Math.floor(azar(i+40)*9);TORRES.push([x,w,8+Math.floor(azar(i+70)*20),i]);x+=w+Math.floor(azar(i+11)*5)}
const COPA=[[20,18,30,16],[46,22,24,14],[4,30,18,14],[66,30,15,9],[30,34,26,10],[12,8,20,9]],HOJAS=[...Array(820)].map((_,i)=>{const r=Math.pow(azar(i+500),.62),a=azar(i+900)*6.283,b=COPA[i%6];return[Math.round(b[0]+Math.cos(a)*r*b[2]),Math.round(b[1]+Math.sin(a)*r*b[3]),azar(i+60)+(b[1]-(b[1]+Math.sin(a)*r*b[3]))/44]}).sort((p,q)=>p[2]-q[2]);
const PETALOS=[...Array(26)].map((_,i)=>[azar(i+31)*90,azar(i+57),.5+azar(i+83)*.6,azar(i+12)*6]);
let c;const r=(x,y,w,h,k)=>{c.fillStyle=k;c.fillRect(Math.round(x),Math.round(y),w,h)};
/* Un dibujo en texto: cada letra es un color */
const sprite=(x,y,filas,col)=>filas.forEach((f,j)=>[...f].forEach((k,i)=>col[k]&&r(x+i,y+j,1,1,col[k])));
/* Sanzón, sacado del logo real y reducido a 35×28 */
const SANZON=['.......kkkkkkk.......kkkkkkk.......','......kkkfffkkkk...kkkkfffkkk......','....kkkffffffffkk.kkffffffffkkk....','....kfffffffffffkkkfffffffffffk....','...kkffffffffffkkkkkffffffffffkk...','..kkfffffffffffkfffkfffffffffffkk..','..kkfffffffffffkfffkfffffffffffkk..','..kffffffkkkfffkkkkkfffkkkffffffk..','..kffffkkwwwkkfffffffkkwwwkkffffk..','..kfffkwwwwwwkkfffffkkwwwwwwkfffk..','..kfffkwwwwwwwkfffffkwwwwwwwkfffk..','..kffkkwwwwwwwkkkkkkkwwwwwwwkkffk..','kkkkkkkwwwwwwwkkkfkkkwwwwwwwkkkkkkk','..kkfkkwwwwwwwkkfffkkwwwwwwwkkfkk..','...kffkwwwwwwwkkfffkkwwwwwwwkffk...','...kkfkkwwwwwwkfffffkwwwwwwkkfkk...','....kffkkwwwkkfffffffkkwwwkkffk....','....kkffkkkkkfffffffffkkkkkffkk....','.....kkfffffffffffffffffffffkk.....','......kkfffffffffffffffffffkk......','.......kkfffffffffffffffffkk.......','........kkfffffffffffffffkk........','.........kkfffffffffffffkk.........','..........kkfffffffffffkk..........','...........kkkfffffffkkk...........','.............kkfffffkk.............','..............kkkfkkk..............','................kkk................'],
GORRA=['....kkkkkkkk....','..kknnnnnnnnkk..','.knnnnnyynnnnnk.','.knnnnnyynnnnnk.','.kmmmmmmmmmmmmk.','kkkkkkkkkkkkkkkk'];
/* mira: de -1 (izquierda) a 1 (derecha) */
function guardia(x,y,alerta,mira,parpadea){
 const salto=alerta?Math.round(Math.abs(Math.sin(alerta*9))*4*Math.max(0,1-alerta)):0;y-=salto;
 for(const p of[13,20]){r(x+p,y+25,2,8+salto,TINTA);r(x+p-2,y+32+salto,4,2,TINTA)}
 sprite(x,y,SANZON,{k:TINTA,f:FUCSIA,w:BLANCO});
 const d=Math.round(mira*2);for(const p of[8,24])parpadea?r(x+p+d,y+12,4,1,TINTA):(r(x+p+d,y+9,3,5,TINTA),r(x+p+d-1,y+10,5,3,TINTA));
 sprite(x+18,y-5,GORRA,{n:'#4F6FA8',m:'#2E2850',y:MANT,k:TINTA});
 r(x+1,y+20,7,2,TINTA);r(x-5,y+18,7,5,TINTA);r(x-8,y+17,3,7,TINTA);r(x-7,y+18,1,5,MANT)}
/* Un archivo con patas */
function archivo(x,y,paso,estado,cae){
 const b=Math.round(Math.abs(Math.sin(paso*5))*1.4);y-=b;
 const l=Math.sin(paso*5)>0;if(!cae){r(x+3,y+20,2,4+b-(l?1:0),TINTA);r(x+10,y+20,2,4+b-(l?0:1),TINTA)}
 r(x-1,y-1,12,22,TINTA);r(x+11,y+2,5,19,TINTA);r(x+11,y+1,2,2,TINTA);r(x+12,y+2,2,2,TINTA);
 r(x,y,11,20,PAPEL);r(x+11,y+4,4,16,PAPEL);r(x+11,y+3,3,1,LAV);r(x+11,y+1,1,2,LAV);
 for(const[i,w]of[[6,9],[9,11],[15,10]])r(x+2,y+i,w,1,'#9A938A');
 if(estado==='malo'){r(x+2,y+12,11,2,ROJO);r(x+3,y+3,2,1,ROJO);r(x+8,y+3,2,1,ROJO)}else{r(x+3,y+2,2,2,TINTA);r(x+8,y+2,2,2,TINTA)}}
const globo=(x,y,k,f)=>{r(x-1,y,13,11,TINTA);r(x,y-1,11,13,TINTA);r(x,y,11,11,k);r(x+3,y+12,3,2,TINTA);f.forEach(([a,b,w,h])=>r(x+a,y+b,w,h,BLANCO))};
function pintar(ctx,s){
 c=ctx;s=((s%CICLO)+CICLO)%CICLO;const n=ease(.5-.5*Math.cos(2*Math.PI*s/CICLO)*1.15),a=(x,y)=>css(mix(rgb(x),rgb(y),n));
 /* cielo con trama */
 const im=c.createImageData(W,H),d=im.data,P=TARDE.map((v,i)=>mix(v,NOCHE[i],n));
 for(let y=0;y<H;y++)for(let x=0;x<W;x++){const p=cl(y/82)*3.999,i=Math.floor(p),q=P[i],w=P[i+1],f=p-i,pas=Math.floor(f*4+BAYER[(y%4)*4+x%4])/4,k=(y*W+x)*4;for(let j=0;j<3;j++)d[k+j]=q[j]+(w[j]-q[j])*pas;d[k+3]=255}
 c.putImageData(im,0,0);
 if(n>.35)ESTRELLAS.forEach(([x,y,f])=>{if(Math.sin(s*2.4+f)>-.5){c.globalAlpha=cl((n-.35)*2);r(x,y,1,1,PAPEL);c.globalAlpha=1}});
 /* sol que baja y luna que sube */
 const disco=(x,y,R,k)=>{for(let j=-R;j<=R;j++){const w=Math.floor(Math.sqrt(R*R+R*.6-j*j));r(x-w,y+j,2*w+1,1,k)}};
 disco(150,Math.round(40+n*64),11,'#FBEBBE');disco(176,Math.round(98-n*82),7,PAPEL);if(n>.4){r(173,Math.round(96-n*82),2,2,LAV);r(178,Math.round(100-n*82),2,1,LAV)}
 /* el Ávila y el teleférico */
 CERRO.forEach((h,x)=>{const y=86-h;r(x,y,1,h,a('#7E74B8','#231D42'));r(x,y,1,2,a('#B79BD0','#4A3D78'));if((x+h)%5===0)r(x,y+5+(x*7)%16,1,3,a('#6C63A6','#1B1735'))});
 const cable=x=>86-CERRO[118]-5+(x-118)*.16;for(let x=92;x<W;x+=1)if(x%2)r(x,cable(x),1,1,a('#4B4480','#0F0C1F'));
 const tx=96+((s/CICLO*150)%150);r(tx+2,cable(tx)+1,1,2,TINTA);r(tx,cable(tx)+3,6,4,ROJO);r(tx+1,cable(tx)+4,4,1,n>.4?MANT:CIELO);
 LOMA.forEach((h,x)=>r(x,92-h,1,h,a('#5B5597','#19152F')));
 /* la ciudad */
 TORRES.forEach(([x,w,h,i])=>{const y=96-h;r(x,y,w,h,a(i%3?'#4A4480':'#5D4F8E',i%3?'#120F24':'#1B1633'));for(let j=y+2;j<94;j+=3)for(let k=x+1;k<x+w-1;k+=2)if(azar(k*13+j*7)<n*.75-.04&&Math.sin(s*.7+k*j)>-.96)r(k,j,1,1,azar(k+j)>.8?ROSA:MANT)});
 /* calle */
 r(0,94,W,32,a('#8F8AA8','#2B2740'));r(0,94,W,1,a('#CFC6DD','#4C456B'));r(0,95,W,3,a('#A8A2BD','#393353'));
 for(let x=0;x<W;x++)for(let y=99;y<H;y++)if(azar(x*3.1+y*57)>.93)r(x,y,1,1,a('#7F7A99','#231F36'));
 for(let x=-4;x<W;x+=22)r(x,120,12,2,a(PAPEL,'#8D86A8'));
 /* historia: un archivo bueno pasa, uno con trampa no */
 const G=146,PARA=103;let luz=0,x1=-30,x2=-30,barra=0,e1,e2,al=0,ok=0;
 if(s<6.4){x1=s<2.6?-18+ease(s/2.6)*(PARA+18):s<4.5?PARA:PARA+ease((s-4.5)/1.9)*(W-PARA+12);luz=cl((s-2.5)*4)*cl((4.5-s)*4);ok=s>3.5&&s<4.9;barra=ease((s-3.9)/.6)*(1-ease((s-6)/.6))}
 if(s>=6){barra=Math.max(barra,(1-ease((s-6)/.6))*(s<6.6?1:0));x2=s<8.6?-18+ease((s-6)/2.6)*(PARA+18):s<11.2?PARA:PARA-ease((s-11.2)/1.5)*(PARA+40);luz=Math.max(luz,cl((s-8.5)*4)*cl((11.4-s)*4));al=s>9.4?s-9.4:0;e2=al?'malo':''}
 /* garita */
 const gx=190;r(gx-3,54,46,3,TINTA);r(gx-2,50,44,5,ROJO);for(let i=0;i<44;i+=8)r(gx-2+i,50,4,5,PAPEL);r(gx,57,40,47,TINTA);r(gx+1,57,38,46,a(SALVIA,'#6F7C76'));
 r(gx+5,62,23,18,TINTA);r(gx+6,63,21,16,n>.3?MANT:CIELO);r(gx+16,63,1,16,TINTA);r(gx+8,74,5,5,'#8A6BA0');r(gx+9,72,2,2,PAPEL);
 r(gx+31,66,8,37,TINTA);r(gx+32,67,7,36,a('#A9BBA2','#55625D'));r(gx+33,85,1,2,MANT);r(gx+4,84,24,10,TINTA);r(gx+5,85,22,8,PAPEL);
 ['.#..#...###..#.','#.#.#....#..#.#','###.#....#..#.#','#.#.#....#..#.#','#.#.###..#...#.'].forEach((f,j)=>[...f].forEach((k,i)=>k==='#'&&r(gx+9+i,87+j,1,1,ROJO)));
 /* barrera */
 const px=184,py=97,an=barra*1.35;r(px-2,86,6,19,TINTA);r(px-1,87,4,17,MANT);
 for(let i=0;i<54;i++){const x=px-Math.cos(an)*i,y=py-Math.sin(an)*i;r(x,y,2,3,Math.floor(i/6)%2?PAPEL:ROJO)}
 /* linterna */
 if(luz>0){const ox=G-8,oy=SUELO-13,tx=PARA-6,ty=SUELO-12;for(let x=ox;x>tx-6;x--){const p=(ox-x)/(ox-tx),h=2+p*15,m=oy+(ty-oy)*p;for(let y=Math.round(m-h);y<=m+h;y++){const b=Math.abs(y-m)/h;if(BAYER[((y%4+4)%4)*4+x%4]<(1-b*.55)*luz*(.82-p*.22)){c.globalAlpha=.62;r(x,y,1,1,MANT);c.globalAlpha=1}}}}
 guardia(G,SUELO-33,al>0&&al<1?al:0,s>4.5&&s<6.3?cl((x1-G)/20,-1,1):-1,Math.sin(s*1.7)>.985);
 const pas=x=>x*.16;if(x1>-28)archivo(x1,SUELO-24+2,s<2.6||s>4.5?pas(x1):0,'');if(x2>-28)archivo(x2+(al>0&&al<.5?Math.round(Math.sin(al*60)):0),SUELO-24+2,s<8.6||s>11.2?pas(x2):0,e2);
 if(ok)globo(PARA+2,66,VERDE,[[2,5,2,2],[4,7,2,2],[6,4,2,3],[8,2,2,2]]);if(al&&s<11.6)globo(PARA+2,66-(al<.2?1:0),ROJO,[[5,2,2,5],[5,8,2,2]]);
 /* araguaney */
 const M=a('#6E4F55','#33273A');for(let y=36;y<106;y++){const w=y>98?9+(y-98)*.7:y<50?5:7,x=9-(w-6)/2+Math.sin(y*.09)*1.4;r(x-1,y,w+2,1,TINTA);r(x,y,w,1,M);r(x+1,y,2,1,a('#92706F','#4A3A4E'))}
 const rama=(x,y,dx,dy,n)=>{for(let i=0;i<n;i++)r(x+dx*i,y+dy*i,3,3,M)};rama(11,44,1.3,-.75,30);rama(9,40,-.7,-1,14);rama(14,50,1.5,-.45,26);rama(11,38,.5,-1.1,20);
 const v=Math.sin(s*2*Math.PI/CICLO*3);HOJAS.forEach(([x,y,z])=>{const o=Math.round(v*(1-y/60)*1.2);r(x+o,y,z>.6?3:2,2,z>.75?a('#FFF0B8','#D9BE7C'):z>.35?a('#F4D774','#B8954F'):a('#DDB04E','#7C6140'))});
 PETALOS.forEach(([x,y,vel,f])=>{const p=(y+s/CICLO*Math.round(vel*3+1))%1;r(x+p*46+Math.sin(p*9+f)*5,14+p*96,p*9%1>.5?2:1,1,a('#F4D774','#D9BE7C'))});
 for(let i=0;i<34;i++)r(azar(i+700)*74,103+azar(i+750)*20,2,1,a('#E9C766','#8E7748'))}
return pintar})();
