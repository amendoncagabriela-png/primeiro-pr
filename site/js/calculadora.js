/* Calculadora Simples 2027: IBS e CBS dentro ou fora do DAS.
   Tabelas: LC 214/2025, art. 519 e Anexos XVIII a XXII (redação da LC 227/2026). CBS 10,4% + IBS 0,1% (Res. SF 61/2026). */
(function(){
  var LIM=[180000,360000,720000,1800000,3600000,4800000];
  var T={
    I:{nom:[.04,.073,.095,.107,.143,.189],ded:[0,5940,13860,22500,87300,378000],cbs:[.1533,.1533,.1533,.1533,.1533,.3402],ibs:[.0017,.0017,.0017,.0017,.0017,0],loc:"ICMS"},
    II:{nom:[.045,.078,.10,.112,.147,.299],ded:[0,5940,13860,22500,85500,720000],cbs:[.1385,.1385,.1385,.1385,.1385,.2522],ibs:[.0015,.0015,.0015,.0015,.0015,0],loc:"ICMS"},
    III:{nom:[.06,.112,.135,.16,.21,.329],ded:[0,9360,17640,35640,125640,648000],cbs:[.1543,.1691,.1641,.1641,.1543,.1929],ibs:[.0017,.0019,.0019,.0019,.0017,0],loc:"ISS",esp:[.1492537,.2320,.0026]},
    IV:{nom:[.045,.09,.102,.14,.22,.329],ded:[0,8100,12420,39780,183780,828000],cbs:[.2126,.2473,.2374,.2275,.2176,.2470],ibs:[.0024,.0027,.0026,.0025,.0024,0],loc:"ISS",esp:[.125,.3627,.0040]},
    V:{nom:[.155,.18,.195,.205,.23,.304],ded:[0,4500,9900,17100,62100,540000],cbs:[.1696,.1696,.1795,.1894,.1696,.1978],ibs:[.0019,.0019,.0020,.0021,.0019,0],loc:"ISS"}
  };
  var CBS=.104,IBS=.001,REF=.105;
  function num(v){v=String(v||"").replace(/\./g,"").replace(",",".");var n=parseFloat(v);return isNaN(n)?0:n}
  function brl(v){return v.toLocaleString("pt-BR",{style:"currency",currency:"BRL"})}
  function pct(v){return (v*100).toLocaleString("pt-BR",{maximumFractionDigits:2})+"%"}
  function calc(o){
    var t=T[o.anexo],rbt=o.rbt,f=rbt>0?LIM.findIndex(function(l){return rbt<=l}):0;if(f<0)return null;
    var ef=rbt>0?Math.max(0,(rbt*t.nom[f]-t.ded[f])/rbt):t.nom[0],c=ef*t.cbs[f],i=ef*t.ibs[f];
    if(t.esp&&f===4&&ef>t.esp[0]){c=(ef-.05)*t.esp[1];i=(ef-.05)*t.esp[2]}
    var fat=o.fat,red=o.red/100,das=fat*ef,cbsD=fat*c,ibsD=fat*i,cred=o.compras*(o.cred/100);
    var debC=fat*CBS*(1-red),debI=fat*IBS*(1-red),cbsF=Math.max(0,debC-cred*CBS/REF),ibsF=Math.max(0,debI-cred*IBS/REF);
    return {f:f,ef:ef,das:das,cbsD:cbsD,ibsD:ibsD,dasF:das-cbsD-ibsD,debC:debC,debI:debI,credC:cred*CBS/REF,credI:cred*IBS/REF,cbsF:cbsF,ibsF:ibsF,totD:das,totF:das-cbsD-ibsD+cbsF+ibsF,red:red,loc:t.loc};
  }
  function linha(a,b,c,cls){return '<tr'+(cls?' class="'+cls+'"':'')+'><td>'+a+'</td><td class="n">'+b+'</td><td class="n">'+c+'</td></tr>'}
  function atualizar(){
    var g=function(id){return document.getElementById(id)};
    var o={anexo:g("c-anexo").value,rbt:num(g("c-rbt").value),fat:num(g("c-fat").value),red:+g("c-red").value,compras:num(g("c-compras").value),cred:g("c-cred").value===""?10.5:num(g("c-cred").value),b2b:Math.min(100,num(g("c-b2b").value))/100};
    var out=g("c-res");
    if(!o.fat){out.innerHTML='<p class="res-alerta">Informe o faturamento do mês (e a receita dos últimos 12 meses para achar a faixa).</p>';return}
    var r=calc(o);if(!r){out.innerHTML='<p class="res-alerta">Receita acima de R$ 4,8 milhões: a empresa sai do Simples Nacional.</p>';return}
    var dif=r.totF-r.totD,html='<div class="tabela"><table><tr><th>No mês</th><th class="n">Dentro do DAS</th><th class="n">Por fora do DAS</th></tr>'
      +linha("DAS (faixa "+(r.f+1)+", efetiva "+pct(r.ef)+")",brl(r.das),brl(r.dasF))
      +linha("· CBS dentro do DAS",brl(r.cbsD),"—")+linha("· IBS dentro do DAS",brl(r.ibsD),"—")
      +linha("CBS por fora ("+pct(CBS*(1-r.red))+")","—",(r.credC?brl(r.debC)+" − créditos "+brl(r.credC)+" = ":"")+"<b>"+brl(r.cbsF)+"</b>")
      +linha("IBS por fora ("+pct(IBS*(1-r.red))+")","—",(r.credI?brl(r.debI)+" − créditos "+brl(r.credI)+" = ":"")+"<b>"+brl(r.ibsF)+"</b>")
      +linha("<b>Total a pagar</b>","<b>"+brl(r.totD)+"</b> ("+pct(r.totD/o.fat)+")","<b>"+brl(r.totF)+"</b> ("+pct(r.totF/o.fat)+")")
      +(o.b2b?linha("Crédito para o cliente-empresa",brl((r.cbsD+r.ibsD)*o.b2b),brl((r.debC+r.debI)*o.b2b)):"")
      +'</table></div>';
    html+='<p class="'+(dif>0?"res-ok":"res-alerta")+'">'+(dif>0?'<b>Dentro do DAS fica '+brl(Math.abs(dif))+' mais barato neste mês</b> ('+brl(Math.abs(dif)*12)+' em 12 meses no mesmo ritmo).':'<b>Por fora do DAS fica '+brl(Math.abs(dif))+' mais barato neste mês</b>, por causa dos créditos das compras.')+'</p>';
    if(r.f===5)html+='<p>Acima de R$ 3,6 milhões, o '+r.loc+' sai do DAS e é pago à parte (não incluído).</p>';
    if(o.anexo==="IV")html+='<p>No Anexo IV, a contribuição patronal é paga fora do DAS (não incluída).</p>';
    out.innerHTML=html;
  }
  document.addEventListener("DOMContentLoaded",function(){
    var f=document.getElementById("calc");if(!f)return;
    f.addEventListener("input",atualizar);f.addEventListener("change",atualizar);atualizar();
  });
})();
