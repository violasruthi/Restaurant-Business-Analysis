let charts=[];
const palette=['#f97316','#3b82f6','#10b981','#8b5cf6','#f59e0b','#06b6d4','#ef4444','#64748b'];
function makeChart(id,data,type='bar'){
 const ctx=document.getElementById(id);
 charts.push(new Chart(ctx,{type,data:{labels:data.labels,datasets:[{label:'Restaurants',data:data.values,backgroundColor:palette,borderColor:'#fff',borderWidth:1,borderRadius:5}]},options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{display:type==='doughnut'}}}}));
}
async function load(){
 const [s,c,i,r]=await Promise.all(['/api/summary','/api/charts','/api/insights','/api/restaurants'].map(x=>fetch(x).then(y=>y.json())));
 document.getElementById('total').textContent=s.total.toLocaleString();
 document.getElementById('rating').textContent=s.rating+'/5';
 document.getElementById('cost').textContent='₹'+Number(s.cost).toLocaleString();
 document.getElementById('online').textContent=s.online_pct+'%';
 makeChart('cuisineChart',c.cuisines);makeChart('locationChart',c.locations);
 makeChart('ratingChart',c.ratings,'bar');makeChart('costChart',c.cost,'doughnut');
 document.getElementById('insightGrid').innerHTML=i.map(x=>`<article class="insight"><h3>${x.title}</h3><table>${Object.keys(x.rows[0]||{}).map(k=>`<th>${k}</th>`).join('')} ${x.rows.map(row=>`<tr>${Object.values(row).map(v=>`<td>${v}</td>`).join('')}</tr>`).join('')}</table></article>`).join('');
 document.getElementById('tableBody').innerHTML=r.map(x=>`<tr><td>${x.name}</td><td>${x.location}</td><td>${x.cuisines}</td><td>${x.rate}</td><td>${x.votes}</td><td>₹${x.cost}</td><td>${x.online_order?'Yes':'No'}</td></tr>`).join('');
}
document.getElementById('uploadForm').addEventListener('submit',async e=>{e.preventDefault();const f=e.target.querySelector('input').files[0];if(!f)return;const fd=new FormData();fd.append('file',f);const res=await fetch('/api/upload',{method:'POST',body:fd});const msg=await res.json();alert(msg.message||msg.error);if(res.ok)location.reload();});
load();
