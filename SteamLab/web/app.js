const units = {P:['kPa','Pa','MPa','bar'],T:['°C','K','°F'],v:['m³/kg','L/kg'],u:['kJ/kg','J/kg'],h:['kJ/kg','J/kg'],s:['kJ/(kg·K)','J/(kg·K)'],x:['decimal','%']};
const names = {P:'Pressure',T:'Temperature',v:'Specific volume',u:'Internal energy',h:'Enthalpy',s:'Entropy',x:'Vapor quality'};
const examples = [[['P','100','kPa'],['T','25','°C']],[['P','100','kPa'],['x','0','decimal']],[['P','100','kPa'],['x','0.5','decimal']],[['P','100','kPa'],['x','1','decimal']],[['P','100','kPa'],['T','200','°C']]];
const $ = id => document.getElementById(id);
let state = null, exampleIndex = 0, requestId = 0;
const options = (values, selected) => values.map(v => `<option value="${v}" ${v === selected ? 'selected' : ''}>${v}</option>`).join('');
function createInputs(){
  $('input-rows').innerHTML = [0,1].map((i) => `<div class="input-group"><label for="prop-${i}">${i ? 'Second' : 'First'} property</label><div class="field-grid"><select class="property" id="prop-${i}" aria-label="${i ? 'Second' : 'First'} property">${Object.keys(units).map(p=>`<option value="${p}" ${p === (i?'T':'P')?'selected':''}>${names[p]} (${p})</option>`).join('')}</select><input id="value-${i}" type="number" step="any" placeholder="Enter value" aria-label="${i ? 'Second' : 'First'} property value"><select id="unit-${i}" aria-label="${i ? 'Second' : 'First'} property unit"></select></div></div>`).join('');
  for(let i=0;i<2;i++){ updateInputUnits(i); $(`prop-${i}`).addEventListener('change',()=>updateInputUnits(i)); }
}
function updateInputUnits(i){const p=$(`prop-${i}`).value; $(`unit-${i}`).innerHTML=options(units[p],units[p][0]);}
function setInputs(pairs){pairs.forEach(([p,value,u],i)=>{$(`prop-${i}`).value=p;updateInputUnits(i);$(`value-${i}`).value=value;$(`unit-${i}`).value=u;});}
function fromSI(p,v,u){if(v===null)return null;if(p==='T')return u==='°C'?v-273.15:u==='°F'?(v-273.15)*9/5+32:v;const f={'kPa':1000,'MPa':1e6,'bar':1e5,'L/kg':.001,'kJ/kg':1000,'kJ/(kg·K)':1000,'%':.01};return v/(f[u]||1);}
function format(v){return v===null?'N/A':Number(v.toPrecision(6)).toString();}
function clearResult(){state=null;$('result-content').hidden=true;$('empty').hidden=false;$('result-status').textContent='Awaiting input';}
function renderResult(data){
  state=data; $('empty').hidden=true; $('result-content').hidden=false; $('result-status').textContent='Calculated'; $('state').textContent=data.state;$('phase').dataset.state=data.state;$('explanation').textContent=data.explanation;
  $('results').innerHTML=Object.keys(units).map(p=>`<div class="result-row"><div class="result-name">${names[p]} <small>${p}${Object.hasOwn(data.inputs,p)?' · INPUT':''}</small></div><div class="result-value" id="out-${p}"></div><select id="out-unit-${p}" aria-label="${names[p]} output unit">${options(units[p],units[p][0])}</select></div>`).join('');
  for(const p of Object.keys(units)){const select=$(`out-unit-${p}`);const update=()=>{$(`out-${p}`).textContent=format(fromSI(p,data.values[p],select.value));};select.addEventListener('change',update);update();}
  const x=data.values.x;$('quality').hidden=x===null;if(x!==null){$('quality-fill').style.width=`${x*100}%`;$('quality-text').textContent=`Liquid ${(100*(1-x)).toFixed(1)}% / Vapor ${(100*x).toFixed(1)}%`;}
  const si=Object.entries(data.inputs).map(([p,v])=>`${p} = ${Number(v).toPrecision(6)} ${ {P:'Pa',T:'K',v:'m³/kg',u:'J/kg',h:'J/kg',s:'J/(kg·K)',x:'decimal'}[p]}`).join('; ');
  let note=`Inputs in SI: ${si}. Density is converted using v = 1/ρ. Enthalpy obeys h = u + Pv. In a mixture, y = yf + x(yg − yf).`;
  if(data.saturation){const f=data.saturation.f,g=data.saturation.g;note+=` At this pressure, saturation temperature is ${(f.T-273.15).toFixed(4)} °C; saturated liquid and vapor enthalpies are ${(f.h/1000).toFixed(3)} and ${(g.h/1000).toFixed(3)} kJ/kg.`;}
  $('notes').textContent=note;
}
async function calculate(){
  const inputs=[0,1].map(i=>[$(`prop-${i}`).value,$(`value-${i}`).value,$(`unit-${i}`).value]);
  const id=++requestId;$('error').hidden=true;clearResult();$('calculate').disabled=true;$('calculate').textContent='Calculating…';
  try{const response=await fetch('/api/calculate',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({inputs})});const data=await response.json();if(!response.ok)throw new Error(data.error||'Calculation failed.');if(id===requestId)renderResult(data);}
  catch(error){if(id===requestId){$('error').textContent=error.message||'Could not reach the calculation service.';$('error').hidden=false;}}
  finally{if(id===requestId){$('calculate').disabled=false;$('calculate').textContent='Calculate state';}}
}
function rows(){return Object.keys(units).map(p=>[names[p],p,$(`out-${p}`).textContent,$(`out-unit-${p}`).value]);}
$('calculator').addEventListener('submit',e=>{e.preventDefault();calculate();});
$('reset').addEventListener('click',()=>{requestId++;$('calculate').disabled=false;$('calculate').textContent='Calculate state';$('error').hidden=true;createInputs();clearResult();});
$('example').addEventListener('click',()=>{setInputs(examples[exampleIndex++%examples.length]);calculate();});
$('copy').addEventListener('click',async()=>{try{await navigator.clipboard.writeText(rows().map(r=>r.join('\t')).join('\n'));$('copy-status').textContent='Copied';}catch{$('copy-status').textContent='Copy unavailable in this browser.';}});
$('download').addEventListener('click',()=>{const csv=[['Property','Symbol','Value','Unit'],...rows(),['State',state.state]].map(r=>r.map(v=>'"'+String(v).replaceAll('"','""')+'"').join(',')).join('\r\n');const url=URL.createObjectURL(new Blob(['\ufeff'+csv],{type:'text/csv;charset=utf-8'}));const a=document.createElement('a');a.href=url;a.download='steamlab-results.csv';a.click();URL.revokeObjectURL(url);});
createInputs();
