// X samples at 100 ms from the 60 Hz blocked-route run, translated by 14 m
// and scaled by 52 px/m. The illustrated test course and pan are new.
const Example = (() => {
  const travel = [0,10,21,31,42,52,62,73,83,94,104,107,107,107,107,107,107,107,107,107,
    107,107,107,107,107,107,107,107,107,105,94,84,74,63,53,42,32,22,11,1,-10,-20,-30,
    -41,-51,-62,-72,-82,-93,-103];
  const marks=[{x:302,y:229},{x:117,y:130},{x:545,y:151}];

  function render(g,i,offset=travel[i]) {
    function box(x,y,w,h,c,r=0) {
      g.fillStyle=c;g.beginPath();g.roundRect(x,y,w,h,r);g.fill();
    }
    function path(pts,c,w=1,fill=false) {
      g.beginPath();g.moveTo(...pts[0]);
      for(const p of pts.slice(1))g.lineTo(...p);
      if(fill) { g.fillStyle=c;g.fill(); }
      else {g.strokeStyle=c;g.lineWidth=w;g.stroke();}
    }
    function dot(x,y,r,c) {g.beginPath();g.arc(x,y,r,0,2*Math.PI);g.fillStyle=c;g.fill();}
    function gradient(y1,y2,a,b) {
      const x=g.createLinearGradient(0,y1,0,y2);x.addColorStop(0,a);x.addColorStop(1,b);return x;
    }
    g.save();g.translate(-i,0);
    box(0,0,700,270,gradient(0,270,'#16293e','#446178'));
    for(let x=-20;x<700;x+=84) {
      box(x,0,2,266,'#213a50');
      for(let y=75;y<262;y+=82)dot(x+6,y,1.5,'#678199');
    }
    for(let y=56;y<260;y+=84) box(0,y,700,1,'#1b314366');
    for(let x of [6,177,480,628]){
      box(x,0,22,264,'#14293c');box(x+3,0,4,259,'#3b566d');box(x+6,0,16,258,'#20394e');
      box(x-5,236,31,32,'#172d40',2);
    }
    for(let x of [35,245,518]) {
      box(x-7,25,142,11,'#0e2437',3);
      g.shadowColor='#7fcfff';g.shadowBlur=22;box(x,28,128,5,'#ccf5ff',3);g.shadowBlur=0;
      path([[x,33],[x+128,33],[x+183,248],[x-55,248]],gradient(33,248,'#a7def41c','#a7def400'),1,true);
    }
    box(219,72,244,198,'#162d44',3);
    box(228,82,226,188,gradient(82,261,'#3e5c72','#223c51'));
    for(let y=84;y<262;y+=12){box(229,y,224,2,'#183345');box(229,y+2,224,1,'#537184');}
    g.font='bold 48px sans-serif';g.fillStyle='#9eb9c145';g.fillText('04',308,166);
    box(0,260,700,7,'#0b2437');
    box(0,267,700,93,gradient(268,360,'#50667a','#23394e'));
    for(let x=-80;x<800;x+=72)path([[x,270],[x+(x-320)*0.45,360]],'#20364c',1);
    for(let y of [275,299,341])box(0,y,700,1,'#7f95a060');
    for(let x=6;x<700;x+=59)box(x,323,34,3,'#9facc079');
    for(let [x,y] of [[117,130],[545,151]]) {
      box(x-23,y-23,46,46,'#162c41',6);
      box(x-19,y-19,38,38,'#879fb2',3);
      box(x-16,y-16,32,32,'#122638',2);
      box(x-10,y-10,20,20,'#e7f3fa',2);
      box(x-10,y-10,10,10,'#1d4058');box(x,y,10,10,'#1d4058');
      if(x===545)box(x-4,y-10,7,9,'#ffb055');else dot(x-5,y-5,3,'#ffc164');
    }
    // Narrow physical stop.
    box(452,198,24,87,'#102437',2);box(452,197,19,84,'#fbb65c',2);
    for(let y=208;y<=265;y+=18)
      path([[452,y],[471,y-8],[471,y+1],[452,y+9]],'#292f38',1,true);
    box(449,276,29,9,'#122433',2);
    g.translate(302+offset,229);
    g.fillStyle='#0d233990';g.beginPath();g.ellipse(0,55,58,7,0,0,2*Math.PI);g.fill();
    box(-40,9,80,31,'#122637',8);box(-32,5,64,16,'#8ed6d3',3);
    for(let x of [-25,25]){
      dot(x,39,15,'#0c1e2d');dot(x,39,10,'#668192');dot(x,39,6,'#152f42');dot(x,39,3,'#7bcac5');
    }
    box(-39,-13,78,41,'#103447',7);
    box(-40,-15,80,36,gradient(-15,21,'#7bf1ce','#2eafaa'),6);
    box(-35,-13,70,3,'#c1f7e7',2);
    box(-14,-25,30,11,'#102b3a',4);box(-9,-23,17,4,'#74ffe1',2);
    box(28,-5,12,8,'#edf6e3',2);box(-40,-5,9,9,'#ff8e56',2);
    box(-16,-15,32,30,'#103444',5);dot(0,0,11,'#f0fff7');dot(0,0,7,'#073249');
    box(-5,-2,10,4,'#afeaca');box(-2,-6,4,6,'#afeaca');
    g.restore();
  }
  return {render,marks,travel};
})();

if (typeof module !== "undefined") module.exports=Example;
