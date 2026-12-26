"""Client-side policy explorer. Only pooled confusion counts enter the page."""
from IPython.display import HTML, display


def explorer(grid):
    fields = ["threshold","tp","fp","fn","tn"]
    validation, test = [grid.loc[grid.split==s,fields].reset_index(drop=True)
                        for s in ("val","test")]
    assert validation.threshold.equals(test.threshold)
    rows = validation.merge(test,on="threshold",validate="one_to_one").to_json(orient="values")
    display(HTML("""
<div id="policy">
  <div class="assumptions">
    <label>Extra cost per upgrade <output></output>
    <input type="range" min="1" max="20" value="5"></label>
    <label>Loss per missed event <output></output>
    <input type="range" min="10" max="200" step="10" value="100"></label>
    <label>Loss avoided if upgraded <output></output>
    <input type="range" min="0" max="100" step="5" value="50"></label>
  </div>
  <div id="returns" aria-live="polite"></div>
  <button type="button">Reset assumptions</button>
</div>
<script>
(() => {
 const rows = """+rows+""";
 const box = document.querySelector('#policy');
 const inputs = [...box.querySelectorAll('input')];
 const fmt = n => n.toLocaleString('en-US');
 function refresh(){
   const [cost, loss, effect] = inputs.map((x,i)=>{
     x.previousElementSibling.textContent = x.value+(i===2?'%':' units');
     return +x.value;
   });
   const net = (tp,fp) => tp*loss*effect/100 - (tp+fp)*cost;
   const score = r => net(r[1],r[2]);
   const chosen = rows.reduce((a,b)=>score(b)>=score(a)?b:a);
   const [t,,,,,tp,fp,fn,tn] = chosen;
   const metric = (value,name)=>'<div><strong>'+value+'</strong>'+name+'</div>';
   box.querySelector('#returns').innerHTML =
     metric(t>1?'None':Math.round(t*100)+'%', 'Validation cutoff')+
     metric(fmt(tp+fp),'300-seat assignments')+
     metric(fmt(net(tp,fp)), 'Expected net units')+
     metric(fmt(tp),'Events flagged')+metric(fmt(fp),'False alarms')+metric(fmt(fn),'Events missed');
 }
 inputs.forEach(x=>x.oninput=refresh);
 box.querySelector('button').onclick=()=>{inputs.forEach(x=>x.value=x.defaultValue);refresh()};
 refresh();
})();
</script>"""))
