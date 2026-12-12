
const player=document.querySelector("audio")
const rows=[...document.querySelectorAll("article")]
function sync(){
 const t=player.currentTime
 for(const row of rows){
  const a=+row.dataset.start,b=+row.dataset.stop
  const active=t>=a && t<b
  row.classList.toggle("current",active)
  if(active)row.querySelector("i").style.left=100*(t-a)/(b-a)+"%"
 }
}
for(const row of rows){
 const track=row.querySelector(".track")
 track.addEventListener("click",event=>{
  const box=track.getBoundingClientRect()
  const ratio=event.detail?Math.min(1,Math.max(0,(event.clientX-box.left)/box.width)):0
  const a=+row.dataset.start,b=+row.dataset.stop
  player.currentTime=a+ratio*(b-a)
  player.play().catch(sync)
  sync()
 })
}
for(const name of ["loadedmetadata","timeupdate","seeked","ended"])player.addEventListener(name,sync)
sync()
