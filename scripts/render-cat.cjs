// Original homepage sprite, rendered offline at 10 fps for scripts/cat.py.
for(let frame=0;frame<48;frame++){
 const pixels=Buffer.alloc(176*97*3,Buffer.from('faf8f1','hex'))
  const ink='#20211f', cream='#fff9e8', red='#ff602e', shadow='#c83e1d', light='#ff9865', green='#768852', gray='#42433e'
  function box(x,y,w,h,color=ink){
   const rgb = parseInt(color.slice(1),16)
   for(let j=y;j<y+h;j++) for(let i=x;i<x+w;i++)
     pixels.writeUIntBE(rgb,3*(j*176+i),3)
  }
  function line(x,y,X,Y,color=ink,size=1){
   const n=Math.max(Math.abs(x-X),Math.abs(y-Y))
   for(let i=0;i<=n;i++) box(Math.round(x+(X-x)*i/n),Math.round(y+(Y-y)*i/n),size,size,color)
  }
  function panel(x,y,w,h,color,b=2){
   box(x+b,y,w-2*b,h);box(x,y+b,w,h-2*b);box(x+b,y+b,w-2*b,h-2*b,color)
  }
  function sprite(x,y,rows){
   rows.forEach((row,j)=>[...row].forEach((p,i)=>{
   if(p!=='.')box(x+i,y+j,1,1,({o:red,w:cream,g:green,l:'#b0bb74',s:gray,t:light})[p]||ink)
   }))
  }
  for(let i=0;i<220;i++)box(11+i*47%154,87+i*13%7,1,1,'#d6ccb7')
  box(5,86,165,1);box(28,87,110,2);box(14,90,9,1);box(144,90,14,1)
  function spark(x,y,r,color){for(let i=-r;i<=r;i++){let w=Math.floor(r/(Math.abs(i)+1)-0.7);box(x-w,y+i,2*w+1,1,color)}}
  spark(24,35,5,red);spark(94,11,4,ink);spark(159,24,5,red);spark(14,57,3,ink);spark(72,20,3,red)
  for(const [x,y] of [[35,18],[147,41],[82,29],[167,60],[10,40]]){box(x,y,3,1);box(x+1,y-1,1,3)}
  // CRT and pedestal
  panel(107,65,25,14,shadow);panel(101,76,37,8,red)
  panel(92,21,54,50,shadow);panel(89,19,51,51,red)
  box(92,21,44,2,light);box(91,23,2,42,light);box(93,66,43,2,shadow)
  for(let i=0;i<4;i++)box(140,32+i*4,4,2)
  panel(95,25,39,34,ink);box(98,28,33,28,'#253634');box(98,28,33,2,gray)
  for(let y=31;y<56;y+=3)box(98,y,33,1,'#293d39')
  line(104,36,110,42,'#a0ffc5',2);line(110,42,104,48,'#a0ffc5',2);if(frame%12<7)box(114,48,10,2,'#a0ffc5')
  box(127,62,5,2);box(128,62,3,1,'#c1fa9e')
  for(let i=0;i<5;i++)box(96+i*3,61,1,3)
  // curled tail
  for(let [x,y,X,Y] of [[49,80,34,80],[34,80,23,69],[23,69,17,69],[17,69,14,72],[14,72,14,77]])line(x,y,X,Y,ink,6)
  // cat
  panel(40,57,33,29,ink,6);panel(44,52,32,29,ink,5)
  for(let i=0;i<15;i++){
   box(40,27+i,4+i,1);box(75-i,27+i,4+i,1)
   if(i>4&&i<13){box(43,27+i,i-4,1,light);box(76-i+5,27+i,i-5,1,light)}
  }
  panel(38,38,43,25,ink,6);panel(41,35,37,31,ink,6)
  box(40,51,39,8);box(42,56,36,5)
  for(let x of [55,71]){if(frame===26||frame===27){box(x,49,6,1,cream);continue}panel(x,44,6,9,cream,1);box(x+3,46,2,6)}
  box(65,53,3,2,light);box(66,55,1,2,cream);box(63,57,3,1,cream);box(67,57,3,1,cream)
  for(let x of [47,75])box(x,55,4,2,light)
  for(let i of [-1,1]){line(44,54+i,32,54+i*4);line(78,54+i,86,54+i*4)}
  box(47,63,26,4,red);box(49,67,22,1,shadow);panel(63,65,6,6,'#ffce50',1)
  line(44,77,49,72,gray);box(49,72,6,1,gray);line(55,72,59,76,gray);box(59,76,1,6,gray)
  // keyboard and paws
  for(let i=0;i<8;i++){box(79-i,75+i,33+i,1);if(i>0&&i<6)box(80-i,75+i,30+i,1,cream)}
  panel(71,81,42,5,'#c0b49c',1)
  for(let y of [76,79])for(let j=0;j<6;j++)box(83+j*5,y,3,1)
  const typing=frame<14 || (frame>=32 && frame<42)
  const right=typing && frame%4===1 ? 2 : 0
  const left=typing && frame%4===3 ? 1 : 0
  line(69,69,76,75+right,ink,5);panel(76,74+right,10,5,cream,1)
  line(62,72,69,79+left,ink,5);panel(68,78+left,11,6,cream,1)
  panel(53,81,11,5,cream,1)
  // mug
  panel(158,74,9,9,cream,2);panel(147,71,15,15,cream,2);box(149,73,11,2,'#805337')
  sprite(152,77,['.o.o.','ooooo','.ooo.','..o..'])
  for (let x of [151,156]) {
   for(let i=0;i<11;i++){
    const drift=Math.round(Math.sin((i+frame/2+(x-151))*Math.PI/4))
    box(x+1+drift,67-i,1,1,i>7?'#aaa99f':gray)
   }
  }
  process.stdout.write(pixels)
}
