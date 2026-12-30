'use strict';
const ScienceLogic = (() => {
  const lines=[[0,1,2],[3,4,5],[6,7,8],[0,3,6],[1,4,7],[2,5,8],[0,4,8],[2,4,6]];
  function winner(b){for(const [a,c,d] of lines)if(b[a]&&b[a]===b[c]&&b[a]===b[d])return b[a];return b.every(Boolean)?'draw':null;}
  function bestMove(b,turn='O'){function evaluate(p){const w=winner(b);if(w)return w==='draw'?0:w===turn?1:-1;const scores=[];for(let i=0;i<9;i++)if(!b[i]){b[i]=p;scores.push(evaluate(p==='X'?'O':'X'));b[i]='';}return p===turn?Math.max(...scores):Math.min(...scores);}
    let best=-Infinity,move=-1;for(let i=0;i<9;i++)if(!b[i]){b[i]=turn;const s=evaluate(turn==='X'?'O':'X');b[i]='';if(s>best){best=s;move=i;}}return move;}
  function bfs(grid,start,end){const q=[start],prev=new Map([[start,null]]),n=grid[0].length;for(let k=0;k<q.length;k++){const u=q[k];if(u===end){const path=[];for(let p=u;p!==null;p=prev.get(p))path.unshift(p);return path;}const x=u%n,y=Math.floor(u/n);for(const [dx,dy]of[[1,0],[-1,0],[0,1],[0,-1]]){const X=x+dx,Y=y+dy,v=Y*n+X;if(Y>=0&&Y<grid.length&&X>=0&&X<n&&grid[Y][X]!=='#'&&!prev.has(v)){prev.set(v,u);q.push(v);}}}return [];}
  function life(grid){const h=grid.length,w=grid[0].length;return grid.map((r,y)=>r.map((v,x)=>{let n=0;for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++)if(dx||dy)n+=grid[y+dy]?.[x+dx]||0;return n===3||(v&&n===2)?1:0;}));}
  function transfer(t,from,to){if(from===to||!t[from].length)return false;const d=t[from].at(-1);if(t[to].length&&t[to].at(-1)<d)return false;t[to].push(t[from].pop());return true;}
  function adjacent(a,b,n){return Math.abs(a%n-b%n)+Math.abs(Math.floor(a/n)-Math.floor(b/n))===1;}
  return {winner,bestMove,bfs,life,transfer,adjacent};
})();
if(typeof module!=='undefined')module.exports=ScienceLogic;
